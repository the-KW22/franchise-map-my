"""The Manhattan Fish Market Malaysia: the store locator's WordPress records give only the mall name,
so that is the address the geocoder gets."""

from __future__ import annotations

import json

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, text

URL = "https://www.manhattanfishmarket.com/malaysia/wp-json/wp/v2/wpsl_stores?per_page=100"


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    out = []
    for store in json.loads(page):
        mall = text(store["title"]["rendered"])
        if not mall:
            continue
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=str(store["id"]),
                name=f"The Manhattan Fish Market {mall}",
                address=mall,
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
