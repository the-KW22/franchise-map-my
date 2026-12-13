# Lighthouse mobile run, 2026-12-12 (W-5, #34)

**Setup:** production build (`npm run build && npx next start`) on localhost, Lighthouse 13.8 headless Chrome, mobile preset, simulated throttling (Slow 4G, 4x CPU slowdown), local API with 472 sample outlets. Not yet run against the Vercel deployment: the site is not deployed, so network and cold-start effects of Render and Neon are not included.

| Run | Performance | Accessibility | Best practices | SEO | FCP | LCP | TBT | Speed Index |
|---|---|---|---|---|---|---|---|---|
| 1 | 70 | 100 | 96 | 100 | 0.8 s | 0.8 s | 2,870 ms | 3.1 s |
| 2 | 72 | 100 | 96 | 100 | 0.8 s | 0.8 s | 2,040 ms | 2.6 s |
| 3 | 71 | 100 | 96 | 100 | 0.8 s | 0.8 s | 2,560 ms | 2.8 s |
| 4 (after `preconnect` hints) | 71 | n/a | n/a | n/a | 0.8 s | 0.8 s | 2,620 ms | 2.9 s |
| 5 (after `preconnect` hints) | 71 | n/a | n/a | n/a | 0.8 s | 0.8 s | 2,250 ms | 2.9 s |

## Reading
- LCP is the static shell ("Loading map…"), so it says little about the map. **Speed Index (2.6 to 3.1 s) is the closest number to "first map paint"** and is slightly **above the 2.5 s target** under this throttling.
- The cost is JavaScript: total blocking time of 2 to 3 s comes from MapLibre GL initialising on a 4x slowed CPU.
- `preconnect` to the tile host and the API changed nothing measurable.

## Not done, candidates if the target stays missed on the deployed site
- Start the first cluster request before the map has finished loading its style (it now waits for `onLoad`).
- Lazy-load MapLibre after first paint behind a lightweight static map preview.
- Re-measure on Vercel with the real Render API; the 4x CPU slowdown is harsher than most real phones.

## Live site, Vercel + Render + Neon (2026-12-12)

Same method (Lighthouse 13.8, mobile, simulated Slow 4G, 4x CPU), against https://franchise-map-my.vercel.app with the sample data. The map renders with clusters and no console errors.

| Run | Performance | FCP | LCP | TBT | Speed Index |
|---|---|---|---|---|---|
| 1 | 60 | 1.5 s | 1.5 s | 3,040 ms | 16.6 s |
| 2 | 60 | 1.5 s | 1.5 s | 3,430 ms | 16.6 s |
| 3 | 61 | 1.5 s | 1.5 s | 2,290 ms | 15.9 s |

**The "first map paint under 2.5 s" target is not met on the live site under this throttling.** The local numbers above were far lower than this and should not be trusted as a proxy.

Where the time goes (run 1, simulated network): the map script starts at about 5.5 s, then the chain is style (`/styles/positron`) -> tile JSON -> first vector tiles (about 4 s each) -> dozens of glyph (`/fonts/*.pbf`) requests of 5 to 7 s each. The cluster request to the API is not the bottleneck (about 0.6 s).

Candidates, in order of likely payoff: fewer font ranges (a style with fewer text layers, or a self-hosted minimal style), start the cluster request before the style finishes, lazy-load MapLibre behind a static preview. A real-device check (e.g. WebPageTest on a mid-range phone) is worth doing before optimising, since the 4x CPU and Slow 4G simulation is harsher than most real phones.

## Why the live Speed Index is about 15 s (analysis, 2026-12-13)

Isolating the causes with the same live URL:

| Setting | Performance | FCP | TBT | Speed Index |
|---|---|---|---|---|
| No throttling (this machine) | 86 | 0.3 s | 560 ms | **1.4 s** |
| Network throttling only (Slow 4G, no CPU slowdown) | 79 | 1.5 s | 430 ms | **14.4 s** |
| Both (the default mobile profile) | 60 | 1.5 s | 2,400 to 3,400 ms | 15.9 to 16.6 s |

**It is a bytes-and-round-trips problem, not a CPU or backend problem.** Unthrottled, the first map paint is about 1.4 s. Backends are fast (Vercel static from `sin1`, API about 100 ms, tiles on Cloudflare, cache headers fine). Under Slow 4G (1.6 Mbps) the page moves about 2.5 MB, which is roughly 12 s of pure transfer:

| What | Size | Notes |
|---|---|---|
| Glyph (font) files | **1.19 MB** in 23 requests | Each range is 35 to 77 KB (full Noto Sans). Positron asks for Regular, Italic and Bold, and for non-Latin ranges because labels carry local scripts. |
| Vector tiles at the start zoom | **0.65 MB** (z3: 370 KB + 290 KB) | Low-zoom world tiles are heavy. z4 is about 375 KB for the same view, z5 about 100 KB per tile. |
| Our JavaScript | 424 KB gzip | MapLibre is 273 KB of it. |
| MapLibre worker file | 123 KB | Requested late, after the map is created. |
| Style sprite (`ofm@2x.png`) | 117 KB | Only used for POI icons and road shields. |

**Dependency chain (Slow 4G, network only):** HTML 0.6 s, then app chunks (to 2.1 s), then the MapLibre chunk is only discovered after those run (2.2 to 4.4 s), then style and worker (4.8 s), then tile JSON and sprite (5.4 s), then tiles (6.2 to 10.4 s), then glyphs (10.1 to 17 s), and **the cluster request only starts at 17.8 s** because it waits for the map `load` event, which waits for glyphs. Real-browser (unthrottled) timings show the same order: clusters requested at 3.4 s although the API answers in 45 ms.

### Fix candidates, by expected payoff
1. **Start the cluster request at mount, not on map `load`.** Free, removes the longest wait for the pins.
2. **Cut glyph bytes.** Rewrite the Positron style on load (MapLibre `transformStyle`) to use one font (Regular) and Latin names only (`name_en`/`name:latin`). Expected: 1.19 MB to roughly 100 KB (Latin 0-255 is 42 KB per font).
3. **Preload the worker file and style JSON** with `<link rel="preload">`, so they no longer wait for the MapLibre chunk. Drop the sprite (remove the 8 icon layers) to save 117 KB.
4. **Static first view** (inline SVG of Malaysia from our own boundaries, shown until MapLibre is ready). The only option that can bring the Speed Index near the 2.5 s target on Slow 4G, because the basemap bytes alone (about 1 MB with the fixes above) take over 5 s at 1.6 Mbps.
5. **Self-hosted Malaysia-only basemap (PMTiles)** instead of world tiles: structural fix for tile bytes, but new infrastructure and an ADR.

Items 1 to 3 should bring the Slow 4G Speed Index from about 15 s to roughly 6 to 8 s (estimate, not yet measured). Without item 4 or 5 the 2.5 s target is not reachable under this profile.

## After fixes 1 to 3 (branch `34-map-perf`, 2026-12-13)

Changes: first data request at the style's first `styledata` instead of the map's `load`; slimmed Positron style (Latin English names only, italic mapped to regular, no sprite, TileJSON inlined, style fetched before MapLibre loads); `preload` hints for the style and the worker file, and a one-day cache header for the worker.

Measured on a local production build against live OpenFreeMap tiles and a local API with the sample data (Lighthouse 13.8, mobile). Not yet measured on the deployed site; the "before" numbers for the same setting are the live-site table above.

| Setting | Before (live) | After (local build) |
|---|---|---|
| Default mobile (Slow 4G + 4x CPU), Speed Index | 15.9 to 16.6 s | **9.9 to 10.1 s** (3 runs) |
| Performance score, default mobile | 60 to 61 | 64 to 66 |
| Network throttling only, Speed Index | 14.4 s | 8.8 s |
| No throttling, Speed Index | 1.4 s | 1.1 s |
| Page weight | about 2.5 MB | 1.3 MB |
| Glyph files | 23 requests, 1.19 MB | 2 requests, about 86 KB |
| Cluster request starts (Slow 4G, network only) | 17.8 s | 5.2 s |

The **2.5 s target is still not met** under Slow 4G. What remains is mostly bytes we do not control or have not changed: the z3 vector tiles (650 KB), our JavaScript (424 KB gzip, of which MapLibre 273 KB), and the MapLibre worker (123 KB), all on a 1.6 Mbps link; the MapLibre chunk is also only discovered after the first app chunks run (about 2 s on Slow 4G). Next steps if the target matters: static first view, or a Malaysia-only basemap (see the analysis above).

Trade-offs of the slimmed style: city dots and road shields are gone (their text stays), state and water names are no longer italic, and a place with no English name falls back to its local name.
