# Data model

Flyway owns every table (`api/src/main/resources/db/migration/`). The Python pipeline only reads and writes rows; a schema change is a new migration first, then pipeline or API code. Requirements: [mvp-requirements.md §4.1](mvp-requirements.md#41-data-model). Pipeline flow: [tech-stack-options.md Part D](tech-stack-options.md).

All geometry is SRS 4326 (WGS 84). For distances in metres, cast to `geography` in the query (`ST_DWithin(geom::geography, …)`).

| Table | Purpose | Notes |
|---|---|---|
| `states` | Reference: state polygons and population | `geom` MultiPolygon, GiST index, unique `slug` |
| `districts` | Reference: district polygons and population | FK `state_id`, `geom` MultiPolygon, GiST index, unique `(state_id, slug)` |
| `brands` | One row per franchise brand, loaded from `brands.yaml` | `id` is a lowercase slug. Enums are checked: `origin`, `franchise_model`, `accepting_franchisees`, `outlet_source`. Each brand also has a short `description` (our own words, from `brands.yaml`). Cost fields are nullable, but if any is set then `cost_source_url` and `cost_as_of` must be set too (the pipeline also requires `cost_source_type`: official, media or blog, and `cost_quoted_text`, a short snippet from the source). One source per brand |
| `outlets` | The published outlets | `id` = `{brand_id}:{source_ref}` (checked). `geom` Point with GiST index. `first_seen`, `last_seen`, `status` (`open`/`closed`), `missed_runs` for the 2-run closure rule. Never deleted, only closed |
| `staging_outlets` | One run's normalised rows, before merge | Tagged with `run_id` (cascade delete). `source_priority`: lower wins when deduplicating. `state_id` and `district_id` are filled during merge |
| `geocode_cache` | Nominatim results, so each address is looked up once | `address_key` is the normalised address; `found = false` caches misses. `precision` is `street` or `postcode`; `provider` holds the query-rules version, and a miss from another version is looked up again ([ADR-0012](adr/0012-postcode-geocoding-fallback.md)) |
| `area_brand_counts` | Materialized view: open outlets per brand per state and district (V6) | Refreshed by the pipeline after each run's merge. Unique index `(level, area_id, brand_id)` |
| `area_stats` | View: per area totals, `outlets_per_100k`, `brands_present`, `brands_missing` | Reads `area_brand_counts`, `states`, `districts`, `brands`. Missing = brands with `accepting_franchisees <> 'no'` and no open outlet there ([ADR-0011](adr/0011-area-pages.md)) |
| `pipeline_runs` | One row per run | `status`: running, success, partial, failed. `brand_results` jsonb holds per-brand counts for the 70% rule and the run report |

## How the pipeline uses these tables
- **`brands`** is synced from `data/brands.yaml` at the start of every run (the YAML wins for the columns it sets).
- **`pipeline_runs`** row is created first; `brand_results` ends up as `{brand: {status: ok|skipped|failed, fetched, kept, geocoded, rejected, staged, merged, previous, new, updated, closed, missing, no_area, reason, error}}`. `previous` is the `merged` count of the last run in which the brand was `ok`.
- **`staging_outlets`** holds one run's rows. The merge assigns `state_id`/`district_id`, deletes duplicates within 30 m, then upserts into `outlets`.
- **`outlets`**: an outlet missing from a successful run gets `missed_runs + 1`; at 2 it becomes `closed`. Seen again, it is `open` with `missed_runs = 0`. Skipped or failed brands are not touched. Nothing is deleted, so queries for area statistics must filter `status = 'open'`.
- After all brands of a run are merged the pipeline refreshes `area_brand_counts`, so area figures change once per run.
- **`geocode_cache`** keeps both hits and misses by normalised address. `outlets.location_approximate` (V7) is true for pins at a nearby building, street or postcode area instead of the outlet itself; the merge does not de-duplicate those.

## How the API reads these tables
The API only reads ([ADR-0006](adr/0006-api-v1-design-choices.md)). It serves rows with `outlets.status = 'open'` and never writes.

| Endpoint | Tables | Index it relies on |
|---|---|---|
| `GET /brands`, `/brands/{id}` | `brands`, `outlets` (counts), `states` (per-state counts) | `outlets_open_idx`, `outlets_state_id_idx` |
| `GET /outlets?bbox=` | `outlets`, `brands`, `states` | `outlets_geom_gist` through `geom && ST_MakeEnvelope(...)` |
| `GET /outlets/near` | same | `outlets_geom_gist` through an envelope prefilter, then `ST_DWithin` on `geography` |
| `GET /outlets/clusters?bbox=&zoom=` | `outlets`, `brands`, `states` | `outlets_geom_gist` through the bbox, then `GROUP BY ST_SnapToGrid` (cell = 112.5 / 2^zoom degrees) |
| `GET /areas`, `/areas/{state}`, `/areas/{state}/{district}` | `area_stats`, `area_brand_counts`, `brands` | unique index on `area_brand_counts`; the tables are tiny (16 + 160 areas) |
| `GET /meta` | `pipeline_runs` (latest `success` or `partial`) | `pipeline_runs_started_at_idx` |

A bbox query on 20,000 outlets used `outlets_geom_gist` (bitmap index scan, 0.08 ms). Results are capped at 2,000 rows.

## Choices worth knowing
- **No `lat`/`lng` columns:** read them from `geom` (`ST_Y`, `ST_X`). One source of truth.
- **No `logo_url`:** the model sketch had it, but logos are out of the MVP ([CLAUDE.md](../CLAUDE.md)). Add it in a later migration.
- **`brands.category` is free text** for now. The category list isn't settled, so it is not an enum yet.
- **No phone numbers or personal names anywhere** (PDPA).

## Area data: sources and licences
`V3__load_states_districts.sql` is generated by [`scripts/build_areas_migration.py`](../scripts/build_areas_migration.py) from three downloads (inputs are not committed; the script's docstring lists the URLs). It loads 16 states and federal territories and 160 districts.

| Data | Source | Licence | Attribution to show on the site |
|---|---|---|---|
| State boundaries | [geoBoundaries](https://www.geoboundaries.org) gbOpen MYS ADM1 (simplified), derived from OpenStreetMap | ODbL 1.0 | © OpenStreetMap contributors |
| District boundaries | geoBoundaries gbOpen MYS ADM2 (2020), derived from citypopulation.de | CC BY 3.0 | geoBoundaries; citypopulation.de |
| Population | OpenDOSM `population_district`, 1 January 2024, all sexes, ages and ethnicities | CC BY 4.0 | Department of Statistics Malaysia (DOSM), via OpenDOSM |

State population is the sum of its districts' populations.

Things to know:
- **Putrajaya** is missing from the ADM2 file, so its district polygon is its (simplified) state polygon, and it is cut out of Sepang, whose polygon still covered it.
- **Names:** districts use today's names where geoBoundaries is older (Kulai, Tangkak, Nabawan). Federal territories drop the "W.P." prefix.
- **Why 2024 population:** DOSM's 2026 figures use 166 districts (Gedong, Lingga, Pantu, Sebuyau, Siburan and Membakut were added), which the 2020 polygons don't have. 2024 is the latest year on the same 160 districts.
- **Boundaries are coarse** along coasts (simplified states, 2020 districts). Fine for "which district is this outlet in", not for surveying. Points just offshore may match no district; the merge step should flag them.
- **Refreshing:** re-run the script on new inputs and commit the result as the next migration version; never edit V3.
