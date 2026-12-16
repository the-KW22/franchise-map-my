"""Cambridge English For Life: a static list of centres with coordinates. Phone, fax and email
are never read."""

from __future__ import annotations

import html
import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean, slugify

URL = "https://cambridgeforlife.org/centres"
BLOCK = 'class="centre-list p-4'


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    out = []
    for block in page.split(BLOCK)[1:]:
        name = re.search(r"<h4>(.*?)</h4>", block, re.S)
        address = re.search(r'<p class="address[^"]*">(.*?)</p>', block, re.S)
        if not name or not address:
            continue
        title = clean(html.unescape(name.group(1)))
        lat = re.search(r'data-lat="(-?\d+\.\d+)"', block.split(">")[0])
        lng = re.search(r'data-lng="(-?\d+\.\d+)"', block.split(">")[0])
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=slugify(title),
                name=f"Cambridge English For Life {title}",
                address=clean(html.unescape(re.sub(r"<[^>]+>", " ", address.group(1)))),
                lat=float(lat.group(1)) if lat else None,
                lng=float(lng.group(1)) if lng else None,
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
