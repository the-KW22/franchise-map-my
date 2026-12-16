"""Ayam Penyet AP: the home page's outlet list (name, address lines, phone). Phone numbers are cut.
The page claims more restaurants than it lists."""

from __future__ import annotations

import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import TRAILING_PHONE, FetchContext, clean, slugify, text

URL = "http://www.ayampenyet-ap.com/"
PARAGRAPH = re.compile(r"<p[^>]*>(.*?)</p>", re.S)
CARD = re.compile(r"<(b|strong)>(.*?)</\1>(.*)", re.S)


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    start = page.find("Our Outlets")
    if start < 0:
        return []
    out = []
    for paragraph in PARAGRAPH.findall(page[start : page.find("</section>", start)]):
        match = CARD.search(paragraph)
        if not match:
            continue
        name = text(match.group(2))
        lines = (text(line) or "" for line in re.split(r"<br\s*/?>", match.group(3)))
        address = clean(" ".join(TRAILING_PHONE.sub("", line) for line in lines))
        if not name or not address:
            continue
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=slugify(name),
                name=f"Ayam Penyet AP {name}",
                address=address,
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
