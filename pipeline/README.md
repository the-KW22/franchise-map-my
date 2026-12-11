# pipeline

Weekly data pipeline: Python with uv. A typer CLI runs fetch → normalise → load → merge → report. Uses httpx, pydantic v2 and psycopg 3; tests use pytest + respx and a throwaway PostGIS (Testcontainers). Runs on a GitHub Actions cron.

It loads outlets into Neon PostgreSQL + PostGIS. Scraping rules (1 request per second per site, never bypass blocks, no personal data) are in [CLAUDE.md](../CLAUDE.md) and [data-sourcing.md](../docs/data-sourcing.md). Design choices: [ADR-0005](../docs/adr/0005-pipeline-design-choices.md).

## Setup
```powershell
cd pipeline
uv sync
uv run pytest        # database tests need Docker running
uv run ruff check .
```
On this machine uv's cache must be on the same drive as the project: `$env:UV_CACHE_DIR = "D:\uvcache"`.

## Configuration
Environment variables, or a git-ignored `.env` at the repo root:

| Variable | Meaning |
|---|---|
| `PIPELINE_DATABASE_URL` | `postgresql://host/db?sslmode=require`. If unset, `DATABASE_URL` is used, JDBC form accepted |
| `DATABASE_USER`, `DATABASE_PASSWORD` | Credentials (kept out of the URL) |
| `PIPELINE_DATA_DIR`, `PIPELINE_BRANDS_FILE`, `PIPELINE_RAW_DIR` | Optional: move `data/`, the brand list, or the raw folder |

## Commands
```powershell
uv run pipeline fetch -b secret-recipe,familymart     # to data/raw/<run-id>/, no database needed
uv run pipeline normalise -r <run-id>                 # clean, bounds-check, geocode
uv run pipeline load -r <run-id>                      # into staging_outlets; prints the database run id
uv run pipeline merge --run <db-run-id>               # PostGIS merge + report
uv run pipeline run -b tealive --trigger manual       # all of the above for the chosen brands (default: all)
uv run pipeline report [run-id]                       # print a saved report
```
`run` exits 1 if any brand failed or was skipped by the safety rule (0 rows, or under 70% of the last good run), so the scheduled job turns red.

## Brands
`data/brands.yaml` lists each brand (facts, optional published costs with source and date, and `outlet_source`):

| `outlet_source` | Fetcher |
|---|---|
| `atp:<spider>` | All the Places GeoJSON, read out of the latest run's zip with Range requests |
| `locator:<module>` | Own fetcher in `src/franchise_pipeline/fetchers/<module>.py` |
| `osm:<Qid>` | Overpass by `brand:wikidata` (ODbL: credit OpenStreetMap contributors) |
| `csv:<file>` | `data/manual/<file>.csv` with `source_ref,name,address,postcode,city,lat,lng,source_url` |

Quote `"yes"` and `"no"` in YAML (unquoted they become booleans).

Adding a brand: add the entry, write a fetcher if it is a locator, save a fixture in `tests/fixtures/`, and test it with respx.
