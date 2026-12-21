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
| `VERCEL_DEPLOY_HOOK_URL` | Secret Vercel deploy hook, used only by `run --deploy` |
| `PIPELINE_DATA_DIR`, `PIPELINE_BRANDS_FILE`, `PIPELINE_RAW_DIR` | Optional: move `data/`, the brand list, or the raw folder |

## Commands
```powershell
uv run pipeline fetch -b secret-recipe,familymart     # to data/raw/<run-id>/, no database needed
uv run pipeline normalise -r <run-id>                 # clean, bounds-check, geocode
uv run pipeline load -r <run-id>                      # into staging_outlets; prints the database run id
uv run pipeline merge --run <db-run-id>               # PostGIS merge + report
uv run pipeline run -b tealive --trigger manual       # all of the above for the chosen brands (default: all)
uv run pipeline run --deploy --summary-file out.txt   # also write the report to a file, and rebuild the site if every brand succeeded
uv run pipeline report [run-id]                       # print a saved report
uv run pipeline triage ../data/candidates.yaml        # franchise/locator links, Wikidata, OSM count, ATP spiders -> data/triage.csv (git-ignored)
```
`run` exits 1 if any brand failed or was skipped by the safety rule (0 rows, or under 70% of the last good run), so the scheduled job turns red. With `--deploy` it then calls `VERCEL_DEPLOY_HOOK_URL`, when at least one brand merged. A brand that failed or was skipped keeps its old rows, so a partial run still rebuilds, and the job stays red to show which brands need a local run. The hook URL is a secret and is never printed.

## Weekly run on GitHub Actions
[`.github/workflows/pipeline.yml`](../.github/workflows/pipeline.yml) runs `pipeline run --deploy` every Monday 03:00 MYT (Sunday 19:00 UTC; GitHub may start it a few minutes late). The run report appears in the job summary, and the job turns red if any brand failed or was skipped.

- **Run it by hand:** Actions → *Weekly pipeline* → *Run workflow*. Fill `brands` with comma-separated ids to run only those (empty = all) and untick `deploy` to skip the site rebuild.
- **Repository secrets** (Settings → Secrets and variables → Actions): `DATABASE_URL`, `DATABASE_USER`, `DATABASE_PASSWORD` (the same values the API uses on Render) and `VERCEL_DEPLOY_HOOK_URL` (Vercel project → Settings → Git → Deploy Hooks, branch `main`).
- **Runs never overlap**, and the job stops after 90 minutes.
- GitHub switches scheduled workflows off after 60 days without repository activity. If the Actions tab shows the schedule as disabled, re-enable it there.

## When a site blocks GitHub's servers
Some store locators refuse traffic from cloud (datacenter) addresses. If a brand's row in the job summary says `failed` with a 403 or a timeout while it works from home, run just that brand from your own PC. This is the same code and the same politeness rules, only from your home connection. **Never** work around a block with proxies, spoofed headers or CAPTCHA tricks: if a site blocks you from home too, switch that brand to All the Places, OpenStreetMap or a manual CSV (see [data-sourcing.md](../docs/data-sourcing.md)).

1. Put the database settings in a git-ignored `.env` at the repo root (`DATABASE_URL`, `DATABASE_USER`, `DATABASE_PASSWORD`). Never commit it.
2. Run only the blocked brands:
   ```powershell
   cd pipeline
   $env:UV_CACHE_DIR = "D:\uvcache"
   uv sync
   uv run pipeline run -b anytime-fitness,7-eleven --trigger manual
   ```
   Use the ids from `data/brands.yaml`. Add `--deploy` (and `VERCEL_DEPLOY_HOOK_URL` in `.env`) if you want the site rebuilt afterwards.
3. Read the report at the end. A brand with 0 rows, or under 70% of its last good run, is skipped and the exit code is 1; nothing is closed or overwritten for it.
4. The weekly run keeps working for the other brands. A brand that always fails on GitHub will make every weekly run red, so treat it as a local-only brand and re-run it from your PC when you want it refreshed.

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
