---
type: raw-session
date: 2026-12-13
issues: [30, 34, 60]
pr: "#61, #62, #63"
ingested: true
---
# Raw session: Milestone 3 deploy and first-paint performance (2026-12-13)

A raw record of one working session: what was asked, what was observed, what broke. It is not edited afterwards. The cleaned-up facts are copied into the wiki notes listed under "Ingested into".

## Request
Merge the Milestone 3 PRs (#61, #62), get the site live on Vercel against the Render API and Neon, run Lighthouse on the live site, explain why it is slow, then fix the first three causes only (issue #34).

## Observations
- **Merge order:** #62 was stacked on #61. After #61 merged, #62 needed a rebase onto `main` (stash, rebase, `--force-with-lease`, retarget to `main`) before it could merge.
- **Vercel "failed" deploys:** the two failed production builds were from before `web/` existed on `main`. The first build after #62 was READY. The project id differed from the one first used (`prj_cCK4r0x3dVyaC8admsZvkcjLPK4N`), so a 404 on update meant "wrong id", not "no project".
- **Vercel settings that mattered:** Deployment Protection (SSO) off so the public site is reachable; root directory `web`; `NEXT_PUBLIC_API_BASE_URL` set for production and preview.
- **CORS:** the Render service needed both Vercel addresses in `CORS_ALLOWED_ORIGINS` (`franchise-map-my.vercel.app` and the team-scoped alias). Checked with curl for both origins.
- **Neon:** schema already present (16 states, 3 Flyway migrations, PostGIS). Sample fixture loaded: 4 SAMPLE brands, 472 outlets; 79 outlets have `state_id` NULL because their points fall outside the state polygons.
- **Live Lighthouse (mobile, 13.8):** default profile score 60 to 61, FCP and LCP 1.5 s, TBT 2.3 to 3.4 s, Speed Index 15.9 to 16.6 s. No throttling: Speed Index 1.4 s. Network throttling only: 14.4 s. So the cost is bytes and round trips, not CPU or the backends.
- **Where the bytes went (Slow 4G, about 2.5 MB):** glyphs 1.19 MB in 23 requests (non-Latin ranges requested because Positron's `text-field` appends `name:nonlatin`), z3 vector tiles 0.65 MB, JavaScript 424 KB gzip, MapLibre worker 123 KB, sprite 117 KB.
- **Request order:** HTML, app chunks, MapLibre chunk found late, style and worker, TileJSON and sprite, tiles, glyphs. The cluster request waited for the map `load` event and started at 17.8 s, though the API answers in about 45 ms.
- **react-map-gl 8:** `Source` and `Layer` wait for `styledata`, so data can be fetched before the style is ready.
- **Chrome:** `<link rel=preload as="worker">` is unsupported (console warning); `as="fetch"` with `crossorigin` works but logs "preloaded but not used" because MapLibre's worker request does not reuse it exactly. `name:latin` keeps diacritics and pulled in extra glyph ranges; putting `name_en` first cut glyph files from 5 to 2.
- **After fixes 1 to 3 (local prod build, live tiles):** Speed Index 9.9 to 10.1 s (default mobile), 8.8 s (network only), 1.1 s unthrottled; page weight 1.3 MB; cluster request at 5.2 s instead of 17.8 s.

## What was built
PR #63 (squash commit `2ff807b`): `web/src/lib/mapStyle.ts` (slim style plus TileJSON inlining, with tests), early first request in `MapView`, style fetch started from `MapPageLoader`, preload links in `layout.tsx`, worker cache header in `next.config.ts`, `docs/performance/lighthouse-2026-12.md` extended, `docs/log/2026-12-13.md`.

## Mistakes and fixes during the session
- My "cpu-only" and "desktop-ish" Lighthouse configs did not apply their flags (one reproduced the default, one returned no metrics). Only the no-throttle and network-only runs were valid isolation runs.
- Git Bash rewrote `/tmp/seed.sql` when copying into a container; `MSYS_NO_PATHCONV=1` fixed it.
- First `docker cp` target path was wrong, so the local seed ran on an empty file and the cluster endpoint returned no features until it was redone.
- A `next start` was left on port 3000 and the restart failed with `EADDRINUSE`; stopped it by process id and started again.
- Merging #61 and #62 auto-closed #30 and #34 although their criteria were open; both were reopened with comments.

## Open at the end
- First map paint under 2.5 s on Slow 4G is **not met** (about 10 s). It needs a static first view or a Malaysia-only basemap.
- #34 was closed by the owner's decision to move on; the gap is recorded on the issue. #30 was verified and closed.
- Live site still shows sample data only. Not re-measured with Lighthouse on the deployed site after #63.

## Decisions taken
See [ADR-0008](../adr/0008-slim-basemap-style.md).

## Ingested into
- [adr/0008-slim-basemap-style.md](../adr/0008-slim-basemap-style.md): the style trimming decision and its costs.
- [performance/lighthouse-2026-12.md](../performance/lighthouse-2026-12.md): live-site numbers, analysis, before and after.
- [log/2026-12-13.md](../log/2026-12-13.md): the day's note.
- [Home.md](../Home.md): index entries for the raw session, ADR-0007, ADR-0008, the dev log and the performance note.
