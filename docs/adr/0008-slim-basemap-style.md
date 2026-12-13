---
status: accepted
date: 2026-12-13
issue: "#34"
---
# ADR-0008: Slim the basemap style for first paint

## Context
On the live site, Slow 4G first map paint is a Speed Index of about 16 s against a 2.5 s target ([analysis](../performance/lighthouse-2026-12.md)). The stock OpenFreeMap Positron style costs about 1.3 MB in glyphs and sprite before the map is usable, and our first data request waited for the map's `load` event.

## Options considered
1. **Trim the style at runtime, request data earlier, preload** (cheap, keeps OpenFreeMap).
2. A static first view (image or SVG) shown until the map is ready.
3. A self-hosted Malaysia-only PMTiles basemap.

## Decision
Option 1 only, in `web/src/lib/mapStyle.ts`: labels show the English or Latin name (`name_en` first), italic maps to regular, the sprite and icon images are dropped, and the TileJSON is inlined. The style is fetched before MapLibre loads and preloaded in the HTML head; the first cluster request starts at the first `styledata`. Options 2 and 3 are deferred.

## Consequences
- Speed Index on Slow 4G went from about 16 s to about 10 s and page weight from 2.5 MB to 1.3 MB; the 2.5 s target is **not met**, and #34 was closed with that gap recorded.
- City dots and road shields are gone, state and water names are not italic, and places without an English name show their local name.
- We now depend on the structure of Positron's `text-field` expressions; if OpenFreeMap changes the style, `slimStyle` leaves unknown layers alone and falls back to the stock style URL if the fetch fails.
- Revisit options 2 or 3 if the target matters; a Malaysia-only basemap would also remove the third-party tile dependency.
