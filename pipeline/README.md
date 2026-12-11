# pipeline

Weekly data pipeline: Python with uv. A typer CLI runs fetch → normalise → load → merge → report. Uses httpx, pydantic v2 and psycopg 3; tests use pytest + respx. Runs on a GitHub Actions cron.

It loads outlets into Neon PostgreSQL + PostGIS. Scraping rules (1 request per second per site, never bypass blocks, no personal data) are in [CLAUDE.md](../CLAUDE.md) and [data-sourcing.md](../docs/data-sourcing.md).

**Status:** empty until [#8 (P-1)](https://github.com/the-KW22/franchise-map-my/issues/8).

Decisions: [tech-stack-options.md §9](../docs/tech-stack-options.md#9-decisions).
