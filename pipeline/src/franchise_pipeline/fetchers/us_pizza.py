"""US Pizza: the store location page lists every outlet (name, address). Phone lines are never read."""

from __future__ import annotations

import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import TRAILING_PHONE, FetchContext, slugify, text

URL = "https://uspizza.my/store-location/"
CARD = re.compile(
    r'<strong>\s*US PIZZA([^<]*)</strong><br\s*/?>\s*<span class="font-152325">(.*?)</span>',
    re.S,
)


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    out = []
    for name, address in CARD.findall(page):
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=slugify(text(name) or ""),
                name=f"US Pizza {text(name)}",
                address=TRAILING_PHONE.sub("", text(address) or "") or None,
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
