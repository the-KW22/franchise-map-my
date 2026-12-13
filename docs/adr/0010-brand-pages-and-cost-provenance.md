---
status: accepted
date: 2026-12-13
issue: "#38, #39, #40"
---
# ADR-0010: Brand pages and cost provenance (Milestone 5)

## Context
[Data sourcing §4.2](../data-sourcing.md) says every cost value carries a source URL, source type, date and quoted text. The `brands` table only had URL and date, and the site had no brand pages. The "benchmark" badge and the build behaviour of static pages were also open.

## Decisions
1. **Provenance is stored once per brand**, not per figure: `cost_source_url`, `cost_as_of`, `cost_source_type` (official, media or blog) and `cost_quoted_text`. Each brand has one source page today; per-figure sources can come later if a brand needs two. If a brand has any figure the pipeline requires all four fields and rejects them when there is no figure. The database does not enforce the two new fields, so existing rows migrate.
2. **Quotes are copied from the live page**, fetched once, not from our notes. Costs only come from the brand's own pages. Tealive's figure comes from its own 2023 support article, marked `official` and flagged in the yaml.
3. **Descriptions live in `brands.yaml`** (required, our own words) and reach the page through a `description` column and the API, so there is one source of truth.
4. **Status badge from `accepting_franchisees`:** yes is "Open to franchisees", no is "Benchmark only", unknown is "Not confirmed". No new database value.
5. **Pages are built per brand at deploy time** (`generateStaticParams` from `/brands`). If the API is unreachable at build time, brand pages render on first visit (revalidated daily) and `/brands` shows a message and retries within the hour, so an asleep API never fails a deploy.
6. **The mini-map reuses `MapView`** filtered to one brand, with wheel zoom off so scrolling the page does not move it.
7. **The table never ranks:** default sort is by name, missing values always sort last, and every page says to verify with the franchisor.

## Consequences
- Migrations V4 and V5 must run (API redeploy) and the pipeline must sync `brands.yaml` before the live pages show the new fields.
- Brand pages are as fresh as the last deploy or revalidation; the weekly deploy hook rebuilds them after a good run.
- A per-figure source model would need a new table or JSON column.
