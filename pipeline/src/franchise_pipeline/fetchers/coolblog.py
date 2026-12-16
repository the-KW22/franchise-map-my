"""Coolblog: the stores page embeds every kiosk as JSON (name, address, coordinates)."""

from __future__ import annotations

import json
import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

URL = "https://www.coolblog.com.my/stores/"
DATA = re.compile(r'<script type="application/json" data-cb-data>(.*?)</script>', re.S)


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    match = DATA.search(page)
    if not match:
        return []
    out = []
    for s in json.loads(match.group(1)):
        name = clean(s.get("name"))
        if not name or not s.get("id"):
            continue
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=s["id"],
                name=f"Coolblog {name}",
                address=clean(s.get("address")),
                lat=s.get("lat"),
                lng=s.get("lng"),
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
