"""LaundryBar: the outlets are a WordPress custom post type, read from the REST API 100 at a time.
Only the address is read from each record's fields; phone and WhatsApp numbers are not."""

from __future__ import annotations

import json

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean, text

URL = "https://laundrybar.com.my/wp-json/wp/v2/location?per_page=100&page="


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    out = []
    for record in json.loads(page):
        name = text(record["title"]["rendered"])
        address = clean((record.get("acf") or {}).get("address"))
        if not name or not address:
            continue
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=str(record["id"]),
                name=f"LaundryBar {name}",
                address=address,
                source_url=record["link"],
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    first = ctx.client.get(f"{URL}1")
    out = parse(first.text, brand)
    for number in range(2, int(first.headers["x-wp-totalpages"]) + 1):
        out += parse(ctx.client.get(f"{URL}{number}").text, brand)
    return out
