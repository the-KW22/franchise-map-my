"""Marrybrown: the outlet list comes from the WordPress REST API (ids and links, no addresses);
addresses are in the rendered /location/ page, matched to the list by WordPress post id."""

from __future__ import annotations

import html
import re

from bs4 import BeautifulSoup

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

REST = "https://marrybrown.com/wp-json/wp/v2/location"
PAGE = "https://marrybrown.com/location/"


def parse_page(page_html: str) -> dict[int, str]:
    """post id -> address, from the Elementor loop items on the location page."""
    soup = BeautifulSoup(page_html, "html.parser")
    out = {}
    for item in soup.select("div.e-loop-item"):
        m = next(
            (
                re.fullmatch(r"e-loop-item-(\d+)", c)
                for c in item.get("class", [])
                if c.startswith("e-loop-item-")
            ),
            None,
        )
        addr = item.select_one("p.elementor-heading-title")
        if m and addr and clean(addr.get_text()):
            out[int(m.group(1))] = clean(addr.get_text())
    return out


def build(posts: list[dict], addresses: dict[int, str], brand: BrandConfig) -> list[RawOutlet]:
    return [
        RawOutlet(
            brand_id=brand.id,
            source="locator",
            source_ref=p["id"],
            name=clean(html.unescape(p["title"]["rendered"])),
            address=addresses.get(p["id"]),
            source_url=p.get("link"),
        )
        for p in posts
        if p.get("status", "publish") == "publish"
    ]


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    posts: list[dict] = []
    page, pages = 1, 1
    while page <= pages:
        resp = ctx.client.get(
            REST, params={"per_page": 100, "page": page, "_fields": "id,slug,link,title,status"}
        )
        pages = int(resp.headers.get("X-WP-TotalPages", 1))
        posts += resp.json()
        page += 1
    addresses = parse_page(ctx.client.get(PAGE).text)
    return build(posts, addresses, brand)
