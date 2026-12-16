"""Natural Health Farm: the locate-us page mixes the chain's own "NHF" outlets with independent shops
that stock its products. Only the NHF-named ones with a Malaysian postcode are kept."""

from __future__ import annotations

import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, slugify, text

URL = "https://nhf.com.my/eng/locate-us/"
PARAGRAPH = re.compile(r"<p[^>]*>(.*?)</p>", re.S)
CARD = re.compile(r"<(strong|b)>(.*?)</\1>\s*<br\s*/?>(.*)", re.S)
OWN = re.compile(r"\bNHF\b|^Natural Health Farm", re.I)


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    out = []
    for paragraph in PARAGRAPH.findall(page):
        match = CARD.search(paragraph)
        if not match:
            continue
        name, address = text(match.group(2)), text(match.group(3))
        if not name or not OWN.search(name) or not re.search(r"\b\d{5}\b", address or ""):
            continue
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=slugify(name),
                name=name,
                address=address,
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
