---
status: accepted
date: 2026-12-11
issue:
---
# ADR-0001: Stack and architecture

## Context
A learning and portfolio project: a map of every outlet of franchise brands in Malaysia, for would-be franchisees. It has to run on free plans, refresh outlet data weekly, and give real practice in Java and SQL. The full comparison is in [tech-stack-options.md](../tech-stack-options.md).

## Options considered
- **Back end:** no backend (static JSON), Next.js route handlers, FastAPI, Django + GeoDjango, ASP.NET Core, NestJS, Spring Boot.
- **Front end:** Next.js, Astro, React Router, SvelteKit, Angular.
- **Database:** Neon Postgres + PostGIS, Supabase, SQLite/SpatiaLite, Azure SQL.

## Decision
```
Python pipeline (weekly, GitHub Actions)
  → Neon PostgreSQL + PostGIS (schema owned by Flyway)
  → Spring Boot read-only API (Render free plan)
  → Next.js + MapLibre site (Vercel Hobby, rebuilt by deploy hook)
```
Details and reasons for each layer: [tech-stack-options.md §9](../tech-stack-options.md#9-decisions).

## Consequences
- Three languages (Python, Java, TypeScript). Types cross the boundary through OpenAPI → `openapi-typescript`.
- The Render free plan sleeps when idle, so UptimeRobot pings it every 5 minutes and the JVM must fit in 512 MB.
- The repo must stay public to get unlimited free Actions minutes, so secrets live only in GitHub, Render or Vercel settings.
- Vercel Hobby is non-commercial only: no ads or affiliate links unless we move to Pro.
