---
type: raw-session
date: 2026-12-13
issues: [41, 42, 43]
pr: "#66"
ingested: true
---
# Raw session: Milestone 6, area pages (2026-12-13)

A raw record of one working session: what was asked, what was observed, what broke. It is not edited afterwards. The cleaned-up facts are copied into the wiki notes listed under "Ingested into".

## Request
Look into Milestone 6 and go through the project; complete it (R-1 #41, R-2 #42, R-3 #43); commit; push and open a PR; merge it; move the board cards; record and ingest this session.

## Starting point
- M0 to M5 merged (last: PR #65). The branch was `docs/m5-session-notes`, equal to `main`, with the M5 notes and ADR-0010 uncommitted.
- `states` (16) and `districts` (160) already held polygons and 2024 population; the merge already stamped `state_id` and `district_id` on outlets. ADR-0006 and ADR-0007 had both deferred `/areas` and area-aware search to M6.
- `gh api .../milestones` returned 404: milestones are only labels in the issue titles (`M6 · Area pages`), found with `gh issue list`.

## What was built
- **R-1:** `V6__area_stats.sql`: materialized view `area_brand_counts` (level, area_id, brand_id, outlets; open outlets only) with a unique index, and plain view `area_stats` (totals, `outlets_per_100k`, `brands_present`, `brands_missing`). `merge.refresh_area_stats(conn)` is called after the merge loop in `runner.run_pipeline` and in `pipeline merge`.
- **R-2:** `Area`, `AreaController`: `/areas` (`level`, `state`), `/areas/{state}`, `/areas/{state}/{district}`; cache 5 min in `WebConfig`; `AreaApiTest` with 7 cases.
- **R-3:** `lib/api.ts` types and `getAreas`/`getArea`, `lib/areaFormat.ts`, `AreaDetail`, `AreaTable`, `app/areas/page.tsx`, `app/areas/[state]/page.tsx`, Areas link in the header; component tests.
- Docs: ADR-0011, data model, READMEs, dev log.

## Decisions taken
- Counts in a materialized view refreshed once per run; ratios in a plain view on top.
- "Missing" = brands with `accepting_franchisees <> 'no'` and no open outlet in the area (benchmarks excluded, `unknown` included).
- Districts nested under the state in URLs because district slugs are only unique per state.
- Only state pages now; the API already serves districts.
- One branch (`41-area-pages`) and one commit for the three chained issues, instead of one branch each.
See [ADR-0011](../adr/0011-area-pages.md).

## Mistakes and fixes during the session
- `./mvnw` failed with "release version 25 not supported": the shell defaulted to JDK 21. Fixed by pointing `JAVA_HOME` at JDK 27 (already documented in the API README).
- `uv run` failed with "cannot move the file to a different disk drive": `UV_CACHE_DIR` had to be on the D: drive (already in the dev log gotchas).
- The first API run failed with "column name outletsPer100k was not found": Spring's `SimplePropertyRowMapper` maps the property to `outlets_per100k`, not `outlets_per_100k`. The SQL now aliases the column that way.
- The first pipeline test expected a closure after two runs, but the second run had 2 of 3 rows, under the 70% safety limit, so the brand was skipped. The test now stages 3 Kuala Lumpur outlets plus 1 in Kuching.
- A first `wrap_up` offered a commit button that the app did not allow; it was called again without it.

## Verification
Pipeline 52 passed (ruff clean); API all tests passed; web 98 passed, lint and `tsc` clean, `next build` listed `/areas` and `/areas/[state]`. CI on PR #66: api, pipeline, web, detect and Vercel all passed. PR #66 squash-merged as `aeb1f64`; cards #41 to #43 moved from Backlog to Done.

## Open at the end
- **Not verified:** nothing has been run against Neon or the live API. Render must redeploy so V6 runs; until then `/areas` fails and the area pages show their "could not be loaded" message.
- The area counts fill only after the next real pipeline run; Neon still holds sample data.
- Figures are small with about 10 brands until M7.
- The Neon role used by the pipeline must be allowed to refresh the view (assumed, as it owns the Flyway objects).
- District pages and district search are not built.

## Ingested into
- [adr/0011-area-pages.md](../adr/0011-area-pages.md): the decisions above.
- [data-model.md](../data-model.md): `area_brand_counts`, `area_stats`, the `/areas` row in the API table, the refresh step.
- [log/2026-12-13.md](../log/2026-12-13.md): the Milestone 6 section and the row-mapper gotcha.
- [Home.md](../Home.md): ADR-0011 and this raw session in the indexes.
- [api/README.md](../../api/README.md) and [web/README.md](../../web/README.md): the new endpoints and routes.
