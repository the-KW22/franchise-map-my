---
type: raw-session
date: 2026-12-14
issues: [67, 69, 71, 72, 74]
pr: "#68, #70, #73, #75"
ingested: true
---
# Raw session: geocoding recovery, sample-data cleanup and FamilyMart (2026-12-14 to 2026-12-16)

A raw record of one working session: what was asked, what was observed, what broke. It is not edited afterwards. The cleaned-up facts are copied into the wiki notes listed under "Ingested into".

## Request
After the first real pipeline run: fix the 834 outlets that geocoding dropped; raise the workflow timeout; merge and rerun; look at every remaining failure; pin mall, street and lot addresses at the building or street instead of dropping them; try the outlet name for Marrybrown; switch to another brand and raise an issue for Marrybrown; check FamilyMart; delete the sample data; rebuild the site; record and ingest this session. Each commit, push, PR and merge was asked for separately.

## Starting point
- The first real run (2026-12-13) kept 4,823 outlets; Tealive, Marrybrown, Focus Point, Q-dees and Cleanpro had lost 834 between them to Nominatim misses that were cached for good.
- Neon production still held the 4 `sample-*` brands (472 outlets) next to the real data.

## What was done
- **#67 / PR #68:** cleaner street-level queries, a flagged postcode fallback, `location_approximate` (V7), misses versioned by `GEOCODE_VERSION`. Rerun: 5,410 real open outlets, 454 approximate.
- **#69 / PR #70:** workflow timeout 90 to 240 minutes, because the retry looks every cached miss up again.
- **#71 / PR #73:** lot numbers no longer read as postcodes, repeated address parts dropped, Brunei addresses counted as outside Malaysia, then building, street, mall-name-alone and outlet-name fallbacks. Rerun: 5,567 real open outlets, 611 approximate; Marrybrown 120 to 218 of 255.
- **#72:** Marrybrown raised as its own issue (37 still fail); the user chose to move on to other work.
- **#74 / PR #75:** `get_range` retries a 200 or 5xx and never reads a 200 body; ADR-0012 and the dev log brought up to date.
- Deleted the 4 sample brands and 472 outlets from Neon production after an explicit yes, in one transaction; nothing else referenced them. Redeployed the site on Vercel twice (once by hand, once by the pipeline's deploy hook).

## Observations
- Marrybrown's source has short addresses with no state or postcode; only 27 of 255 had a postcode. Local probe runs of the same normalise code: 120 kept live, 139 with building and street fallbacks, 235 with the outlet-name hint, 218 once chain-named hints were made safer.
- A name-only hint once landed 31 km away ("Marrybrown Petronas Seksyen 15" matched a different Petronas). Among 11 pairs with both a postcode and a hint the median gap was 2.7 km.
- Of 116 Marrybrown failures at the 139 stage: 77 street-only, 17 mall-type, 11 chain or petrol, 11 neither.
- FamilyMart failed twice on the GitHub runner with `ignored the Range header (status 200)` (full run, then a `brands=familymart` retry), yet the same fetch from a PC returned 506 outlets, and Anytime Fitness from the same zip worked in the same run. The cause was never found. The safety rule held: the brand was skipped and its 502 outlets stayed on the map. A partial run also blocks the site rebuild, since the deploy hook fires only after a fully successful run.
- After the retry change the FamilyMart-only run succeeded (506 fetched, 502 updated); the log did not show whether a 200 was retried or never came.
- After the sample delete the API listed 10 brands, but `/brands/sample-tea` on the site still returned 200 (a page built earlier) until the rebuild; then 404.

## Decisions taken
- `precision = 'postcode'` now means "approximate" in general: building, street or postcode area. Recorded in [ADR-0012](../adr/0012-postcode-geocoding-fallback.md).
- Chain names (petrol brands, Giant, Aeon, Tesco and so on) are never looked up alone.
- Leave FamilyMart rather than build an OpenStreetMap fallback; try the retry first. No workaround for a block.
- No town-level fallback yet; it is coarser than a postcode and needs its own decision.

## Mistakes and fixes during the session
- A space in a regex character class broke the unit-part test; removed.
- The postcode tail query was not flagged approximate when a street-level variant produced the same string; the loop now compares against the fallback.
- A slice-based replace in `test_normalise.py` duplicated tests (ruff caught it); restored the file and redid the edits.
- An existing test saw an extra lookup because generic names like "Shop" produced a hint; `place_hint` now returns nothing unless the name starts with the brand name.
- A probe script lost ten minutes because its output folder did not exist.
- The first Auto-fix call was denied by the permission check until the user allowed that exact call.
- A message of mine made the FamilyMart failure sound like missing pins; the map had all 502 from the first run. Only the refresh and the weekly rebuild were affected.

## Verification
Pipeline 55 tests outside the database tests pass and ruff is clean (the 15 database tests need Docker, which was not running locally; they ran in CI). API 50 tests passed after V7. Web: `OutletCard` tests, `tsc` and prettier clean. CI on PRs #68, #70, #73 and #75 passed. Live: API `/brands` lists 10 brands and `/brands/sample-tea` is a 404 on the API and the site; Neon production holds 10 brands and 5,567 outlets.

## Open at the end
- Marrybrown: 37 outlets still without a pin ([#72](https://github.com/the-KW22/franchise-map-my/issues/72)).
- Whether the FamilyMart retry holds is only known after Monday's scheduled run.
- The GitHub schedule auto-disables after a period without repository activity; not yet checked.
- Cleanpro, Anytime Fitness and Mixue counts are below the press figures.
- Brand descriptions still need proofreading.
- The brand and area pages were not re-read for outlet counts after the data change.
- Milestone 7 not started: the triage script ([#44](https://github.com/the-KW22/franchise-map-my/issues/44)) comes first, then batches #45 to #48; a separate agent takes it from here.

## Ingested into
- [adr/0012-postcode-geocoding-fallback.md](../adr/0012-postcode-geocoding-fallback.md): the fallback steps, the hint rules and the run numbers.
- [log/2026-12-14.md](../log/2026-12-14.md) and [log/2026-12-16.md](../log/2026-12-16.md): the day-by-day record, cleanup and FamilyMart.
- [Home.md](../Home.md): the dev log and raw session indexes.
