"""Subway Malaysia: the locator page (Joomla FocalPoint) embeds every outlet as `markerData` JSON
with coordinates; the name and address are in each marker's info-box HTML. Opening hours in the
info box are ignored."""

from __future__ import annotations

import json

from bs4 import BeautifulSoup

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

PAGE = "https://www.subway.com.my/find-a-subway"
KEY = '"markerData":'


def parse(page_html: str, brand: BrandConfig) -> list[RawOutlet]:
    start = page_html.find(KEY)
    if start < 0:
        raise ValueError("Subway locator: markerData not found (page changed?)")
    markers, _ = json.JSONDecoder().raw_decode(page_html[start + len(KEY) :])
    out = []
    for m in markers:
        box = BeautifulSoup(m["infoBox"]["content"], "html.parser")
        name = box.find("h4")
        addr = box.select_one(".infoboxcontent p")
        pos = m.get("position") or {}
        if not name or not clean(name.get_text()):
            continue
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=str(m["id"]),
                name=clean(name.get_text()),
                address=clean(addr.get_text()) if addr else None,
                lat=float(pos["lat"]) if pos.get("lat") else None,
                lng=float(pos["lng"]) if pos.get("lng") else None,
                source_url=PAGE,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(PAGE).text, brand)
