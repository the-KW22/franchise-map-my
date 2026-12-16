"""Ms. Read: the stores page is an accordion, one entry per store: mall name as the title and
unit and floor in the body. Phone and WhatsApp numbers are cut off. No coordinates."""

from __future__ import annotations

import html
import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean, slugify

URL = "https://msreadshop.com/pages/our-stores"
STORE = re.compile(r"<summary>\s*MS\. READ (.*?)<span></span>\s*</summary>.*?<p>(.*?)</p>", re.S)


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    out = []
    for title, body in STORE.findall(page):
        mall = clean(html.unescape(title))
        if not mall:
            continue
        unit = html.unescape(re.sub(r"<[^>]+>", " ", body))
        unit = clean(re.split(r"\||Tel:", unit)[0])
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=slugify(mall),
                name=f"Ms. Read {mall.title()}",
                address=", ".join(p for p in (unit, mall.title()) if p),
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
