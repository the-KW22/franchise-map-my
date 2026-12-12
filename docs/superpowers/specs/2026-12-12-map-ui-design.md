# Map UI design (Milestone 3)

Date: 2026-12-12 · Issues: #30 to #34, plus #60 (API prerequisite) · Related: [ADR-0007](../../adr/0007-map-ui-design-choices.md), [ADR-0006](../../adr/0006-api-v1-design-choices.md)

## Intent
A would-be franchisee opens one map and sees every outlet of franchise brands in Malaysia, narrows it by brand, category, state and "open to franchisees", and checks what is near them. Mobile first (375 px), first map paint under 2.5 s on 4G.

## Goals
- A deployed, usable map on Vercel reading the Render API.
- One layout for phone and desktop.
- Filters that survive a reload or a shared link.

## Non-goals (M3)
Brand pages and compare table (M5), area pages (M6), street or place geocoding, accounts, logos, dark mode.

## Approaches considered
- **Layout:** sidebar + map (A), full-screen map with floating controls (B), top filter bar + side panel (C). **Chosen: B**, because it is map-first and one design serves phone and desktop.
- **Basemap:** Positron, Liberty, Dark. **Chosen: Positron**; muted grey makes pins readable.
- **Pin colour:** by brand or by category. **Chosen: category**, with the brand name in the popup.
- **Clustering and data:** see ADR-0007 (server-side clusters, extended filters, own-data search, fixture data).

## Design (decided with the owner, from mockups)
- **Layout B.** Full-screen map. A search box and a row of filter chips float on top (brand, category, state, "open to franchisees"). A round 📍 button sits on the map.
- **Phone.** Chips scroll sideways. Tapping a chip or ☰ opens a bottom filters sheet with a "Show N outlets" button and Reset. Tapping an outlet opens a bottom card: brand · outlet name, address, Source link. Attribution stays visible above the card.
- **Desktop.** The same chips open dropdowns. The outlet popup is a card anchored to the pin.
- **Zoom.** Zoomed out: clusters from the cluster endpoint, coloured and sized by count. Zoomed in: individual pins coloured by category, from `/outlets`.
- **Near me.** Asks for permission only when tapped. If refused or unavailable, nothing breaks; show a short message.
- **Style.** OpenFreeMap Positron; style URL in config. Category palette: F&B red, retail blue, services green, education orange, other purple.
- **Brand page button** is hidden until M5.

## My calls (not yet confirmed by the owner)
- Next.js App Router, TypeScript, Tailwind. The map page is a client component; the rest is server-rendered.
- `react-map-gl/maplibre`; cluster and outlet data are GeoJSON sources fetched on `moveend` (debounced, with request cancellation).
- Filter state lives in the URL query string via `useSearchParams` (no extra library): `brand`, `category`, `state`, `open`, plus map `lat`, `lng`, `z`.
- API types come from `web/src/api/schema.d.ts`; base URL from `NEXT_PUBLIC_API_BASE_URL`.
- Search suggests brand names (from `/brands`) and states or cities (from our own list); picking one sets a filter or moves the map.
- UI states: a loading hint on the first request (Render may be cold), an error banner from problem details, a "zoom in to see all outlets" notice when `truncated`, and an empty-result message.
- Footer and map attribution: OpenFreeMap, OpenMapTiles and OpenStreetMap, plus the data credits from `/meta`.
- Tests: lint and build in CI; unit tests for the URL-state and category-colour helpers; a Lighthouse mobile run recorded in `docs/` for W-5. No Playwright in M3.

## Order of work
1. #60 API (cluster endpoint, filters, regenerated types) and #30 W-1 skeleton and Vercel, in parallel.
2. #31 W-2 map with clusters, then #32 W-3 filters and search, #33 W-4 near me and popup.
3. A sample fixture in Neon before W-2; set `CORS_ALLOWED_ORIGINS` on Render when Vercel gives its URL.
4. #34 W-5 mobile and performance pass.

## Left to the builder
Exact cluster cell sizes per zoom, chip and sheet component details, spacing and type scale, accessible labels and focus handling, and the fixture contents.
