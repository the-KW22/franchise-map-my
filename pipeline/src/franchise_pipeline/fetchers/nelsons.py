"""Nelson's: the contact page lists stores under state headings. Only entries with an address are kept;
a few names have none. The list is far shorter than the outlet counts reported in the press."""

from __future__ import annotations

import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, slugify, text

URL = "https://nelsons.com.my/index.php/contact-us/"
CARD = re.compile(
    r"<(?:strong|b)>([^<]+)</(?:strong|b)>\s*<br />\s*"
    r'<span style="color: #c7c7c7;">(.*?)</span>',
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
                name=f"Nelson's {text(name)}",
                address=text(address),
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
