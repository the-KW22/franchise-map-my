---
status: accepted
date: 2026-12-13
issue: "#41, #42, #43"
---
# ADR-0011: Area statistics, `/areas` and state pages (Milestone 6)

## Context
M6 answers "how crowded is my area?". The tables `states` and `districts` already hold polygons and 2024 population, and the merge step already stamps every outlet with `state_id` and `district_id`. [ADR-0006](0006-api-v1-design-choices.md) left `/areas` for this milestone.

## Decisions
1. **Counts live in a materialized view, ratios in a plain view.** `area_brand_counts` (migration V6) holds open outlets per brand per state and per district. `area_stats` is a plain view on top: totals, outlets per 100k residents, brands present and brands missing. The pipeline runs `REFRESH MATERIALIZED VIEW area_brand_counts` once after the brands of a run are merged (full run and `pipeline merge`). Until then the API serves the previous counts. This keeps the heavy `GROUP BY` out of requests and needs no extra table to keep in sync.
2. **"Missing" ignores benchmark brands.** A brand counts as missing in an area when `accepting_franchisees <> 'no'` and it has no open outlet there. Brands with `no` ("Benchmark only", [ADR-0010](0010-brand-pages-and-cost-provenance.md)) can still appear under "brands here", but a would-be franchisee cannot open them, so listing them as a gap would mislead. `unknown` counts as missing.
3. **Per 100,000 residents uses the 2024 DOSM population** already in the tables. Areas without a population get `null`, shown as "n/a".
4. **Ids are slugs, districts are nested under their state:** `GET /areas` (states; `?level=district[&state=slug]` for districts), `GET /areas/{state}` and `GET /areas/{state}/{district}`. District slugs are only unique within a state, so a single flat id would be ambiguous. Detail responses add `brands` (with per-100k) and `missingBrands`. Responses are cached 5 minutes like `/brands`.
5. **Only state pages are built now** (`/areas`, `/areas/[state]`), as the backlog says "district later". The API already serves districts, so district pages need no backend change. Pages follow the brand pages: built per state at deploy time, daily revalidation, and a message instead of a failed build when the API is down.
6. **Wording:** every page says "not here yet" can also mean we have not found the brand's outlets, and to verify with the franchisor. There is no ranking or "best area" score.

## Consequences
- V6 must run (API redeploy) before `/areas` works, and the pipeline needs the privilege to refresh the view (it owns the schema objects through the same Neon role as Flyway).
- A brand added to `brands.yaml` shows as missing everywhere straight away; its counts appear after its first merge.
- With about 10 brands and sample data in Neon the figures are small; they become meaningful after a real run and M7.
- District pages and district-level search can come later without an API change.
