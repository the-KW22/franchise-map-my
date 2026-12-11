# Data model

Flyway owns every table (`api/src/main/resources/db/migration/`). The Python pipeline only reads and writes rows; a schema change is a new migration first, then pipeline or API code. Requirements: [mvp-requirements.md §4.1](mvp-requirements.md#41-data-model). Pipeline flow: [tech-stack-options.md Part D](tech-stack-options.md).

All geometry is SRS 4326 (WGS 84). For distances in metres, cast to `geography` in the query (`ST_DWithin(geom::geography, …)`).

| Table | Purpose | Notes |
|---|---|---|
| `states` | Reference: state polygons and population | `geom` MultiPolygon, GiST index, unique `slug` |
| `districts` | Reference: district polygons and population | FK `state_id`, `geom` MultiPolygon, GiST index, unique `(state_id, slug)` |
| `brands` | One row per franchise brand, loaded from `brands.yaml` | `id` is a lowercase slug. Enums are checked: `origin`, `franchise_model`, `accepting_franchisees`, `outlet_source`. Cost fields are nullable, but if any is set then `cost_source_url` and `cost_as_of` must be set too |
| `outlets` | The published outlets | `id` = `{brand_id}:{source_ref}` (checked). `geom` Point with GiST index. `first_seen`, `last_seen`, `status` (`open`/`closed`), `missed_runs` for the 2-run closure rule. Never deleted, only closed |
| `staging_outlets` | One run's normalised rows, before merge | Tagged with `run_id` (cascade delete). `source_priority`: lower wins when deduplicating. `state_id` and `district_id` are filled during merge |
| `geocode_cache` | Nominatim results, so each address is looked up once | `address_key` is the normalised address; `found = false` caches misses |
| `pipeline_runs` | One row per run | `status`: running, success, partial, failed. `brand_results` jsonb holds per-brand counts for the 70% rule and the run report |

## Choices worth knowing
- **No `lat`/`lng` columns:** read them from `geom` (`ST_Y`, `ST_X`). One source of truth.
- **No `logo_url`:** the model sketch had it, but logos are out of the MVP ([CLAUDE.md](../CLAUDE.md)). Add it in a later migration.
- **`brands.category` is free text** for now. The category list isn't settled, so it is not an enum yet.
- **No phone numbers or personal names anywhere** (PDPA).
