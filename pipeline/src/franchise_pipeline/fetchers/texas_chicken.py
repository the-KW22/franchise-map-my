"""Texas Chicken Malaysia: the locations page lists every restaurant as a name and a directions link
whose text is the address. Phone numbers and opening hours are not read."""

from __future__ import annotations

import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, slugify, text

URL = "https://malaysia.texaschicken.com/locations"
ENTRY = re.compile(
    r'ltr:font-texas">([^<]+)</span>.*?text-third capitalize"><svg.*?</svg>([^<]+)</a>', re.S
)


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    out, seen = [], set()
    for name, address in ENTRY.findall(page):
        name, address = text(name), text(address)
        ref = slugify(f"{name} {address}") if name and address else ""
        if not ref or ref in seen:
            continue
        seen.add(ref)
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=ref,
                name=name.title(),
                address=address.title(),
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
