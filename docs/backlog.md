# Backlog (draft v0.1)

> 2026-12-11 · **For review.** Once approved, every item below becomes a GitHub issue, grouped into GitHub milestones, with labels, and goes on a Project board.
> Sources: `mvp-requirements.md` (scope, milestones), `tech-stack-options.md` §9 + Part D (stack, pipeline design), `data-sourcing.md` (rules and risks), `brand-verification.md` (batch 1 brands).

## How we work (lightweight industry flow)

- **Milestones** = deliverable stages (M0–M8 below). **Issues** = 0.5–2 days of work each, with acceptance criteria.
- **Labels:** `area:pipeline` `area:api` `area:web` `area:db` `area:infra` `area:data` `area:docs` · `type:feature` `type:chore` `type:spike` `type:bug` · `priority:high` (only for blockers).
- **Board columns:** Backlog → Ready → In progress → In review → Done.
- **Flow per issue:** branch `<issue#>-short-name` → commits → pull request with `Closes #<n>` → CI green → merge (squash) → issue closes automatically.
- **Definition of done:** acceptance criteria met, tests added where it makes sense, CI green, docs updated if behaviour changed.
- **ADRs:** when a decision changes, add a short file in `docs/adr/` (context, decision, consequences).

Issue IDs below (e.g. `P-3`) are placeholders; GitHub assigns real numbers.

---

## M0 · Foundations
*Goal: repo, CI and the database are ready, so code has somewhere to run.*

| ID | Title | Labels | Acceptance criteria | Depends on |
|---|---|---|---|---|
| F-1 | Create public GitHub repo, labels, milestones and Project board | `area:infra` `type:chore` | Repo pushed with the docs; labels + milestones exist; board shows all issues. Personal details reviewed before the first push | – |
| F-2 | Monorepo layout + contributor basics | `area:docs` `type:chore` | `web/`, `api/`, `pipeline/` folders with READMEs; issue templates (feature, bug, brand) and a PR template in `.github/`; `docs/adr/0002-record-architecture-decisions.md` (0001 was already the stack ADR) | F-1 |
| F-3 | Neon project + PostGIS | `area:db` `area:infra` `type:chore` | Neon project in the Singapore region; `CREATE EXTENSION postgis` works; separate `dev` branch/database; connection strings stored only in a local `.env` (git-ignored) and GitHub secrets | F-1 |
| F-4 | Spring Boot skeleton with Flyway | `area:api` `type:feature` | Spring Boot (Java 21 or 25 LTS) app in `api/` with Maven or Gradle wrapper; `GET /health` returns 200; Flyway runs on start-up; Testcontainers (PostGIS) test proves migrations apply | F-2 |
| F-5 | Initial schema migration (`V1__init.sql`) | `area:db` `type:feature` | Tables: `brands`, `outlets` (`geography/geometry(Point,4326)`, GiST index), `states`, `districts` (polygons, GiST), `staging_outlets`, `geocode_cache`, `pipeline_runs`. Constraints and indexes as in `mvp-requirements.md` §4.1; `docs/data-model.md` lists every table | F-4 |
| F-6 | Load state & district boundaries + population | `area:data` `area:db` `type:feature` | Boundaries from geoBoundaries/OSM and population from OpenDOSM loaded (one-off script or migration); 16 states/FTs and all districts present; source + licence noted in `docs/data-model.md` | F-5 |
| F-7 | CI workflow | `area:infra` `type:chore` | GitHub Actions runs on every PR: API build + tests, pipeline lint (`ruff`) + tests, web lint + build (jobs skip when their folder doesn't exist yet) | F-2 |

## M1 · Pipeline v1 (batch 1 brands)
*Goal: real outlets for the 10 batch-1 brands in the database. Design: `tech-stack-options.md` Part D.*

| ID | Title | Labels | Acceptance criteria | Depends on |
|---|---|---|---|---|
| P-1 | Pipeline package skeleton | `area:pipeline` `type:feature` | `pipeline/` managed by `uv`; `typer` CLI with `fetch`, `normalise`, `load`, `merge`, `run --brands …`; `RawOutlet` pydantic model; config from env vars; `pytest` + `ruff` set up | F-2 |
| P-2 | `brands.yaml` for batch 1 | `area:data` `type:feature` | 10 brands with id, name, category, origin, `franchise_model`, `accepting_franchisees`, `outlet_source`, Wikidata ID, sources (from `brand-verification.md`); schema validated by pydantic | P-1 |
| P-3 | HTTP client with politeness rules | `area:pipeline` `type:feature` | Shared `httpx` client: identifying User-Agent, ≤1 request/s per host, retries with backoff, raw responses saved to `raw/<run_id>/<brand>.json` (git-ignored) | P-1 |
| P-4 | ATP fetcher | `area:pipeline` `type:feature` | Reads `runs/latest.json`, downloads only the needed spiders' GeoJSON, maps properties to `RawOutlet`; works for `familymart_my` (≈506) and `anytime_fitness` filtered to `MY`; test with a fixture | P-3 |
| P-5 | Secret Recipe fetcher (locator JSON) | `area:pipeline` `type:feature` | One request to the outlet endpoint; keeps `country == Malaysia` only (≈365) with lat/lng; fixture test | P-3 |
| P-6 | Marrybrown fetcher (WP REST + pages) | `area:pipeline` `type:feature` | Outlet list from WP REST (≈255), addresses from rendered pages, politely; fixture test | P-3 |
| P-7 | Tealive fetcher (state pages HTML) | `area:pipeline` `type:feature` | 16 state pages parsed (≈744 outlets) with name + address; fixture test | P-3 |
| P-8 | 7-Eleven fetcher (store-locator plugin) | `area:pipeline` `type:spike` | Spike first: confirm the locator response format with one request; then fetcher (≈2,700) or fall back to OSM if it can't be done politely. Outcome written in the issue | P-3 |
| P-9 | Q-Dees, Focus Point, Cleanpro fetchers | `area:pipeline` `type:feature` | Q-Dees WP REST + centre pages (≈261); Focus Point single locator page, Malaysia only (≈207); Cleanpro paginated locator (politely). Fixture test each | P-3 |
| P-10 | OSM fetcher + manual CSV loader (Mixue) | `area:pipeline` `type:feature` | Overpass query by `brand:wikidata` with mirror fallback; CSV loader for `data/manual/<brand>.csv`; Mixue loads from OSM (≈215) | P-3 |
| P-11 | Normalise + geocode | `area:pipeline` `type:feature` | Cleans names/addresses; rejects points outside Malaysia; geocodes missing coordinates via `geopy` Nominatim (1 req/s) with results cached in `geocode_cache`; reports how many failed | P-1, F-5 |
| P-12 | Load to staging | `area:pipeline` `area:db` `type:feature` | Batch insert into `staging_outlets` with `run_id`; `pipeline_runs` row records start/end/status per brand | P-11 |
| P-13 | Merge in PostGIS SQL | `area:pipeline` `area:db` `type:feature` | State/district via `ST_Contains`; dedupe ≤30 m per brand; upsert with `first_seen`/`last_seen`; closures only after 2 successful runs; brands with 0 rows or <70% of last count are skipped and flagged (`tech-stack-options.md` D4). Tested against PostGIS in Docker | P-12, F-6 |
| P-14 | Run report | `area:pipeline` `type:feature` | Per-brand counts, changes vs last run, failures; printed and saved to `pipeline_runs`; non-zero exit if any brand fails | P-13 |

## M2 · API v1
*Goal: the site can read everything it needs from the API.*

| ID | Title | Labels | Acceptance criteria | Depends on |
|---|---|---|---|---|
| A-1 | `GET /brands`, `GET /brands/{id}` | `area:api` `type:feature` | Filters: category, `accepting_franchisees`; includes outlet counts and per-state counts; MockMvc + Testcontainers tests | F-5 |
| A-2 | `GET /outlets?bbox=…` | `area:api` `type:feature` | Returns GeoJSON for the visible map area with brand/category filters; uses the GiST index (`EXPLAIN ANALYZE` noted in the PR); result size capped | F-5 |
| A-3 | `GET /outlets/near` | `area:api` `type:feature` | `lat`, `lng`, `radius_km` (validated, max e.g. 20 km) using `ST_DWithin`; sorted by distance | A-2 |
| A-4 | `GET /meta` | `area:api` `type:feature` | Last successful run time, per-brand status, source credits | P-14 |
| A-5 | OpenAPI + generated TS types | `area:api` `area:web` `type:chore` | springdoc-openapi serves `/v3/api-docs`; `openapi-typescript` generates types into `web/` via a script | A-1 |
| A-6 | Error handling, CORS, caching headers | `area:api` `type:feature` | Problem-details errors; CORS only for the site's domains; `Cache-Control` on read endpoints | A-1 |
| A-7 | Dockerfile + Render deploy | `area:api` `area:infra` `type:chore` | Multi-stage Dockerfile; JVM tuned for 512 MB (`-Xmx256m`, SerialGC); deployed to the Render "Franchise-Map" workspace with the Neon URL as a secret; `/health` live | A-1 |
| A-8 | UptimeRobot keep-alive | `area:infra` `type:chore` | 5-minute check on `/health`; Render hours confirmed within 750/month for this workspace | A-7 |

## M3 · Map UI
*Goal: a usable, deployed map.*

| ID | Title | Labels | Acceptance criteria | Depends on |
|---|---|---|---|---|
| W-1 | Next.js skeleton + Vercel | `area:web` `type:chore` | Next.js (App Router, TypeScript) in `web/`; Tailwind; layout with header/footer; deployed on Vercel Hobby from `main`; API base URL from env | F-2 |
| W-2 | Map page with clustering | `area:web` `type:feature` | MapLibre via `react-map-gl` + OpenFreeMap style; outlets loaded by bbox from the API; clusters at low zoom; OSM attribution visible | W-1, A-2 |
| W-3 | Filters + search | `area:web` `type:feature` | Filter by brand, category, state, "open to franchisees"; filter state kept in the URL; search by brand or place | W-2 |
| W-4 | "Near me" + outlet popup | `area:web` `type:feature` | Browser geolocation (asks permission, works without it); popup shows brand, outlet name, address, source link | W-2, A-3 |
| W-5 | Mobile layout + performance pass | `area:web` `type:chore` | Usable at 375 px width; Lighthouse mobile run recorded; first map paint < 2.5 s on 4G throttling | W-3 |

## M4 · Automation & operations
*Goal: data refreshes itself weekly and the site rebuilds.*

| ID | Title | Labels | Acceptance criteria | Depends on |
|---|---|---|---|---|
| O-1 | Weekly pipeline workflow | `area:infra` `area:pipeline` `type:feature` | GitHub Actions cron (Monday 03:00 MYT) + manual "Run workflow" with a `brands` input; secrets for Neon and the deploy hook; run report in the job summary | P-14 |
| O-2 | Vercel deploy hook after a good run | `area:infra` `type:feature` | Pipeline calls the deploy hook only when the run succeeded; site shows the new "last updated" date | O-1, W-1 |
| O-3 | Local run guide for blocked brands | `area:docs` `type:chore` | README section: running selected brands from your PC when a site blocks GitHub's IPs | O-1 |

## M5 · Brand pages & costs
*Goal: the information a would-be franchisee needs per brand.*

| ID | Title | Labels | Acceptance criteria | Depends on |
|---|---|---|---|---|
| B-1 | Cost fields + collection for batch 1 | `area:data` `type:feature` | `brands.yaml` holds fee/capital/royalty with `source_url`, `source_type`, `as_of`, `quoted_text`; filled only from official pages (Marrybrown, Focus Point so far); "Not publicly disclosed" otherwise | P-2 |
| B-2 | Brand detail page | `area:web` `type:feature` | Static page per brand: description (our own words), status badge (open / benchmark), costs with source and date, mini-map, outlets per state, link to the official franchise page | W-1, A-1 |
| B-3 | Brand list + compare table | `area:web` `type:feature` | Sortable table (category, outlets, fee, capital, royalty, open to franchisees); missing values shown as "not disclosed" | B-2 |

## M6 · Area pages
*Goal: "how crowded is my area?"*

| ID | Title | Labels | Acceptance criteria | Depends on |
|---|---|---|---|---|
| R-1 | Area statistics in SQL | `area:db` `type:feature` | View or table with outlets by brand per state/district, outlets per 100k residents, and brands missing per area; refreshed in the merge step | P-13, F-6 |
| R-2 | `GET /areas`, `GET /areas/{id}` | `area:api` `type:feature` | Serves R-1 with tests | R-1 |
| R-3 | State and district pages | `area:web` `type:feature` | Static page per state (district later): present brands, counts, per-capita figures, "brands not here yet" | R-2, W-1 |

## M7 · More brands
*Goal: grow from 10 to 50 brands in batches (plan: `brand-candidates.md` §D).*

| ID | Title | Labels | Acceptance criteria | Depends on |
|---|---|---|---|---|
| X-1 | Triage script | `area:pipeline` `type:feature` | `pipeline triage brands.yaml` finds franchise/locator links, Wikidata ID, OSM count and ATP spider per brand; writes a CSV for review | P-3 |
| X-2 | Batch 2 brands (10) | `area:data` `area:pipeline` `type:feature` | Triage + human review; fetchers written; verification notes added to `brand-verification.md` | X-1 |
| X-3 | Batch 3 brands (10) | same | same | X-2 |
| X-4 | Batch 4 brands (10) | same | same | X-3 |
| X-5 | Batch 5 brands + benchmark brands | same | Remaining shortlist + ATP benchmark chains (KFC, McDonald's, Pizza Hut, Burger King) | X-4 |

## M8 · Polish & launch
| ID | Title | Labels | Acceptance criteria | Depends on |
|---|---|---|---|---|
| L-1 | About, sources & disclaimer page | `area:web` `area:docs` `type:feature` | Data sources and licences (ODbL, CC0), "independent, not affiliated", "not financial advice", how to report errors or request removal | W-1 |
| L-2 | Error reporting | `area:web` `type:feature` | "Report a problem" link on outlets/brands opens a prefilled GitHub issue (no personal data collected) | W-4 |
| L-3 | SEO + social previews | `area:web` `type:chore` | Titles/descriptions per page, sitemap, Open Graph images for brand pages | B-2 |
| L-4 | Name, domain, README write-up | `area:docs` `type:chore` | Final name chosen; domain set on Vercel (optional); README with screenshots, architecture diagram and lessons learned | all |

---

**Totals:** 9 milestones, 52 issues (7 foundations, 14 pipeline, 8 API, 5 web, 3 ops, 3 brand pages, 3 areas, 5 more brands, 4 launch).

**Suggested order:** M0 → M1 and M2 in parallel (P-1…P-5 first, then A-1/A-2) → M3 → M4 → M5 → M6 → M7 → M8. A first public demo is possible after M3 with ~9 brands.
