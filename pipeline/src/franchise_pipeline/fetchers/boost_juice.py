"""Boost Juice Malaysia: the brand's Momos microsite is a Next.js page with every location in its
__NEXT_DATA__ JSON (name, address, [lat, lng]). Locations not marked OPEN are skipped.
Phone numbers and opening hours are ignored."""

from __future__ import annotations

import json
import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

PAGE = "https://restaurant.momos.io/boost-icb2b/locations"
NEXT_DATA = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)


def parse(page_html: str, brand: BrandConfig) -> list[RawOutlet]:
    m = NEXT_DATA.search(page_html)
    if not m:
        raise ValueError("Boost Juice locator: __NEXT_DATA__ not found (page changed?)")
    out = []
    for loc in json.loads(m.group(1))["props"]["pageProps"]["data"]:
        if loc.get("gmbFkLocationStatus") != "OPEN" or not loc.get("id") or not loc.get("name"):
            continue
        ll = loc.get("latLong") or []
        lat, lng = (ll[0], ll[1]) if len(ll) == 2 else (None, None)
        address = clean(
            ", ".join(p for p in (clean(loc.get("address1")), clean(loc.get("address2"))) if p)
        )
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=loc["id"],
                name=clean(loc["name"]) or brand.name,
                address=address,
                city=clean(loc.get("city")),
                lat=lat,
                lng=lng,
                source_url=PAGE,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(PAGE).text, brand)
