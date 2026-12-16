"""Curves Malaysia: one locator page, a block per club (name, address, map links). The coordinates
come from the `ll=` value in each club's Waze link. Phone numbers and opening hours are ignored."""

from __future__ import annotations

import hashlib
import re
from urllib.parse import unquote

from bs4 import BeautifulSoup

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean, slugify

PAGE = "https://curves.com.my/locations/"
LL = re.compile(r"ll=(-?\d+(?:\.\d+)?)(?:%2C|,)(-?\d+(?:\.\d+)?)")


def parse(page_html: str, brand: BrandConfig) -> list[RawOutlet]:
    out = []
    soup = BeautifulSoup(page_html, "html.parser")
    for block in soup.select(".wp-block-media-text__content"):
        title = block.find("h3")
        if not title or not block.find("table"):
            continue  # the HQ address sits in a block with no table
        name = clean(title.get_text())
        address = None
        for td in block.select("td"):
            text = clean(td.get_text(" "))
            if text and not td.find("a") and "Operation Hours" not in text:
                address = text
        waze = block.select_one('a[href*="waze.com"]')
        m = LL.search(unquote(waze["href"]) if waze else "")
        if not name or not address:
            continue
        digest = hashlib.sha1(f"{name}|{address}".encode()).hexdigest()[:8]
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=f"{slugify(name)}-{digest}",
                name=f"Curves {name}",
                address=address,
                lat=float(m.group(1)) if m else None,
                lng=float(m.group(2)) if m else None,
                source_url=PAGE,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(PAGE).text, brand)
