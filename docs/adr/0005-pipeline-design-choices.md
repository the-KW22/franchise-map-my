---
status: accepted
date: 2026-12-11
issue: "#8"
---
# ADR-0005: Pipeline design choices (Milestone 1)

## Context
[Part D of the tech-stack notes](../tech-stack-options.md#part-d-the-data-pipeline-in-detail-for-the-chosen-stack) fixes the shape: fetch → normalise → load → merge → report, geo work in PostGIS. Building it left a few details open.

## Decisions
1. **Layout.** `pipeline/` is a uv project (`franchise_pipeline`, console script `pipeline`). Curated input lives at the repo root in `data/brands.yaml` and `data/manual/<brand>.csv`; raw responses go to `data/raw/<run>/` (git-ignored).
2. **Database setting.** The pipeline reads `PIPELINE_DATABASE_URL` (a `postgresql://` URI) and otherwise falls back to the API's `DATABASE_URL` / `DATABASE_USER` / `DATABASE_PASSWORD`, accepting the JDBC `jdbc:postgresql://` form. No second variable is needed locally or in GitHub secrets.
3. **All the Places without the 3 GB download.** The ATP fetcher reads `output.zip`'s central directory and the one spider file it needs with HTTP Range requests (three requests per run, later spiders reuse the index). Plain `Range: bytes=-N` is ignored by the server (it streams the whole file), so explicit ranges are used.
4. **Safety rule baseline.** "70% of the last run" compares the rows left after dedupe with the `merged` count of the **last run in which that brand merged OK**. A skipped run never becomes the baseline. A brand with no earlier good run only needs more than 0 rows.
5. **Skipped counts as a failure for the exit code.** `pipeline run` exits 1 if any brand failed *or* was skipped as suspicious, so the scheduled workflow turns red. Other brands in the run are still merged.
6. **Closures.** `outlets.missed_runs` counts consecutive successful runs in which an open outlet was absent; at 2 it becomes `closed`. A skipped or failed brand is not touched at all. An outlet that returns is reopened with `missed_runs = 0`. Rows are never deleted.
7. **Dedupe.** Single-linkage clustering (`ST_ClusterDBSCAN`) in metres (EPSG:3857, about 0.1–1% error at Malaysian latitudes) per brand, keeping the lowest `source_priority`, then the smallest outlet id.
8. **Outlet ids.** `source_ref` comes from the source's own id (ATP `ref`/feature id, WordPress post id, OSM `node/123`). Sources without ids (Focus Point) use a slug of name plus a hash of the address, so a changed address looks like a new outlet and the old one closes after two runs.
9. **Politeness.** One shared `PoliteClient`: identifying User-Agent with the repo URL, at most 1 request/s per host, retries with backoff on 429/5xx (honours `Retry-After`), never retries 4xx. Fetchers send ordinary `Accept` / `X-Requested-With` headers where an endpoint needs them; nothing is spoofed and no block is worked around.

## Consequences
- A new brand is a `brands.yaml` entry plus, at most, one small module in `fetchers/`.
- Q-dees costs one request per centre page (about 4.5 minutes at 1 request/s). Tealive geocoding of about 740 addresses takes about 12 minutes on the first run and is cached afterwards.
- The ATP trick depends on the server keeping Range support; the test suite covers the zip logic, not the live server.
- Outlets are never removed, so area statistics (#41) must filter on `status = 'open'`.
