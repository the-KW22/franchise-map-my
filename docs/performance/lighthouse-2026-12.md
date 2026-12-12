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
