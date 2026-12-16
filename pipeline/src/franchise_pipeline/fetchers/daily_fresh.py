"""Daily Fresh: the home page lists kiosks by state (name, address). No coordinates."""

from __future__ import annotations

import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, slugify, text

URL = "https://dailyfresh.com.my/"
CARD = re.compile(
    r'class="ct-link div-location"\s+href="[^"]*"[^>]*>(.*?</h6>)(.*?)</a>',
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
                name=f"Daily Fresh {text(name)}",
                address=text(address),
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
