-- Initial schema. Flyway owns every table; the pipeline only reads and writes rows.
-- Design: docs/data-model.md, docs/mvp-requirements.md §4.1.

-- ---------------------------------------------------------------- areas (static reference)

CREATE TABLE states (
    id         smallint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    slug       text NOT NULL UNIQUE,
    name       text NOT NULL,
    population integer CHECK (population >= 0),
    geom       geometry(MultiPolygon, 4326) NOT NULL
);
CREATE INDEX states_geom_gist ON states USING gist (geom);

CREATE TABLE districts (
    id         integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    state_id   smallint NOT NULL REFERENCES states (id),
    slug       text NOT NULL,
    name       text NOT NULL,
    population integer CHECK (population >= 0),
    geom       geometry(MultiPolygon, 4326) NOT NULL,
    UNIQUE (state_id, slug)
);
CREATE INDEX districts_geom_gist ON districts USING gist (geom);
CREATE INDEX districts_state_id_idx ON districts (state_id);

-- ---------------------------------------------------------------- brands

CREATE TABLE brands (
    id                    text PRIMARY KEY CHECK (id ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
    name                  text NOT NULL,
    category              text NOT NULL,
    origin                text NOT NULL CHECK (origin IN ('local', 'international', 'china')),
    franchise_model       text NOT NULL CHECK (franchise_model IN
                              ('unit_franchise', 'master_franchise_only', 'company_owned', 'mixed')),
    accepting_franchisees text NOT NULL DEFAULT 'unknown' CHECK (accepting_franchisees IN ('yes', 'no', 'unknown')),
    franchisor_company    text,
    website               text,
    franchise_url         text,
    franchise_fee_min     numeric(12, 2) CHECK (franchise_fee_min >= 0),
    franchise_fee_max     numeric(12, 2) CHECK (franchise_fee_max >= 0),
    initial_capital_min   numeric(12, 2) CHECK (initial_capital_min >= 0),
    initial_capital_max   numeric(12, 2) CHECK (initial_capital_max >= 0),
    royalty_pct           numeric(5, 2) CHECK (royalty_pct BETWEEN 0 AND 100),
    cost_source_url       text,
    cost_as_of            date,
    wikidata_id           text CHECK (wikidata_id ~ '^Q[0-9]+$'),
    outlet_source         text NOT NULL CHECK (outlet_source IN ('alltheplaces', 'locator', 'osm', 'manual')),
    last_refreshed        timestamptz,
    CHECK (franchise_fee_min <= franchise_fee_max),
    CHECK (initial_capital_min <= initial_capital_max),
    -- a cost figure must say where it came from and when
    CHECK ((franchise_fee_min IS NULL AND franchise_fee_max IS NULL AND initial_capital_min IS NULL
            AND initial_capital_max IS NULL AND royalty_pct IS NULL)
           OR (cost_source_url IS NOT NULL AND cost_as_of IS NOT NULL))
);

-- ---------------------------------------------------------------- pipeline runs

CREATE TABLE pipeline_runs (
    id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    started_at    timestamptz NOT NULL DEFAULT now(),
    finished_at   timestamptz,
    status        text NOT NULL DEFAULT 'running' CHECK (status IN ('running', 'success', 'partial', 'failed')),
    trigger       text NOT NULL DEFAULT 'manual' CHECK (trigger IN ('schedule', 'manual')),
    -- per brand: {"tealive": {"fetched": 1020, "merged": 1018, "status": "ok", "error": null}, ...}
    brand_results jsonb NOT NULL DEFAULT '{}'
);
CREATE INDEX pipeline_runs_started_at_idx ON pipeline_runs (started_at DESC);

-- ---------------------------------------------------------------- outlets

CREATE TABLE outlets (
    id          text PRIMARY KEY,                     -- "{brand_id}:{source_ref}"
    brand_id    text NOT NULL REFERENCES brands (id),
    name        text NOT NULL,
    address     text,
    postcode    text,
    city        text,
    state_id    smallint REFERENCES states (id),
    district_id integer REFERENCES districts (id),
    geom        geometry(Point, 4326) NOT NULL,
    source      text NOT NULL CHECK (source IN ('alltheplaces', 'locator', 'osm', 'manual')),
    source_ref  text NOT NULL,
    source_url  text,
    first_seen  date NOT NULL,
    last_seen   date NOT NULL,
    -- consecutive successful runs in which the outlet was absent; closed at 2
    missed_runs smallint NOT NULL DEFAULT 0 CHECK (missed_runs >= 0),
    status      text NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'closed')),
    CHECK (id = brand_id || ':' || source_ref),
    CHECK (last_seen >= first_seen)
);
CREATE INDEX outlets_geom_gist ON outlets USING gist (geom);
CREATE INDEX outlets_brand_id_idx ON outlets (brand_id);
CREATE INDEX outlets_state_id_idx ON outlets (state_id);
CREATE INDEX outlets_district_id_idx ON outlets (district_id);
CREATE INDEX outlets_open_idx ON outlets (brand_id) WHERE status = 'open';

-- ---------------------------------------------------------------- pipeline working tables

CREATE TABLE staging_outlets (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id          bigint NOT NULL REFERENCES pipeline_runs (id) ON DELETE CASCADE,
    brand_id        text NOT NULL REFERENCES brands (id),
    outlet_id       text NOT NULL,                    -- "{brand_id}:{source_ref}"
    name            text NOT NULL,
    address         text,
    postcode        text,
    city            text,
    state_id        smallint REFERENCES states (id),
    district_id     integer REFERENCES districts (id),
    geom            geometry(Point, 4326) NOT NULL,
    source          text NOT NULL CHECK (source IN ('alltheplaces', 'locator', 'osm', 'manual')),
    source_ref      text NOT NULL,
    source_url      text,
    source_priority smallint NOT NULL DEFAULT 100,    -- lower wins when deduplicating
    UNIQUE (run_id, outlet_id)
);
CREATE INDEX staging_outlets_geom_gist ON staging_outlets USING gist (geom);
CREATE INDEX staging_outlets_run_brand_idx ON staging_outlets (run_id, brand_id);

CREATE TABLE geocode_cache (
    address_key text PRIMARY KEY,                     -- normalised address string
    found       boolean NOT NULL,
    geom        geometry(Point, 4326),
    provider    text NOT NULL DEFAULT 'nominatim',
    fetched_at  timestamptz NOT NULL DEFAULT now(),
    CHECK (found = (geom IS NOT NULL))
);
