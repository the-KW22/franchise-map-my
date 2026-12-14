"""Geocoding with Nominatim (OpenStreetMap data, ODbL). At most 1 request/s, and every address
is looked up once: results, including misses, are cached (geocode_cache table, or memory).

An address is tried at street level first (full, then with unit/lot/floor fragments removed). If
none of those is found, the postcode and town are tried and the result is flagged `approximate`:
the pin is the middle of the postcode area, not the shop. Misses cached by an older version of
these rules are looked up again (see GEOCODE_VERSION)."""

from __future__ import annotations

import re
import time
from collections.abc import Callable
from typing import NamedTuple, Protocol

import psycopg
from geopy.exc import GeopyError
from geopy.geocoders import Nominatim

from .config import USER_AGENT

LatLng = tuple[float, float]

# Bump when the query rules change: cached misses from an older version are tried again.
GEOCODE_VERSION = "nominatim-7"


class Located(NamedTuple):
    lat: float
    lng: float
    approximate: bool = False  # True: postcode-level pin, not the outlet's own address


_STREET_WORD = re.compile(
    r"\b(jalan|jln|lorong|lrg|persiaran|lebuh|lebuhraya|susur|lengkok|solok|medan|taman|bandar|"
    r"pusat|kampung|kg|seksyen|section|desa|wisma|menara|plaza|mall|jaya)\b",
    re.I,
)
# A fragment that only locates the unit inside a building: "Lot 7A", "No 1", "Tingkat 1", "G-12".
_UNIT_PART = re.compile(
    r"^(?:(?:lot|unit|no|nos|level|lvl|aras|tingkat|tkt|floor|fl|blok|block|ground|lower|upper|"
    r"first|second|third|fourth|fifth|mezzanine|gf|lg|ug)\b.*|[a-z]{0,3}\d[\w\-/&.]*|[\d\s&/\-]+)$",
    re.I,
)
# A part that names a building a shop sits in: "Plaza Abdul Razak", "Kulai Hypermarket", "Petronas ...".
_BUILDING_WORD = re.compile(
    r"\b(plaza|mall|wisma|menara|kompleks|complex|hypermarket|terminal|pavilion|centre|center|sentral|"
    r"square|hospital|stesen|station|petronas|shell|caltex|petron|bhp|giant|aeon|mydin|lotus|tesco)\b",
    re.I,
)
# A building worth searching by its own name: a mall-type word, and no chain brand that has many branches.
_MALL_WORD = re.compile(
    r"\b(plaza|mall|parade|wisma|menara|kompleks|complex|pavilion|centre|center|sentral|square|hospital|hotel)\b",
    re.I,
)
_CHAIN_WORD = re.compile(
    r"\b(petronas|shell|caltex|petron|bhp|giant|aeon|mydin|lotus|tesco)\b", re.I
)
_POSTCODE = re.compile(r"\b\d{5}\b")
# 5 digits right after one of these is a lot or plot number, not a postcode ("Lot 13157", "PT 20126").
_LOT_BEFORE = re.compile(
    r"\b(?:lot|lots|pt|ptd|ptb|plot|no|nos|unit|geran|gm|hs\(?d\)?)\.?\s*(?:no\.?\s*)?$", re.I
)


def find_postcode(address: str) -> re.Match[str] | None:
    """The first 5-digit number that is not a lot number."""
    for m in _POSTCODE.finditer(address):
        if not _LOT_BEFORE.search(address[: m.start()]):
            return m
    return None


_HINT_NOISE = re.compile(r"\b(dt|drive[\s-]?thru|kiosk|express|cafe)\b", re.I)


def place_hint(name: str, brand_id: str) -> str | None:
    """The place part of an outlet name: "Marrybrown Pekan Kapar DT" -> "Pekan Kapar". Chain
    outlets are often named after the town or mall they are in, which the address may lack."""
    words = brand_id.replace("-", " ").lower()
    n = re.sub(r"\s+", " ", name).strip()
    for prefix in (words, words.replace(" ", "")):
        if n.lower().startswith(prefix):
            n = n[len(prefix) :]
            break
    else:
        return None  # not named "<brand> <place>": nothing to learn from it
    n = _HINT_NOISE.sub(" ", n)
    n = re.sub(r"\s+", " ", n).strip(" ,-")
    return n if len(n) >= 4 else None


def drop_repeats(address: str) -> str:
    """Remove comma parts that repeat an earlier part (some sources paste the address twice)."""
    seen: set[str] = set()
    kept = []
    for part in (p.strip() for p in address.split(",")):
        if part and address_key(part) not in seen:
            seen.add(address_key(part))
            kept.append(part)
    return ", ".join(kept)


def _is_unit_part(part: str) -> bool:
    if re.fullmatch(r"\d{5}", part) or _STREET_WORD.search(part):
        return False
    return bool(_UNIT_PART.match(part))


def address_key(address: str) -> str:
    """The cache key: lower case, punctuation and extra spaces removed."""
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", address.lower())).strip()


class GeocodeCache(Protocol):
    def get(self, key: str) -> tuple[bool, Located | None] | None: ...
    def put(self, key: str, point: Located | None) -> None: ...


class MemoryCache:
    def __init__(self) -> None:
        self.data: dict[str, Located | None] = {}

    def get(self, key: str):
        return (self.data[key] is not None, self.data[key]) if key in self.data else None

    def put(self, key: str, point: Located | None) -> None:
        self.data[key] = point


class DbCache:
    def __init__(self, conn: psycopg.Connection) -> None:
        self.conn = conn

    def get(self, key: str):
        row = self.conn.execute(
            "SELECT found, ST_Y(geom), ST_X(geom), precision, provider "
            "FROM geocode_cache WHERE address_key = %s",
            (key,),
        ).fetchone()
        if row is None:
            return None
        if row[0]:
            return True, Located(row[1], row[2], row[3] == "postcode")
        # A miss from older rules is not final: look the address up again.
        return (False, None) if row[4] == GEOCODE_VERSION else None

    def put(self, key: str, point: Located | None) -> None:
        self.conn.execute(
            """INSERT INTO geocode_cache (address_key, found, geom, precision, provider)
               VALUES (%s, %s, CASE WHEN %s THEN ST_SetSRID(ST_MakePoint(%s, %s), 4326) END, %s, %s)
               ON CONFLICT (address_key) DO UPDATE
               SET found = EXCLUDED.found, geom = EXCLUDED.geom, precision = EXCLUDED.precision,
                   provider = EXCLUDED.provider, fetched_at = now()""",
            (
                key,
                point is not None,
                point is not None,
                point.lng if point else 0,
                point.lat if point else 0,
                "postcode" if point and point.approximate else "street",
                GEOCODE_VERSION,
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
    def _with_country(q: str) -> str:
        return q if "malaysia" in q.lower() else f"{q}, Malaysia"

    @classmethod
    def _queries(cls, address: str, hint: str | None = None) -> list[tuple[str, bool]]:
        """(query, approximate) in the order to try. Street level first: the address as given, then
        without the lot/unit part(s) in front, then with every unit/floor fragment removed. The last
        resort is the postcode and town, which gives a pin in the postcode area (approximate)."""
        address = drop_repeats(address)
        parts = [p.strip() for p in address.split(",") if p.strip()]
        street: list[str] = []
        for skip in range(3):
            if len(parts) - skip >= 2 or skip == 0:
                street.append(", ".join(parts[skip:]) or address)
        cleaned = [p for p in parts if not _is_unit_part(p)]
        if cleaned:
            street.append(", ".join(cleaned))
            if len(cleaned) >= 3:
                street.append(", ".join(cleaned[1:]))
        # Approximate pins, most precise first: the named building, then the street, then the postcode.
        approx: list[str] = []
        for i, part in enumerate(cleaned):
            if _BUILDING_WORD.search(part):
                area = ", ".join(cleaned[i + 1 :][-3:] or cleaned[:i][-2:])
                approx.append(f"{part}, {area}" if area else part)
                if (
                    _MALL_WORD.search(part)
                    and not _CHAIN_WORD.search(part)
                    and len(part.split()) >= 2
                ):
                    approx.append(
                        part
                    )  # a long street after the name can stop Nominatim finding it
                break
        for i, part in enumerate(cleaned):
            if _STREET_WORD.search(part) and not _BUILDING_WORD.search(part):
                approx.append(", ".join([part, *cleaned[i + 1 :][-2:]]))
                break
        m = find_postcode(address)
        fallback = None
        if m:
            tail = address[m.start() :].strip(" ,")
            fallback = cls._with_country(re.sub(r"\s+,", ",", tail))
        out: list[tuple[str, bool]] = []
        for q in street:
            q = cls._with_country(q)
            # a query that is only the postcode part is the approximate fallback, whatever made it
            if q != fallback and (q, False) not in out:
                out.append((q, False))
        if hint:  # last: the least reliable, but often the only town the outlet gives us
            street_part = next((p for p in cleaned if _STREET_WORD.search(p)), None)
            if street_part and address_key(hint) not in address_key(address):
                approx_hint = [f"{street_part}, {hint}"]
            else:
                approx_hint = []
            if not _CHAIN_WORD.search(
                hint
            ):  # "Petronas X" alone matches a branch in the wrong state
                approx_hint.append(hint)
        else:
            approx_hint = []
        for q in approx + ([fallback] if fallback else []) + approx_hint:
            q = cls._with_country(q)
            if (q, False) not in out and (q, True) not in out:
                out.append((q, True))
        return out

    def geocode(self, address: str, hint: str | None = None) -> Located | None:
        key = address_key(address)
        if not key:
            return None
        hit = self.cache.get(key)
        if hit is not None:
            return hit[1]
        found: Located | None = None
        try:
            for query, approximate in self._queries(address, hint):
                self._pause()
                self.lookups += 1
                point = self.provider(query)
                if point:
                    found = Located(point[0], point[1], approximate)
                    break
        except (GeopyError, OSError):
            return None  # transient: do not cache, try again next run
        self.cache.put(key, found)
        return found
