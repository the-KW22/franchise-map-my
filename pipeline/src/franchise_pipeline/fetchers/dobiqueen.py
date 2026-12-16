"""dobiQueen: /stores lists every outlet page, and each outlet page has the address and a Waze link
whose `ll=` value is the outlet's coordinates. One request per outlet (about 100), paced by the
shared client. Phone numbers on the pages are ignored."""

from __future__ import annotations

import re
from urllib.parse import unquote, urljoin

from bs4 import BeautifulSoup

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

BASE = "https://www.dobiqueen.my"
LL = re.compile(r"ll=(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)")


def parse_index(page_html: str) -> list[str]:
    """Outlet page URLs from the /stores page, in page order, without repeats."""
    soup = BeautifulSoup(page_html, "html.parser")
    urls = [urljoin(BASE, a["href"]) for a in soup.select("a.x-outlet-item-link[href]")]
    return list(dict.fromkeys(urls))


def parse_outlet(page_html: str, url: str, brand: BrandConfig) -> RawOutlet | None:
    soup = BeautifulSoup(page_html, "html.parser")
    h1 = soup.find("h1")
    block = soup.select_one(".x-outlet-address-block")
    if not h1 or not block:
        return None
    name = re.sub(r"^Dobi in\s+", "", clean(h1.get_text()) or "")
    parts = [clean(d.get_text()) for d in block.find_all("div")]
    address = ", ".join(p for p in parts if p)
    waze = soup.select_one('a[href*="waze.com"]')
    m = LL.search(unquote(waze["href"]) if waze else "")
    if not name or not address:
        return None
    return RawOutlet(
        brand_id=brand.id,
        source="locator",
        source_ref=url.rstrip("/").rsplit("/", 1)[-1],
        name=f"dobiQueen {name}",
        address=address,
        lat=float(m.group(1)) if m else None,
        lng=float(m.group(2)) if m else None,
        source_url=url,
    )


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    urls = parse_index(ctx.client.get(f"{BASE}/stores").text)
    if not urls:
        raise ValueError("dobiQueen /stores listed no outlets (page changed?)")
    rows = (parse_outlet(ctx.client.get(u).text, u, brand) for u in urls)
    return [r for r in rows if r]
