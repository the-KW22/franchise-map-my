"""Wash Studio: the WP Store Locator records only carry the owner's business name (often a person),
so each store's own page is read for the address and coordinates and the outlet is named by place."""

from __future__ import annotations

import json
import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

LIST_URL = "https://www.washstudiolaundry.com.my/wp-json/wp/v2/wpsl_stores?per_page=100"
LOCATION = re.compile(r'"locations":(\[\{.*?\}\])\}', re.S)


def parse(page: str, brand: BrandConfig, link: str) -> list[RawOutlet]:
    found = LOCATION.search(page)
    if not found:
        return []
    out = []
    for loc in json.loads(found.group(1)):
        place = clean(loc.get("address2")) or clean(loc.get("city")) or ""
        parts = [
            loc.get("address"),
            loc.get("address2"),
            loc.get("zip"),
            loc.get("city"),
            loc.get("state"),
        ]
        address = clean(" ".join(clean(p) or "" for p in parts))
        if not address:
            continue
        lat, lng = clean(loc.get("lat")), clean(loc.get("lng"))
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=str(loc["id"]),
                name=f"Wash Studio {place}".strip(),
                address=address,
                postcode=clean(loc.get("zip")),
                city=clean(loc.get("city")),
                lat=float(lat) if lat else None,
                lng=float(lng) if lng else None,
                source_url=link,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    out = []
    for store in json.loads(ctx.client.get(LIST_URL).text):
        out += parse(ctx.client.get(store["link"]).text, brand, store["link"])
    return out
