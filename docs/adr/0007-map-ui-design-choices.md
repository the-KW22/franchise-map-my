---
status: accepted
date: 2026-12-12
issue: "#31"
---
# ADR-0007: Map UI design choices

## Context
Milestone 3 (#30 to #34) builds the map site. [ADR-0006](0006-api-v1-design-choices.md) caps `/outlets` at 2,000 rows, but the requirements expect 5,000 to 15,000 outlets, so a Malaysia-wide view cannot be drawn from one bbox response. The API also lacks the filters W-3 needs (`state`, "accepting franchisees", several brands), and has no geocoder. The Neon database is still empty.

## Options considered
- **Clustering:** server-side grid clusters; load every outlet once and cluster in the browser; no clusters below a minimum zoom.
- **Filters:** extend the API; or work around the gaps in the web app.
- **Place search:** own data only; Nominatim; Photon or MapTiler.
- **First data:** run the pipeline from the owner's PC; or seed a small fixture.

## Decision
- **Server-side clusters.** A new endpoint aggregates open outlets into grid cells (`ST_SnapToGrid`, cell size from the zoom) for the bbox, returning cell centre and count. The site calls it at low zoom and `/outlets` at higher zoom, where results fit under the cap.
- **Extend the API** before the web work: `/outlets` and the cluster endpoint accept `state`, `accepting_franchisees` and comma-separated `brand` ids.
- **Search uses our own data only:** brand names plus the state and city list. No third-party geocoder; revisit with the area pages (M6).
- **Seed a small fixture** into Neon for UI work. Real data arrives with the weekly run (M4).

## Consequences
- A follow-up API issue (cluster endpoint and filters, with tests and an `EXPLAIN ANALYZE` note) must land before W-2 and W-3. Regenerate `web/src/api/schema.d.ts` afterwards.
- The site must still handle `truncated: true` at high zoom.
- The fixture must be marked as sample data and replaced by a real pipeline run before any public demo.
- Searching for an arbitrary street or place is not supported in M3.
