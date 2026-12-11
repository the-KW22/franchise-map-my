"""Database access. Flyway (in api/) owns the schema; this module only reads and writes rows."""

from __future__ import annotations

import psycopg

from .config import Settings


def connect(settings: Settings) -> psycopg.Connection:
    if not settings.database_url:
        raise RuntimeError("Set PIPELINE_DATABASE_URL (or DATABASE_URL) to reach the database.")
    return psycopg.connect(settings.database_url, **settings.connect_kwargs())
