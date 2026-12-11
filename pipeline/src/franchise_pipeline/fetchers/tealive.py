"""Tealive: server-rendered state pages under /outlets/ (name + address, no coordinates).
Selectors use structure (a link inside an h3, then the next paragraph) because CSS class names are hashed."""

from __future__ import annotations

import re

from bs4 import BeautifulSoup

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

BASE = "https://www.tealive.com.my"
STATE_LINK = re.compile(r"^/outlets/([a-z0-9-]+)/$")
OUTLET_LINK = re.compile(r"^/outlets/([a-z0-9-]+/[a-z0-9-]+)/$")


def state_paths(index_html: str) -> list[str]:
    soup = BeautifulSoup(index_html, "html.parser")
    seen: dict[str, None] = {}
    for a in soup.find_all("a", href=STATE_LINK):
        seen[a["href"]] = None
    return list(seen)


def parse_state(page_html: str, brand: BrandConfig) -> list[RawOutlet]:
    soup = BeautifulSoup(page_html, "html.parser")
    out = []
    for h3 in soup.find_all("h3"):
        a = h3.find("a", href=OUTLET_LINK)
        addr = h3.find_next_sibling("p")
        if not a or not addr:
            continue
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=OUTLET_LINK.match(a["href"]).group(1),
                name=clean(a.get_text()),
                address=clean(addr.get_text()),
                source_url=BASE + a["href"],
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    states = state_paths(ctx.client.get(f"{BASE}/outlets/").text)
    if not states:
        raise ValueError("Tealive outlets index lists no state pages; the page changed")
    out: list[RawOutlet] = []
    for path in states:
        out += parse_state(ctx.client.get(BASE + path).text, brand)
    return out
