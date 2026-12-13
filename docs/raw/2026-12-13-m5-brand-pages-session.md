---
type: raw-session
date: 2026-12-13
issues: [38, 39, 40]
pr: "#65"
ingested: true
---
# Raw session: Milestone 5, brand pages and costs (2026-12-13)

A raw record of one working session: what was asked, what was observed, what broke. It is not edited afterwards. The cleaned-up facts are copied into the wiki notes listed under "Ingested into".

## Request
Look into Milestone 5 and go through the project; then build B-1 (#38), B-2 (#39) and B-3 (#40) in order; commit with sensible messages; push and open a PR; turn on Auto-fix; merge it; finally record and ingest this session.

## Observations
- **State at the start:** M0 to M4 closed; M5 had three open issues in Backlog. `brands.yaml` had costs for Marrybrown, Focus Point and (from a 2023 support article) Tealive; the other seven brands had none. The `brands` table already had `cost_source_url` and `cost_as_of` with a CHECK, but nothing for `source_type` or `quoted_text`, which #38 asks for. The only web page was the map; `getBrands` existed in `api.ts` but no brand route did.
- **Quotes:** `brand-verification.md` held paraphrases, not exact text, so the three official pages were fetched once each (2 s apart, normal user agent) to copy exact snippets. Marrybrown and Focus Point matched the notes; Tealive's support article says "RM400k - RM650k".
- **Open design questions noticed:** the issue's "benchmark" status has no database value (`accepting_franchisees` is yes, no or unknown); Tealive's source is a support article, not a franchise page; the map layout is a full-height flex column, so pages need their own scroll wrapper.
- **Tooling:** `uv` failed with "cannot move the file to a different disk drive" until `UV_CACHE_DIR` pointed at the same drive as the temp folder. Maven failed with "release version 25 not supported" because `JAVA_HOME` pointed at JDK 21; JDK 27 was installed and worked. `mvnw -q test` piped through `tail` hid the exit code, so results were read from the surefire reports.
- **Build:** `next build` with no API running failed on the new `/brands` page ("Could not reach the server") because it was prerendered. Brand pages survived because `generateStaticParams` already swallowed the error.
- **Visual check:** a 30-line mock API (brands, one brand with state counts, empty GeoJSON) plus `next dev` was enough to check both pages in the browser pane; the mini-map showed "No outlets in this view" as expected. Both processes were stopped by port afterwards.
- **PR:** #65 opened from `39-brand-detail-page`, stacked on the unmerged B-1 commit, closing #38, #39 and #40. All six checks passed. The only comment was the Vercel bot's "Ready" preview note. Squash-merged as `fffeac5`; the issues closed automatically.
- **Tests at the end:** pipeline 51, API 42, web 94; ruff, eslint and `next build` clean.

## What was built
- **B-1:** `V4__cost_provenance.sql` (`cost_source_type`, `cost_quoted_text`); `BrandConfig` requires all four provenance fields when any cost is set and rejects them when none is; loader, API record and `schema.d.ts` updated; `brands.yaml` filled for three brands.
- **B-2:** `V5__brand_description.sql` and a required `description` in `brands.yaml` (ten short descriptions); `getBrand`; `/brands/[id]` with `BrandDetail`, `BrandMiniMap` (reuses `MapView`, new `scrollZoom` prop) and `lib/brandFormat.ts`; daily `revalidate`.
- **B-3:** `lib/brandSort.ts`, `BrandTable` and `/brands` with hourly `revalidate` and an error message instead of a failed build; Map and Brands links in the header.

## Mistakes and fixes during the session
- The first call to turn on Auto-fix omitted the PR `url`; it is required with `auto_fix`.
- A `git stash push --keep-index` / `pop` was run to check staging, which was unnecessary; nothing was lost, but the staged set was reset and redone in B-2, B-3 order so each commit builds on the last.
- A first Python one-liner meant to patch `brands.yaml` never saved its output; the real edits were made with the edit tool.
- The Marrybrown quote was first drafted from the notes; it was replaced with the text copied from the live page.

## Open at the end
- **Not verified:** the pages have not been seen against the real API or Neon. Render must redeploy so V4 and V5 run, then the pipeline's brand sync fills the new columns; until then live pages show no descriptions or cost sources.
- Board cards for #38 to #40 not moved (issues are closed).
- Tealive is marked `official` from a 2023 support article; the owner may prefer "not disclosed".
- The ten descriptions are drafted from the verification notes and have not been proofread by the owner.
- Neon still holds sample data (see the M4 raw note).

## Decisions taken
See [ADR-0010](../adr/0010-brand-pages-and-cost-provenance.md).

## Ingested into
- [adr/0010-brand-pages-and-cost-provenance.md](../adr/0010-brand-pages-and-cost-provenance.md): per-brand provenance, description in yaml, status mapping, build and revalidate behaviour.
- [data-model.md](../data-model.md): provenance fields and `description` on `brands`.
- [log/2026-12-13.md](../log/2026-12-13.md): the day's note, including the open items.
- [Home.md](../Home.md): index entries for this raw session and ADR-0010.
- [web/README.md](../../web/README.md): brand routes (already in PR #65).
