---
type: raw-session
date: 2026-12-12
issues: [22, 23, 24, 25, 26, 27, 28, 29]
pr: "#59"
ingested: true
---
# Raw session: Milestone 2, API v1 (2026-12-12)

A raw record of one working session: what was asked, what was observed, what broke. It is not edited afterwards. The cleaned-up facts are copied into the wiki notes listed under "Ingested into".

## Request
Look into Milestone 2, then build it to the end (issues #22 to #29), merge it, and help deploy the API to Render with UptimeRobot keeping it awake.

## Observations
- **Starting point:** `api/` held only the Spring Boot skeleton: `ApiApplication`, three Flyway migrations (PostGIS, schema, 16 states and 160 districts) and the `/health` actuator. No controllers.
- **Build tooling:** `JAVA_HOME` pointed at JDK 21, so `./mvnw` failed with `release version 25 not supported`. JDK 27 is also installed and worked when `JAVA_HOME` was pointed at it. Docker 29 was available for Testcontainers.
- **springdoc:** `springdoc-openapi-starter-webmvc-api` 3.2.1 works with Spring Boot 4.2. The API-only starter (no Swagger UI) is enough and keeps the jar small.
- **Jackson:** Spring Boot 4 uses Jackson 3 (`tools.jackson.*`), but the annotations (`@JsonInclude`) stay in `com.fasterxml.jackson.annotation`.
- **Spring Boot 4 test packages:** `AutoConfigureMockMvc` is in `org.springframework.boot.webmvc.test.autoconfigure`.
- **`DataClassRowMapper`:** maps snake_case columns to record components, so `JdbcClient.query(Brand.class)` needs no manual mapping. A `NULL AS state_counts` column fills the nullable list field.
- **GiST check:** with 20,000 generated outlets the bbox query (`geom && ST_MakeEnvelope(...)`) used a bitmap scan on `outlets_geom_gist`, 0.076 ms. With only a few rows Postgres would choose a sequential scan, so the test seeds enough rows.
- **Local run:** `./mvnw spring-boot:test-run` starts the app on :8080 with a throwaway PostGIS container; `openapi-typescript` 7.13 generated `web/src/api/schema.d.ts` (296 lines) from `/v3/api-docs`.
- **Docker image:** multi-stage build on `eclipse-temurin:25-jdk` and `25-jre`. In a 512 MB container against a fresh PostGIS database it started and `/health` was UP, using about 196 MB with `-Xmx256m -XX:+UseSerialGC`.
- **CI:** the first PR run failed on the `web` job. `detect` treated any `web/package.json` as a web app and ran `npm run lint` and `npm run build`, which the type-generator-only `package.json` does not have. After the detect step was changed to look for `web/next.config.*`, api and pipeline passed and web was skipped.
- **Render:** the Franchise-Map workspace had no services before this session (good for the 750 free hours). Request logs were not available through the Render connector, so UptimeRobot pings could not be seen there.

## What was built
Everything in PR #59 (squash commit `a59cc94`): `Brand`, `BrandController`, `OutletController`, `MetaController`, `WebConfig` (CORS and `Cache-Control`), springdoc, `web/package.json` with `gen:api`, `api/Dockerfile`, 25 tests (14 new endpoint tests, plus an OpenAPI and index-plan test), README section, dev log.

## Mistakes and fixes during the session
- Wrote the near-me query first by string-replacing the bbox query's SQL; it was fragile. Rewrote it as one explicit query.
- First Python edit of `OutletController` failed because its search string did not match; found by the traceback, redone.
- Tried to stop the local API with `taskkill /IM java.exe`, which would have killed every Java process. It was blocked. Stopped only the process id that was listening on :8080 instead.
- Outlet responses were first untyped maps, which would give loose TypeScript types. Replaced with records (`OutletCollection`, `Feature`, `Point`, `Props`) before generating the types.
- The Dockerfile passed `--server.port=${PORT:-8080}` in the exec-form `ENTRYPOINT`, which does not expand variables. Moved it to `server.port=${PORT:8080}` in `application.properties`.
- The CI `web` failure above.

## Render deploy: failures in order
All four were configuration, not code. Each showed up in the Render app logs.
1. `DATABASE_URL` was Neon's `postgresql://...` string: `'url' must start with "jdbc"`.
2. The JDBC URL had no database name: `Driver org.postgresql.Driver claims to not accept jdbcUrl`.
3. After the URL was fixed, the database was reached but `password authentication failed`: wrong `DATABASE_PASSWORD`.
4. Password corrected: deploy `live`, `/health` returned 200 in 0.09 s, `/brands` returned `[]`.

The first URL also used Neon's pooled host (`-pooler`). It was replaced with the direct host, because Flyway migrates at start-up.

## Open at the end
- Neon has no brand or outlet rows yet: the pipeline has not been run against it, so `/brands` is empty.
- UptimeRobot pings are not visible in Render's logs; the 20-minute sleep test and the 750-hour check were reported as done by the owner and not verified from here.

## Decisions taken
See [ADR-0006](../adr/0006-api-v1-design-choices.md).

## Ingested into
- [adr/0006-api-v1-design-choices.md](../adr/0006-api-v1-design-choices.md): the decisions above.
- [data-model.md](../data-model.md#how-the-api-reads-these-tables): which tables each endpoint reads, and the indexes it relies on.
- [Home.md](../Home.md): index entries for the raw session, the ADR and the dev log.
- [log/2026-12-12.md](../log/2026-12-12.md): the day's note, brought up to date.
