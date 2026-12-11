---
status: accepted
date: 2026-12-11
issue: "#4"
---
# ADR-0003: API build and test setup

## Context
[ADR-0001](0001-stack-and-architecture.md) chose Spring Boot with Flyway, and left the build tool and Java version open ("Java 21 or 25"). The first API issue had to fix them, plus the schema versioning and the test database.

## Options considered
- **Build tool:** Maven or Gradle.
- **Java:** 21 LTS or 25 LTS. This machine's default `JAVA_HOME` is JDK 21; JDK 27 is also installed.
- **Test database:** H2 in PostGIS mode, or a real PostGIS container with Testcontainers.

## Decision
- **Maven** with the wrapper (`api/mvnw`): the most common choice in Spring projects, and plain XML.
- **Java 25 LTS** on **Spring Boot 4.2**. Builds need JDK 25 or newer; CI uses Temurin 25.
- **Tests run on a real PostGIS container** (`postgis/postgis:17-3.5`, matching Neon's Postgres 17) through Testcontainers. H2 can't run PostGIS functions.
- **Flyway versions:** V1 enables PostGIS, V2 is the schema, V3 loads area data. Next free version is V4. Applied migrations are never edited.
- **Health check** at `/health` (actuator base path `/`), not `/actuator/health`.

## Consequences
- Developers need Docker running and JDK 25 or newer; the README says so. The default JDK 21 here must be overridden with `JAVA_HOME`.
- Tests are slower (a container starts) but exercise real spatial SQL.
- The Render image in #28 must provide Java 25.
