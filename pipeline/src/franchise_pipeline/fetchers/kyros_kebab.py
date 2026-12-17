"""Kyros Kebab: outlet boxes on the home page (name, address). No coordinates."""

from __future__ import annotations

import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, slugify, text

URL = "https://kyroskebab.com.my/"
CARD = re.compile(
    r'<h3 class="elementor-image-box-title">KYROS KEBAB\s*<br>\s*<span>@(.*?)</span></h3>\s*'
    r'<p class="elementor-image-box-description">(.*?)</p>',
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
                name=f"Kyros Kebab {text(name)}",
                address=text(address),
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
