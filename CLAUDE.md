# CLAUDE.md

Guide for AI coding sessions working in this repo. Humans: start at [docs/Home.md](docs/Home.md).

## What this is
Franchise Map Malaysia: a map of every outlet of franchise brands in Malaysia, for would-be franchisees. It's a learning and portfolio side project, not a business. The repo is **public**.

## Read before working
1. [docs/Home.md](docs/Home.md), the wiki index.
2. The GitHub issue you're working on (`gh issue view <n>`): its acceptance criteria are the definition of the task.
3. The design notes the issue links to. Decisions are in [docs/tech-stack-options.md §9](docs/tech-stack-options.md#9-decisions) and [docs/adr/](docs/adr/); don't reopen them without asking.

## Stack
- `pipeline/`: Python with uv, a typer CLI (fetch → normalise → load → merge → report), httpx, pydantic v2, psycopg 3, pytest + respx.
- `api/`: Spring Boot on Java 21/25. Flyway owns the schema; JPA + Hibernate Spatial, JdbcClient for PostGIS queries; tests with Testcontainers (PostGIS).
- `web/`: Next.js (App Router) + TypeScript, MapLibre via react-map-gl, OpenFreeMap tiles.
- **Database:** Neon PostgreSQL + PostGIS in Singapore.
- **Hosting:** API on Render free, site on Vercel Hobby. A weekly GitHub Actions cron runs the pipeline.

## Workflow
- **One issue, one branch:** `<issue#>-short-name`.
- **Pull requests:** to `main`, with `Closes #<n>` in the body. Squash merge.
- **Board:** move the card on https://github.com/users/the-KW22/projects/1 (Ready → In progress → In review).
- **Commits:** conventional (`feat:`, `fix:`, `chore:`, `docs:`, `test:`).
- **Ask first:** commit, push, open a PR or merge only when the user asks.
- **Docs:**
  - A decision made or changed → add an ADR from `docs/templates/ADR.md`.
  - A `type:spike` issue → write up the answer from `docs/templates/Spike.md`.
  - At the end of a working session → add or extend today's note in `docs/log/`.
- **Links in docs:** normal relative Markdown links, not `[[wikilinks]]`, so GitHub renders them.

## Hard rules
- **Secrets:** never commit them (Neon URL, deploy hook, keys). Use a git-ignored `.env` locally, and GitHub, Render or Vercel secrets in the cloud.
- **Scraping:**
  - At most 1 request per second per site.
  - Never bypass logins, CAPTCHAs or bot protection. If a site blocks us, use ATP, OSM or a manual CSV instead.
- **Personal data (PDPA):** no phone numbers or personal names stored. No logos in the MVP.
- **Costs:** publish only what franchisors make public. Never publish disclosure-document contents. No lead generation.
- **OpenStreetMap data** is ODbL: show attribution.
- **Pipeline safety:**
  - Skip a brand whose fetch returns 0 rows or less than 70% of the last run's count.
  - Mark an outlet closed only after it's missing from 2 successful runs in a row.

## Environment
Windows 11. PowerShell is the default shell, and Git Bash is available.
