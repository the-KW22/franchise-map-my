-- Postcode-level geocoding fallback (ADR-0012). An outlet whose address could not be found at
-- street level gets a pin in the middle of its postcode area, flagged here so the site can say so.
ALTER TABLE outlets ADD COLUMN location_approximate boolean NOT NULL DEFAULT false;
ALTER TABLE staging_outlets ADD COLUMN location_approximate boolean NOT NULL DEFAULT false;
ALTER TABLE geocode_cache ADD COLUMN precision text NOT NULL DEFAULT 'street'
    CHECK (precision IN ('street', 'postcode'));
-- Misses cached before this migration are looked up again by the pipeline (the cache row's provider
-- names the rules version), so nothing needs deleting here.
