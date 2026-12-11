"""Geocoding with Nominatim (OpenStreetMap data, ODbL). At most 1 request/s, and every address
is looked up once: results, including misses, are cached (geocode_cache table, or memory)."""

from __future__ import annotations

import re
import time
from collections.abc import Callable
from typing import Protocol

import psycopg
from geopy.exc import GeopyError
from geopy.geocoders import Nominatim

from .config import USER_AGENT

LatLng = tuple[float, float]


def address_key(address: str) -> str:
    """The cache key: lower case, punctuation and extra spaces removed."""
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", address.lower())).strip()


class GeocodeCache(Protocol):
    def get(self, key: str) -> tuple[bool, LatLng | None] | None: ...
    def put(self, key: str, point: LatLng | None) -> None: ...


class MemoryCache:
    def __init__(self) -> None:
        self.data: dict[str, LatLng | None] = {}

    def get(self, key: str):
        return (self.data[key] is not None, self.data[key]) if key in self.data else None

    def put(self, key: str, point: LatLng | None) -> None:
        self.data[key] = point


class DbCache:
    def __init__(self, conn: psycopg.Connection) -> None:
        self.conn = conn

    def get(self, key: str):
        row = self.conn.execute(
            "SELECT found, ST_Y(geom), ST_X(geom) FROM geocode_cache WHERE address_key = %s", (key,)
        ).fetchone()
        if row is None:
            return None
        return (True, (row[1], row[2])) if row[0] else (False, None)

    def put(self, key: str, point: LatLng | None) -> None:
        self.conn.execute(
            """INSERT INTO geocode_cache (address_key, found, geom)
               VALUES (%s, %s, CASE WHEN %s THEN ST_SetSRID(ST_MakePoint(%s, %s), 4326) END)
               ON CONFLICT (address_key) DO UPDATE
               SET found = EXCLUDED.found, geom = EXCLUDED.geom, fetched_at = now()""",
            (
                key,
                point is not None,
                point is not None,
                point[1] if point else 0,
                point[0] if point else 0,
            ),
        )
        self.conn.commit()


class Geocoder:
    def __init__(
        self,
        cache: GeocodeCache,
        *,
        provider: Callable[[str], LatLng | None] | None = None,
        min_interval: float = 1.0,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.cache = cache
        self.provider = provider or self._nominatim
        self.min_interval = min_interval
        self._sleep, self._clock = sleep, clock
        self._last: float | None = None
        self._nom = None
        self.lookups = 0  # real network lookups made

    def _nominatim(self, query: str) -> LatLng | None:
        if self._nom is None:
            self._nom = Nominatim(user_agent=USER_AGENT, timeout=15)
        loc = self._nom.geocode(query, country_codes="my", exactly_one=True)
        return (loc.latitude, loc.longitude) if loc else None

    def _pause(self) -> None:
        if self._last is not None:
            gap = self.min_interval - (self._clock() - self._last)
            if gap > 0:
                self._sleep(gap)
        self._last = self._clock()

    @staticmethod
    def _queries(address: str) -> list[str]:
        """The full address, then without the lot/unit part(s) in front, which Nominatim often does
        not know. Never coarser than street level: town-level pins would collapse neighbouring outlets."""
        parts = [p.strip() for p in address.split(",") if p.strip()]
        out = []
        for skip in range(3):
            if len(parts) - skip >= 2 or skip == 0:
                q = ", ".join(parts[skip:]) or address
                out.append(q if "malaysia" in q.lower() else f"{q}, Malaysia")
        return out

    def geocode(self, address: str) -> LatLng | None:
        key = address_key(address)
        if not key:
            return None
        hit = self.cache.get(key)
        if hit is not None:
            return hit[1]
        point = None
        try:
            for query in self._queries(address):
                self._pause()
                self.lookups += 1
                point = self.provider(query)
                if point:
                    break
        except (GeopyError, OSError):
            return None  # transient: do not cache, try again next run
        self.cache.put(key, point)
        return point
