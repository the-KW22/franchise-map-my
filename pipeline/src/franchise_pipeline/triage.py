"""`pipeline triage`: a first look at candidate brands, written to a CSV for a human to review.

For each candidate it records: franchise and store-locator links found on the brand's site, the
best Wikidata matches, how many outlets OpenStreetMap has for the top match, and any All the Places
spiders with a similar name. Every check can fail on its own (the failure goes in the `notes`
column); nothing here works around a block, and every request goes through PoliteClient
(identifying User-Agent, at most 1 request/s per host)."""

from __future__ import annotations

import csv
import re
from pathlib import Path
from urllib.parse import urljoin

import httpx
import yaml
from bs4 import BeautifulSoup
from pydantic import BaseModel, ConfigDict, Field, model_validator

from .fetchers import FetchContext, atp, osm
from .http import PoliteClient

WIKIDATA_API = "https://www.wikidata.org/w/api.php"
FRANCHISE_WORDS = (
    "franchise",
    "waralaba",
    "kerjasama",
    "become a partner",
    "partner with",
    "cooperation",
)
LOCATOR_WORDS = (
    "store locator",
    "outlet",
    "locator",
    "find us",
    "find a",
    "our stores",
    "location",
    "cawangan",
    "kedai",
)
MAX_LINKS = 3
COLUMNS = [
    "id", "name", "category", "website", "franchise_links", "locator_links", "wikidata_id",
    "wikidata_matches", "osm_outlets", "atp_spiders", "notes",
]  # fmt: skip


class Candidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
    name: str
    category: str = ""
    website: str | None = None
    # a human-confirmed id; skips the Wikidata search
    wikidata_id: str | None = Field(default=None, pattern=r"^Q[0-9]+$")


class CandidateFile(BaseModel):
    candidates: list[Candidate]

    @model_validator(mode="after")
    def _unique(self) -> CandidateFile:
        ids = [c.id for c in self.candidates]
        dupes = {i for i in ids if ids.count(i) > 1}
        if dupes:
            raise ValueError(f"duplicate candidate ids: {sorted(dupes)}")
        return self


def load_candidates(path: Path) -> list[Candidate]:
    return CandidateFile.model_validate(yaml.safe_load(path.read_text(encoding="utf-8"))).candidates


def find_links(html: str, base_url: str) -> tuple[list[str], list[str]]:
    """Franchise and store-locator links on a page: absolute URLs, first few, in page order."""
    franchise: list[str] = []
    locator: list[str] = []
    for a in BeautifulSoup(html, "html.parser").find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        url = urljoin(base_url, href)
        text = f"{a.get_text(' ', strip=True)} {url}".lower()
        if any(w in text for w in FRANCHISE_WORDS):
            bucket = franchise
        elif any(w in text for w in LOCATOR_WORDS):
            bucket = locator
        else:
            continue
        if url not in bucket and len(bucket) < MAX_LINKS:
            bucket.append(url)
    return franchise, locator


def wikidata_matches(client: PoliteClient, name: str) -> list[tuple[str, str, str]]:
    resp = client.get(
        WIKIDATA_API,
        params={
            "action": "wbsearchentities", "search": name, "language": "en", "limit": 3,
            "format": "json",
        },
    )  # fmt: skip
    return [
        (h["id"], h.get("label", ""), h.get("description", ""))
        for h in resp.json().get("search", [])
    ]


def osm_count(client: PoliteClient, qid: str, mirrors: list[str] | None = None) -> int:
    q = (
        '[out:json][timeout:120];area["ISO3166-1"="MY"][admin_level=2]->.my;'
        f'nwr["brand:wikidata"="{qid}"](area.my);out count;'
    )
    last: Exception | None = None
    for url in mirrors or osm.MIRRORS:
        try:
            elements = client.post(url, data={"data": q}, timeout=180).json()["elements"]
            return int(elements[0]["tags"]["total"])
        except (httpx.HTTPError, ValueError, KeyError, IndexError) as e:
            last = e
    raise RuntimeError("every Overpass mirror failed") from last


def _squash(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def atp_spiders(names: list[str], brand_name: str) -> list[str]:
    """Spider ids whose name contains the brand's name (spaces and punctuation ignored)."""
    want = _squash(brand_name)
    found = []
    for n in names:
        stem = n.rsplit("/", 1)[-1].removesuffix(".geojson")
        if want and want in _squash(stem):
            found.append(stem)
    return sorted(found, key=lambda s: (not s.endswith("_my"), s))


def atp_spider_names(ctx: FetchContext) -> list[str]:
    """Every spider file in the latest All the Places run (one index read, shared by all brands)."""
    return list(atp._archive(ctx).entries)


def triage_candidate(
    c: Candidate, client: PoliteClient, spiders: list[str] | None
) -> dict[str, str]:
    """`spiders` is None when the All the Places index could not be read."""
    row = dict.fromkeys(COLUMNS, "")
    row.update(id=c.id, name=c.name, category=c.category, website=c.website or "")
    notes: list[str] = []
    client.begin_brand(c.id)

    if c.website:
        try:
            html = client.get(c.website).text
            franchise, locator = find_links(html, c.website)
            row["franchise_links"], row["locator_links"] = " ".join(franchise), " ".join(locator)
        except httpx.HTTPError as e:
            notes.append(f"site: {type(e).__name__}: {e}")
    else:
        notes.append("no website given")

    qid = c.wikidata_id
    try:
        found = wikidata_matches(client, c.name)
        row["wikidata_matches"] = " | ".join(f"{i} {label} ({d})" for i, label, d in found)
        if not qid and found:
            qid = found[0][0]
            notes.append("wikidata_id is the top search hit: check it")
    except (httpx.HTTPError, ValueError) as e:
        notes.append(f"wikidata: {type(e).__name__}: {e}")
    row["wikidata_id"] = qid or ""

    if qid:
        try:
            row["osm_outlets"] = str(osm_count(client, qid))
        except RuntimeError as e:
            notes.append(f"osm: {e}")

    if spiders is None:
        notes.append("atp: index not read")
    else:
        row["atp_spiders"] = " ".join(atp_spiders(spiders, c.name))

    row["notes"] = "; ".join(notes)
    return row


def write_csv(rows: list[dict[str, str]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
