"""Step 4: merge one run's staging rows into `outlets`, in PostGIS SQL.

Per brand, in order: safety check, state/district by point-in-polygon, dedupe within 30 m,
upsert, then closures. A brand that fails the safety check is left completely untouched
(no upsert, no closure counting) so a broken fetcher can never close real outlets."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date

import psycopg

MIN_SHARE_OF_LAST_RUN = 0.7  # fewer rows than this share of the last good run = suspect fetcher
DEDUPE_METRES = 30
CLOSE_AFTER_MISSED_RUNS = 2


@dataclass
class BrandMerge:
    status: str  # "ok" | "skipped"
    reason: str | None = None
    staged: int = 0  # rows in staging before dedupe
    merged: int = 0  # rows after dedupe (what the outlets table now reflects as seen)
    previous: int | None = None  # merged count of the last good run
    new: int = 0
    updated: int = 0
    closed: int = 0
    missing: int = 0  # open outlets not seen this run (closed once missed twice)
    no_area: int = 0  # points that fall in no district (offshore or on a gap)

    def as_dict(self) -> dict:
        return asdict(self)


def previous_merged(conn: psycopg.Connection, run_id: int, brand_id: str) -> int | None:
    """The merged count from the most recent earlier run in which this brand merged OK."""
    row = conn.execute(
        """SELECT (brand_results -> %s ->> 'merged')::int FROM pipeline_runs
           WHERE id < %s AND brand_results -> %s ->> 'status' = 'ok'
           ORDER BY id DESC LIMIT 1""",
        (brand_id, run_id, brand_id),
    ).fetchone()
    return row[0] if row else None


def check_safety(staged: int, previous: int | None) -> str | None:
    """Return the reason to skip a brand, or None when it is safe to merge."""
    if staged == 0:
        return "fetched 0 rows"
    if previous and staged < previous * MIN_SHARE_OF_LAST_RUN:
        return f"{staged} rows is under {int(MIN_SHARE_OF_LAST_RUN * 100)}% of the last run's {previous}"
    return None


ASSIGN_AREAS = """
UPDATE staging_outlets s SET district_id = d.id, state_id = d.state_id
FROM districts d
WHERE s.run_id = %(run)s AND s.brand_id = %(brand)s AND ST_Contains(d.geom, s.geom)
"""

# Same brand within 30 m is one outlet: cluster (single linkage, metres via EPSG:3857), keep the
# row with the best source priority, then the smallest id. Postcode-level pins are left out: every
# outlet of a brand in one postcode shares the same pin, and they are different outlets.
DEDUPE = """
WITH clustered AS (
    SELECT id, ROW_NUMBER() OVER (
               PARTITION BY cid ORDER BY source_priority, outlet_id) AS rn
    FROM (
        SELECT id, source_priority, outlet_id,
               ST_ClusterDBSCAN(ST_Transform(geom, 3857), eps := %(metres)s, minpoints := 1) OVER () AS cid
        FROM staging_outlets
        WHERE run_id = %(run)s AND brand_id = %(brand)s AND NOT location_approximate
    ) c
)
DELETE FROM staging_outlets WHERE id IN (SELECT id FROM clustered WHERE rn > 1)
"""

UPSERT = """
INSERT INTO outlets (id, brand_id, name, address, postcode, city, state_id, district_id, geom, source,
                     source_ref, source_url, first_seen, last_seen, missed_runs, status, location_approximate)
SELECT outlet_id, brand_id, name, address, postcode, city, state_id, district_id, geom, source,
       source_ref, source_url, %(today)s, %(today)s, 0, 'open', location_approximate
FROM staging_outlets WHERE run_id = %(run)s AND brand_id = %(brand)s
ON CONFLICT (id) DO UPDATE SET
    name = EXCLUDED.name, address = EXCLUDED.address, postcode = EXCLUDED.postcode,
    city = EXCLUDED.city, state_id = EXCLUDED.state_id, district_id = EXCLUDED.district_id,
    geom = EXCLUDED.geom, source = EXCLUDED.source, source_ref = EXCLUDED.source_ref,
    source_url = EXCLUDED.source_url, location_approximate = EXCLUDED.location_approximate,
    last_seen = EXCLUDED.last_seen, missed_runs = 0, status = 'open'
RETURNING (xmax = 0) AS inserted
"""

# Open outlets of this brand that did not show up: count a miss, close at the second one.
CLOSURES = """
UPDATE outlets o SET missed_runs = o.missed_runs + 1,
       status = CASE WHEN o.missed_runs + 1 >= %(limit)s THEN 'closed' ELSE o.status END
WHERE o.brand_id = %(brand)s AND o.status = 'open'
  AND NOT EXISTS (SELECT 1 FROM staging_outlets s
                  WHERE s.run_id = %(run)s AND s.outlet_id = o.id)
RETURNING o.status
"""


def merge_brand(
    conn: psycopg.Connection, run_id: int, brand_id: str, today: date | None = None
) -> BrandMerge:
    today = today or date.today()
    p = {"run": run_id, "brand": brand_id, "today": today, "metres": DEDUPE_METRES,
         "limit": CLOSE_AFTER_MISSED_RUNS}  # fmt: skip
    staged = conn.execute(
        "SELECT count(*) FROM staging_outlets WHERE run_id = %(run)s AND brand_id = %(brand)s", p
    ).fetchone()[0]
    previous = previous_merged(conn, run_id, brand_id)
    result = BrandMerge(status="ok", staged=staged, previous=previous)
    reason = check_safety(staged, previous)
    if reason:
        result.status, result.reason = "skipped", reason
        return result
    with conn.transaction():
        conn.execute(ASSIGN_AREAS, p)
        conn.execute(DEDUPE, p)
        result.merged = conn.execute(
            "SELECT count(*) FROM staging_outlets WHERE run_id = %(run)s AND brand_id = %(brand)s",
            p,
        ).fetchone()[0]
        result.no_area = conn.execute(
            "SELECT count(*) FROM staging_outlets WHERE run_id = %(run)s AND brand_id = %(brand)s "
            "AND district_id IS NULL",
            p,
        ).fetchone()[0]
        flags = [r[0] for r in conn.execute(UPSERT, p).fetchall()]
        result.new = sum(flags)
        result.updated = len(flags) - result.new
        missed = [r[0] for r in conn.execute(CLOSURES, p).fetchall()]
        result.missing = len(missed)
        result.closed = missed.count("closed")
        conn.execute("UPDATE brands SET last_refreshed = now() WHERE id = %s", (brand_id,))
    return result


def refresh_area_stats(conn: psycopg.Connection) -> None:
    """Rebuild the per-area outlet counts that the /areas endpoints read (migration V6).
    Call once after a run's brands are merged; the view only counts open outlets."""
    conn.execute("REFRESH MATERIALIZED VIEW area_brand_counts")
    conn.commit()


def merge_run(
    conn: psycopg.Connection, run_id: int, brand_ids: list[str], today: date | None = None
) -> dict[str, BrandMerge]:
    return {b: merge_brand(conn, run_id, b, today) for b in brand_ids}
