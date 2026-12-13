"""Merge, load, geocode cache and the whole run, against a throwaway PostGIS (needs Docker)."""

import json
from datetime import date
from pathlib import Path

import psycopg
import pytest
from conftest import make_brand
from testcontainers.community.postgres import PostgresContainer

from franchise_pipeline import load, merge, report, runner
from franchise_pipeline.config import Settings
from franchise_pipeline.geocode import DbCache, Geocoder, Located
from franchise_pipeline.http import PoliteClient
from franchise_pipeline.models import CleanOutlet

pytestmark = pytest.mark.db

MIGRATIONS = Path(__file__).resolve().parents[2] / "api/src/main/resources/db/migration"
KL = (3.139, 101.687)  # Kuala Lumpur
KUCHING = (1.5535, 110.3593)
JB = (1.4927, 103.7414)
SEA = (4.0, 105.0)  # South China Sea: inside the country bounding box, in no district


@pytest.fixture(scope="session")
def pg():
    with PostgresContainer("postgis/postgis:17-3.5", driver=None) as container:
        url = container.get_connection_url()
        with psycopg.connect(url, autocommit=True) as conn:
            for f in sorted(MIGRATIONS.glob("V*.sql")):
                conn.execute(f.read_text(encoding="utf-8"))
        yield url


@pytest.fixture
def conn(pg):
    with psycopg.connect(pg) as c:
        c.execute("TRUNCATE brands, pipeline_runs, outlets, staging_outlets, geocode_cache CASCADE")
        c.commit()
        yield c


def add_brands(conn, *ids):
    brands = [make_brand(i) for i in ids]
    load.sync_brands(conn, brands)
    return brands


def row(brand, ref, point, source="locator"):
    return CleanOutlet(brand_id=brand, source=source, source_ref=ref, name=f"{brand} {ref}",
                       address="1 Jalan Satu", lat=point[0], lng=point[1])  # fmt: skip


def stage(conn, brand, rows, trigger="manual"):
    run = load.start_run(conn, trigger)
    load.load_staging(conn, run, rows)
    return run


def finish(conn, run, merged: dict[str, merge.BrandMerge]):
    load.finish_run(conn, run, "success", {b: m.as_dict() for b, m in merged.items()})


def merge_one(conn, brand, rows, day=date(2026, 12, 11)):
    run = stage(conn, brand, rows)
    m = merge.merge_brand(conn, run, brand, day)
    finish(conn, run, {brand: m})
    return m


def outlet(conn, oid):
    return conn.execute(
        "SELECT status, missed_runs, first_seen, last_seen, state_id, district_id FROM outlets WHERE id = %s",
        (oid,)).fetchone()  # fmt: skip


def test_assigns_state_and_district_and_flags_offshore(conn):
    add_brands(conn, "b")
    m = merge_one(
        conn, "b", [row("b", "kl", KL), row("b", "kuching", KUCHING), row("b", "sea", SEA)]
    )
    assert (m.status, m.merged, m.new, m.no_area) == ("ok", 3, 3, 1)
    names = dict(conn.execute(
        "SELECT o.source_ref, s.name FROM outlets o LEFT JOIN states s ON s.id = o.state_id").fetchall())  # fmt: skip
    assert names["kl"] == "Kuala Lumpur" and names["kuching"] == "Sarawak" and names["sea"] is None


def area_rows(conn):
    return conn.execute(
        "SELECT slug, outlets, brands_present, outlets_per_100k FROM area_stats "
        "WHERE level = 'state' AND outlets > 0 ORDER BY slug").fetchall()  # fmt: skip


def test_area_stats_only_change_on_refresh_and_count_open_outlets(conn):
    add_brands(conn, "b")
    kl = [row("b", "kl", KL), row("b", "kl2", (3.15, 101.70)), row("b", "kl3", (3.16, 101.71))]
    merge_one(conn, "b", kl + [row("b", "k", KUCHING)])
    assert area_rows(conn) == []  # nothing counted until the run's refresh
    merge.refresh_area_stats(conn)
    rows = area_rows(conn)
    assert [(r[0], r[1], r[2]) for r in rows] == [("kuala-lumpur", 3, 1), ("sarawak", 1, 1)]
    assert rows[0][3] > 0  # per 100k residents filled from the state's population
    # a closed outlet (missed twice) drops out of the counts at the next refresh
    merge_one(conn, "b", kl)
    merge_one(conn, "b", kl)
    merge.refresh_area_stats(conn)
    assert [(r[0], r[1]) for r in area_rows(conn)] == [("kuala-lumpur", 3)]


def test_dedupes_same_brand_within_30_metres(conn):
    add_brands(conn, "b", "c")
    near = (KL[0] + 0.0002, KL[1])  # about 22 m
    far = (KL[0] + 0.001, KL[1])  # about 110 m
    m = merge_one(conn, "b", [row("b", "1", KL), row("b", "2", near), row("b", "3", far)])
    assert (m.staged, m.merged) == (3, 2)
    refs = {r[0] for r in conn.execute("SELECT source_ref FROM outlets WHERE brand_id = 'b'")}
    assert refs == {"1", "3"}  # the lower id wins a tie
    # a different brand at the same spot is a different outlet
    run = stage(conn, "c", [row("c", "1", KL)])
    assert merge.merge_brand(conn, run, "c").merged == 1


def test_dedupe_prefers_the_better_source(conn):
    add_brands(conn, "b")
    rows = [row("b", "osm1", KL, "osm"), row("b", "loc1", (KL[0] + 0.0001, KL[1]), "locator")]
    for r in rows:
        r.source_priority = load.SOURCE_PRIORITY[r.source]
    m = merge_one(conn, "b", rows)
    assert m.merged == 1
    assert conn.execute("SELECT source_ref FROM outlets").fetchone()[0] == "loc1"


def test_upsert_keeps_first_seen_and_moves_last_seen(conn):
    add_brands(conn, "b")
    merge_one(conn, "b", [row("b", "1", KL)], date(2026, 12, 1))
    m = merge_one(conn, "b", [row("b", "1", KL), row("b", "2", JB)], date(2026, 12, 8))
    assert (m.new, m.updated) == (1, 1)
    assert outlet(conn, "b:1")[2:4] == (date(2026, 12, 1), date(2026, 12, 8))
    assert outlet(conn, "b:2")[2] == date(2026, 12, 8)


def test_closed_only_after_missing_from_two_successful_runs(conn):
    add_brands(conn, "b")
    a, b = row("b", "a", KL), row("b", "b", JB)
    merge_one(conn, "b", [a, b])
    merge_one(conn, "b", [a, row("b", "c", KUCHING)])  # b missed once
    assert outlet(conn, "b:b")[:2] == ("open", 1)
    m = merge_one(conn, "b", [a, row("b", "c", KUCHING)])  # b missed twice
    assert outlet(conn, "b:b")[:2] == ("closed", 2) and m.closed == 1
    merge_one(conn, "b", [a, b, row("b", "c", KUCHING)])  # b comes back
    assert outlet(conn, "b:b")[:2] == ("open", 0)


def test_a_miss_resets_when_the_outlet_reappears(conn):
    add_brands(conn, "b")
    keep = [row("b", f"k{i}", (1.5 + i * 0.01, 103.7)) for i in range(5)]  # keep counts above 70 %
    b = row("b", "b", JB)
    merge_one(conn, "b", [*keep, b])
    merge_one(conn, "b", keep)
    merge_one(conn, "b", [*keep, b])
    merge_one(conn, "b", keep)  # missed once again, not twice in a row
    assert outlet(conn, "b:b")[:2] == ("open", 1)


def test_empty_fetch_is_skipped_and_closes_nothing(conn):
    add_brands(conn, "b")
    merge_one(conn, "b", [row("b", "a", KL), row("b", "b", JB)])
    m = merge_one(conn, "b", [])
    assert (m.status, m.reason) == ("skipped", "fetched 0 rows")
    assert all(
        r[0] == "open" and r[1] == 0
        for r in conn.execute("SELECT status, missed_runs FROM outlets")
    )


def test_under_70_percent_of_last_run_is_skipped(conn):
    add_brands(conn, "b")
    pts = [(1.5 + i * 0.01, 103.7) for i in range(10)]
    merge_one(conn, "b", [row("b", str(i), p) for i, p in enumerate(pts)])
    low = merge_one(conn, "b", [row("b", str(i), p) for i, p in enumerate(pts[:6])])  # 60 %
    assert low.status == "skipped" and low.previous == 10 and "70%" in low.reason
    assert (
        conn.execute(
            "SELECT count(*) FROM outlets WHERE status = 'open' AND missed_runs = 0"
        ).fetchone()[0]
        == 10
    )
    ok = merge_one(conn, "b", [row("b", str(i), p) for i, p in enumerate(pts[:7])])  # 70 % is fine
    assert ok.status == "ok"


def test_skipped_run_does_not_become_the_new_baseline(conn):
    add_brands(conn, "b")
    pts = [(1.5 + i * 0.01, 103.7) for i in range(10)]
    merge_one(conn, "b", [row("b", str(i), p) for i, p in enumerate(pts)])
    merge_one(conn, "b", [])
    assert merge.previous_merged(conn, 10**9, "b") == 10


def test_first_run_of_a_brand_has_no_baseline(conn):
    add_brands(conn, "b")
    assert merge_one(conn, "b", [row("b", "a", KL)]).status == "ok"


def test_geocode_cache_looks_each_address_up_once(conn):
    calls = []

    def provider(q):
        calls.append(q)
        return (3.1, 101.6) if "Found" in q else None

    g = Geocoder(DbCache(conn), provider=provider, min_interval=0, sleep=lambda s: None)
    assert g.geocode("1 Jalan Found, KL") == Located(3.1, 101.6, False)
    assert g.geocode("1  jalan FOUND  KL") == Located(3.1, 101.6, False)  # same normalised key
    assert g.geocode("2 Jalan Nowhere") is None and g.geocode("2 Jalan Nowhere") is None
    assert calls[0].endswith("Malaysia") and calls.count("2 Jalan Nowhere, Malaysia") == 1
    assert conn.execute(
        "SELECT count(*) FILTER (WHERE found), count(*) FROM geocode_cache"
    ).fetchone() == (1, 2)


def test_geocode_cache_keeps_precision_and_retries_misses_from_older_rules(conn):
    cache = DbCache(conn)
    cache.put("a", Located(3.1, 101.6, True))
    assert cache.get("a") == (True, Located(3.1, 101.6, True))
    cache.put("b", None)
    assert cache.get("b") == (False, None)
    conn.execute("UPDATE geocode_cache SET provider = 'nominatim' WHERE address_key = 'b'")
    assert cache.get("b") is None  # a miss from an older rules version is looked up again


def test_postcode_level_pins_are_not_merged_into_one_outlet(conn):
    add_brands(conn, "b")
    rows = [row("b", r, KL).model_copy(update={"approximate": True}) for r in ("a", "b", "c")]
    rows.append(row("b", "d", KL))  # a street-level pin on the same spot
    rows.append(row("b", "e", KL))  # and one right next to it: these two are one outlet
    m = merge_one(conn, "b", rows)
    assert m.merged == 4
    assert conn.execute(
        "SELECT count(*) FILTER (WHERE location_approximate), count(*) FROM outlets WHERE brand_id = 'b'"
    ).fetchone() == (3, 4)


def test_full_run_report_and_exit_code(conn, pg, tmp_path, monkeypatch):
    brands = [make_brand("good"), make_brand("bad"), make_brand("thin")]

    def fake_fetcher(brand):
        def f(b, ctx):
            if b.id == "bad":
                raise RuntimeError("site changed")
            return [] if b.id == "thin" else [row(b.id, "1", KL)]

        return f

    monkeypatch.setattr(runner, "get_fetcher", fake_fetcher)
    settings = Settings(pg, None, None, tmp_path / "b.yaml", tmp_path / "manual", tmp_path / "raw")
    client = PoliteClient("t", settings.raw_dir, min_interval=0, sleep=lambda s: None)
    run_id, results, text = runner.run_pipeline(
        settings, brands, conn=conn, client=client, echo=lambda *_: None
    )
    assert (results["good"]["status"], results["good"]["merged"]) == ("ok", 1)
    assert results["bad"]["status"] == "failed" and "site changed" in results["bad"]["error"]
    assert results["thin"]["status"] == "skipped"
    assert report.exit_code(results) == 1
    assert "Needs attention" in text and "site changed" in text
    saved = conn.execute(
        "SELECT status, brand_results FROM pipeline_runs WHERE id = %s", (run_id,)
    ).fetchone()
    assert saved[0] == "partial" and saved[1]["good"]["new"] == 1
    assert (settings.raw_dir / str(run_id) / "good.outlets.json").exists()
    assert [(r[0], r[1]) for r in area_rows(conn)] == [("kuala-lumpur", 1)]  # refreshed by the run
    assert json.loads((settings.raw_dir / "t" / "bad.json").read_text()) == []
    # the second run shows the change against the first
    _, results2, text2 = runner.run_pipeline(
        settings, [brands[0]], conn=conn, client=client, echo=lambda *_: None
    )
    assert results2["good"]["previous"] == 1 and report.exit_code(results2) == 0
