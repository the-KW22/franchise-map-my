# web

The public site: Next.js (App Router) + TypeScript, with MapLibre through react-map-gl and OpenFreeMap tiles. Deployed on Vercel Hobby and rebuilt by a deploy hook after each good pipeline run.

It reads data only from the [`api/`](../api/) service. Types are generated from the API's OpenAPI spec with `openapi-typescript`.

**Status:** map page built (M3, #30 to #34): full-screen MapLibre map with server-side clusters, filters in the URL, search, near me and an outlet card. Brand pages (`/brands/[id]`, built at deploy time, rebuilt daily at most) and the sortable compare table (`/brands`) added in M5 (#39, #40). State pages (`/areas`, `/areas/[state]`, same build and revalidate pattern) added in M6 (#43).

```powershell
cd web
copy .env.example .env.local   # NEXT_PUBLIC_API_BASE_URL
npm install
npm run dev                    # http://localhost:3000
npm test; npm run lint; npm run build
```

- Local API with sample data: run `./mvnw spring-boot:test-run` in `api/`, then load [`scripts/seed_sample_outlets.sql`](../scripts/seed_sample_outlets.sql) into its database.
- `npm run dev` and `build` copy MapLibre's web worker to `public/` first (Turbopack does not bundle it).
- Design: [map UI design](../docs/superpowers/specs/2026-12-12-map-ui-design.md), [ADR-0007](../docs/adr/0007-map-ui-design-choices.md). Lighthouse: [docs/performance](../docs/performance/lighthouse-2026-12.md).

Decisions: [tech-stack-options.md §9](../docs/tech-stack-options.md#9-decisions).
