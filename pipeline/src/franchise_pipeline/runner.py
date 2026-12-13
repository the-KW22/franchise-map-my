"""Orchestration: fetch -> normalise -> load -> merge -> report, one brand at a time so a failing
brand never stops the others."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import psycopg

from . import load, merge, report
from .brands import BrandConfig
from .config import Settings
from .db import connect
from .fetchers import FetchContext, get_fetcher
from .geocode import DbCache, Geocoder, MemoryCache
from .http import PoliteClient
from .models import CleanOutlet, RawOutlet
from .normalise import NormaliseResult, normalise


def new_run_label() -> str:
    return datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")


# --- stage helpers (each also usable on its own through the CLI) ---------------------------


def fetch_brand(
    brand: BrandConfig, client: PoliteClient, ctx: FetchContext, run_dir: Path
) -> list[RawOutlet]:
    client.begin_brand(brand.id)
    try:
        return get_fetcher(brand)(brand, ctx)
    finally:
        client.save_raw()  # keep what we got even when the fetch fails: it is the debugging evidence


def save_models(path: Path, rows: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps([r.model_dump() for r in rows], ensure_ascii=False), encoding="utf-8"
    )


def read_models(path: Path, model) -> list:
    return [model.model_validate(d) for d in json.loads(path.read_text(encoding="utf-8"))]


def normalise_brand(
    brand: BrandConfig, raws: list[RawOutlet], geocoder: Geocoder | None
) -> NormaliseResult:
    return normalise(raws, geocoder, load.SOURCE_PRIORITY.get(brand.db_source, 100))


def brand_entry(raw_count: int, norm: NormaliseResult) -> dict:
    return {
        "fetched": raw_count,
        "kept": len(norm.rows),
        "geocoded": norm.geocoded,
        "approximate": norm.approximate,
        "rejected": norm.rejected,
        "outside_malaysia": norm.outside_malaysia,
        "geocode_failed": norm.geocode_failed,
    }


# --- the whole run -------------------------------------------------------------------------


def run_pipeline(
    settings: Settings,
    brands: list[BrandConfig],
    trigger: str = "manual",
    conn: psycopg.Connection | None = None,
    client: PoliteClient | None = None,
    echo=print,
) -> tuple[int, dict[str, dict], str]:
    """Returns (db run id, per-brand results, rendered report)."""
    own_conn = conn is None
    conn = conn or connect(settings)
    load.sync_brands(conn, brands)
    run_id = load.start_run(conn, trigger)
    started = datetime.now(UTC)
    own_client = client is None
    client = client or PoliteClient(run_id, settings.raw_dir)
    ctx = FetchContext(client=client, manual_dir=settings.manual_dir)
    geocoder = Geocoder(DbCache(conn))
    run_dir = settings.raw_dir / str(run_id)
    results: dict[str, dict] = {}
    try:
        for brand in brands:
            echo(f"[{brand.id}] fetching ...")
            try:
                raws = fetch_brand(brand, client, ctx, run_dir)
                save_models(run_dir / f"{brand.id}.outlets.json", raws)
                norm = normalise_brand(brand, raws, geocoder)
                entry = brand_entry(len(raws), norm)
                load.load_staging(conn, run_id, norm.rows)
                results[brand.id] = {"status": "ok", "error": None, **entry}
            except Exception as e:  # noqa: BLE001 - one brand's failure must not stop the others
                conn.rollback()
                results[brand.id] = {"status": "failed", "error": f"{type(e).__name__}: {e}"[:500],
                                     "fetched": 0, "kept": 0, "geocoded": 0, "rejected": 0}  # fmt: skip
                echo(f"[{brand.id}] FAILED: {results[brand.id]['error']}")
                continue
            echo(f"[{brand.id}] fetched {entry['fetched']}, kept {entry['kept']}")
        for brand in brands:
            if results[brand.id]["status"] != "ok":
                continue
            m = merge.merge_brand(conn, run_id, brand.id)
            results[brand.id].update({k: v for k, v in m.as_dict().items() if k != "status"})
            if m.status != "ok":
                results[brand.id]["status"] = m.status
        merge.refresh_area_stats(conn)
    finally:
        if own_client:
            client.close()
    status = report.overall_status(results)
    load.finish_run(conn, run_id, status, results)
    finished = datetime.now(UTC)
    text = report.render(run_id, status, results, started, finished)
    if own_conn:
        conn.close()
    return run_id, results, text


__all__ = ["run_pipeline", "MemoryCache", "CleanOutlet"]
