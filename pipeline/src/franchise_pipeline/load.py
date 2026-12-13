"""Step 3: put the brands and one run's normalised outlets into the database."""

from __future__ import annotations

import json

import psycopg

from .brands import BrandConfig
from .models import CleanOutlet

# Lower wins when the same outlet is reported by more than one source.
SOURCE_PRIORITY = {"locator": 10, "alltheplaces": 20, "manual": 30, "osm": 40}

BRAND_COLUMNS = [
    "name", "category", "description", "origin", "franchise_model", "accepting_franchisees", "franchisor_company",
    "website", "franchise_url", "franchise_fee_min", "franchise_fee_max", "initial_capital_min",
    "initial_capital_max", "royalty_pct", "cost_source_url", "cost_as_of",
    "cost_source_type", "cost_quoted_text", "wikidata_id",
]  # fmt: skip


def sync_brands(conn: psycopg.Connection, brands: list[BrandConfig]) -> None:
    """Upsert brands.yaml into `brands` (the YAML is the source of truth for these columns)."""
    cols = ["id", *BRAND_COLUMNS, "outlet_source"]
    sets = ", ".join(f"{c} = EXCLUDED.{c}" for c in cols[1:])
    sql = (
        f"INSERT INTO brands ({', '.join(cols)}) VALUES ({', '.join(['%s'] * len(cols))}) "
        f"ON CONFLICT (id) DO UPDATE SET {sets}"
    )
    with conn.cursor() as cur:
        for b in brands:
            values = [getattr(b, c) for c in cols[:-1]] + [b.db_source]
            cur.execute(sql, values)
    conn.commit()


def start_run(conn: psycopg.Connection, trigger: str = "manual") -> int:
    run_id = conn.execute(
        "INSERT INTO pipeline_runs (trigger) VALUES (%s) RETURNING id", (trigger,)
    ).fetchone()[0]
    conn.commit()
    return run_id


def load_staging(conn: psycopg.Connection, run_id: int, rows: list[CleanOutlet]) -> int:
    sql = """INSERT INTO staging_outlets
        (run_id, brand_id, outlet_id, name, address, postcode, city, geom, source, source_ref,
         source_url, source_priority, location_approximate)
        VALUES (%s, %s, %s, %s, %s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326), %s, %s, %s, %s, %s)
        ON CONFLICT (run_id, outlet_id) DO NOTHING"""
    params = [
        (run_id, r.brand_id, r.outlet_id, r.name, r.address, r.postcode, r.city, r.lng, r.lat,
         r.source, r.source_ref, r.source_url, SOURCE_PRIORITY.get(r.source, r.source_priority),
         r.approximate)
        for r in rows
    ]  # fmt: skip
    with conn.cursor() as cur:
        cur.executemany(sql, params)
    conn.commit()
    return len(rows)


def finish_run(conn: psycopg.Connection, run_id: int, status: str, brand_results: dict) -> None:
    conn.execute(
        "UPDATE pipeline_runs SET finished_at = now(), status = %s, brand_results = %s WHERE id = %s",
        (status, json.dumps(brand_results), run_id),
    )
    conn.commit()
