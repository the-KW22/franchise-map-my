"""Big Apple Donuts & Coffee: one server-rendered store directory page, a card per store (name,
address, link to the store page). No coordinates. The site's robots.txt asks for a 10 s crawl
delay, so this fetcher makes a single request."""

from __future__ import annotations

from bs4 import BeautifulSoup

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean, slugify

PAGE = "https://www.bigappledonuts.com/stores/malaysia/"


def parse(page_html: str, brand: BrandConfig) -> list[RawOutlet]:
    out: dict[str, RawOutlet] = {}
    for card in BeautifulSoup(page_html, "html.parser").select("div.stores-info"):
        name, addr = card.find("h4"), card.select_one(".stores-add p")
        link = card.select_one(".btn-more-stores a")
        if not name or not addr or not clean(name.get_text()):
            continue
        n = clean(name.get_text())
        url = link["href"] if link and link.get("href") else PAGE
        ref = slugify(url.rstrip("/").rsplit("/", 1)[-1]) or slugify(n)
        out[ref] = RawOutlet(
            brand_id=brand.id,
            source="locator",
            source_ref=ref,
            name=f"Big Apple {n}" if "big apple" not in n.lower() else n,
            address=clean(addr.get_text(" ")),
            source_url=url,
        )
    return list(out.values())


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(PAGE).text, brand)
