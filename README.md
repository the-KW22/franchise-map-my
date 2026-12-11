# Franchise Map Malaysia

A map of every outlet of franchise brands in Malaysia, built for people thinking of buying a franchise. It shows where each brand already operates, how crowded an area is, and what each brand costs to join, where that is public.

Side project for learning, and a portfolio piece. Not affiliated with any brand, and not financial advice.

## Status
Planning is done; building hasn't started. The project wiki starts at [docs/Home.md](docs/Home.md) (also an Obsidian vault). Key notes:
- [MVP requirements](docs/mvp-requirements.md)
- [Data sourcing, franchise terms and risks](docs/data-sourcing.md)
- [Tech stack decisions](docs/tech-stack-options.md) (§9)
- [Brand candidates](docs/brand-candidates.md) and [batch 1 verification](docs/brand-verification.md)
- [Backlog](docs/backlog.md)

## Stack
Python pipeline → Neon PostgreSQL + PostGIS (Flyway) → Spring Boot API (Render) → Next.js + MapLibre site (Vercel). The pipeline runs weekly on GitHub Actions.
