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
