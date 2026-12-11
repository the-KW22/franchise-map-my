"""Focus Point: one static locator page, a block per state. Names and addresses only (no coordinates).
Brunei blocks are skipped. Phone and email in the page are ignored."""

from __future__ import annotations

import hashlib

from bs4 import BeautifulSoup

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean, slugify

PAGE = "https://www.focus-point.com.my/store-locator/"


def parse(page_html: str, brand: BrandConfig) -> list[RawOutlet]:
    soup = BeautifulSoup(page_html, "html.parser")
    out: dict[str, RawOutlet] = {}  # the page lists some stores under more than one block
    for block in soup.select("div.state-locator"):
        title = block.select_one(".state-title")
        if not title or "brunei" in title.get_text().lower():
            continue
        for item in block.select("div.item-store"):
            name = item.select_one(".store-name")
            addr = item.find("p")
            if not name or not addr or not clean(name.get_text()):
                continue
            n, a = clean(name.get_text()), clean(addr.get_text())
            digest = hashlib.sha1(f"{n}|{a}".encode()).hexdigest()[:8]
            out[f"{slugify(n)}-{digest}"] = RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=f"{slugify(n)}-{digest}",
                name=n,
                address=a,
                source_url=PAGE,
            )
    return list(out.values())


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(PAGE).text, brand)
