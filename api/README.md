# api

Read-only REST API: Spring Boot 4 on Java 25 (Maven). Flyway owns the database schema. JPA + Hibernate Spatial for entities, JdbcClient for PostGIS queries. Tests run against PostGIS with Testcontainers. Deployed on Render free.

It serves brands, outlets (bounding box and near-me), areas and metadata to [`web/`](../web/). The data is written by [`pipeline/`](../pipeline/), never by the API.

## Run and test
Needs a JDK that can target Java 25 (JDK 25 or newer) and Docker running (tests start a PostGIS container).

```powershell
cd api
./mvnw test                  # Testcontainers starts postgis/postgis:17-3.5
./mvnw spring-boot:test-run  # app on :8080 with a throwaway PostGIS container
```

`GET /health` returns 200. Database settings come from `DATABASE_URL`, `DATABASE_USER` and `DATABASE_PASSWORD` (never committed).

Migrations live in `src/main/resources/db/migration` and run at start-up.

Decisions: [tech-stack-options.md §9](../docs/tech-stack-options.md#9-decisions).

## Endpoints
All read-only, JSON, open outlets only. Errors are RFC 9457 problem details. OpenAPI spec at `/v3/api-docs`.

| Endpoint | Notes |
|---|---|
| `GET /brands` | Filters `category`, `accepting_franchisees` (yes/no/unknown); outlet counts |
| `GET /brands/{id}` | Adds per-state outlet counts |
| `GET /outlets?bbox=minLng,minLat,maxLng,maxLat` | GeoJSON; optional `brand` (comma-separated, max 20), `category`, `state` (slug), `accepting_franchisees`, `limit` (max 2000, `truncated` flags a cut) |
| `GET /outlets/near?lat&lng&radius_km` | Radius at most 20 km, sorted by distance, same filters |
| `GET /outlets/clusters?bbox=…&zoom=0..22` | Open outlets grouped into grid cells (`count` per point, max 2000 cells), same filters |
| `GET /areas`, `/areas/{state}`, `/areas/{state}/{district}` | State (or `?level=district[&state=]`) statistics: outlets, per 100k residents, brands present and missing |
| `GET /meta` | Latest successful run, per-brand results, source credits |
| `GET /health` | Liveness |

`GET` responses carry `Cache-Control` (brands and areas 5 min, outlets and meta 1 min). CORS allows the origins in `CORS_ALLOWED_ORIGINS` (comma-separated, default `http://localhost:3000`).

## TypeScript types for the site
With the API running on :8080: `cd web && npm run gen:api` writes `web/src/api/schema.d.ts`. Commit the result when endpoints change.

## Docker
```powershell
docker build -t franchise-api api
```
The image runs with `-Xmx256m -XX:+UseSerialGC` (about 200 MB resident). Set `DATABASE_URL` (`jdbc:postgresql://...`), `DATABASE_USER`, `DATABASE_PASSWORD` and `CORS_ALLOWED_ORIGINS` as secrets on Render; Render supplies `PORT`.

## Local JDK
`JAVA_HOME` must point at JDK 25 or newer; a JDK 21 fails with "release version 25 not supported".
