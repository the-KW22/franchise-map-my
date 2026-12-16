"""Mail Boxes Etc Malaysia: a paginated store search, a dozen cards per page (name, address).
No coordinates."""

from __future__ import annotations

import html
import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

URL = "https://www.mbe.com.my/advance_search?state=&page="
MAX_PAGES = 30
CARD = re.compile(
    r'<a href="(https?://www\.mbe\.com\.my/store_details/[^"]+)" class="store_card[^"]*"'
    r".*?<h3>(.*?)</h3>\s*<p>(.*?)</p>",
    re.S,
)


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    out = []
    for link, name, address in CARD.findall(page):
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=link.rstrip("/").split("/store_details/")[1],
                name=f"MBE {clean(html.unescape(name))}",
                address=clean(html.unescape(address)),
                source_url=link,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    found: dict[str, RawOutlet] = {}
    for number in range(1, MAX_PAGES + 1):
        rows = parse(ctx.client.get(f"{URL}{number}").text, brand)
        new = [r for r in rows if r.source_ref not in found]
        if not new:
            break
        found.update({r.source_ref: r for r in new})
    return list(found.values())
