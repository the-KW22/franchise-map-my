"""Celmonze: the outlet page embeds its map's places as JSON (address and coordinates).
Entries for other countries are dropped; some Malaysian ones leave the country empty."""

from __future__ import annotations

import json

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

URL = "https://celmonzesignatureaesthetic.com/outlet/"


def coordinate(value: str | None) -> float | None:
    """The site has stray commas after some numbers."""
    value = (value or "").strip(" ,")
    return float(value) if value else None


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    start = page.find('"places":[')
    if start < 0:
        return []
    places, _ = json.JSONDecoder().raw_decode(page[start + len('"places":') :])
    out = []
    for place in places:
        title, where = clean(place.get("title")), place.get("location") or {}
        if not title or where.get("country") not in (None, "", "Malaysia"):
            continue
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=str(place["id"]),
                name=f"Celmonze {title}",
                address=clean(place.get("address")),
                postcode=clean(where.get("postal_code")),
                city=clean(where.get("city")),
                lat=coordinate(where.get("lat")),
                lng=coordinate(where.get("lng")),
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
