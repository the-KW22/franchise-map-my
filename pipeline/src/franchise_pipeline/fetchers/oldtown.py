"""OldTown White Coffee: one server-rendered locator page, a card per outlet (name, address, map
link). No coordinates. Phone numbers and opening hours in the cards are ignored."""

from __future__ import annotations

import hashlib

from bs4 import BeautifulSoup

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean, slugify

PAGE = "https://www.oldtownmy.com/store-locator/"


def parse(page_html: str, brand: BrandConfig) -> list[RawOutlet]:
    out: dict[str, RawOutlet] = {}
    for item in BeautifulSoup(page_html, "html.parser").select("div.item"):
        name, addr = item.select_one(".sloc"), item.select_one(".sadd")
        if not name or not addr or not clean(name.get_text()):
            continue
        n, a = clean(name.get_text()), clean(addr.get_text())
        digest = hashlib.sha1(f"{n}|{a}".encode()).hexdigest()[:8]
        ref = f"{slugify(n)}-{digest}"
        out[ref] = RawOutlet(
            brand_id=brand.id, source="locator", source_ref=ref, name=n, address=a, source_url=PAGE
        )
    return list(out.values())


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(PAGE).text, brand)
