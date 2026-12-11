# api

Read-only REST API: Spring Boot on Java 21/25. Flyway owns the database schema. JPA + Hibernate Spatial for entities, JdbcClient for PostGIS queries. Tests run against PostGIS with Testcontainers. Deployed on Render free.

It serves brands, outlets (bounding box and near-me), areas and metadata to [`web/`](../web/). The data is written by [`pipeline/`](../pipeline/), never by the API.

**Status:** empty until [#4 (F-4)](https://github.com/the-KW22/franchise-map-my/issues/4).

Decisions: [tech-stack-options.md §9](../docs/tech-stack-options.md#9-decisions).
