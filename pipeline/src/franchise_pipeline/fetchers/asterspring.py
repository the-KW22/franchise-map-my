"""AsterSpring: the store locator page sets `var locations = [...]` for all countries.
Only Malaysian entries are kept; phone and WhatsApp fields are never read."""

from __future__ import annotations

import json
import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

URL = "https://asterspring.com/pages/store-locator"
# The array is JavaScript, not JSON: it ends with a trailing comma.
ARRAY = re.compile(r"var locations = (\[.*?),?\s*\];", re.S)


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    match = ARRAY.search(page)
    if not match:
        return []
    stores = json.loads(match.group(1) + "]")
    out = []
    for s in stores:
        title = clean(s.get("title"))
        if not title or s.get("country") not in ("MY", "Malaysia"):
            continue
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=str(s["store_id"]),
                name=f"AsterSpring {title}",
                address=clean(s.get("address")),
                postcode=str(s["postcode"]) if s.get("postcode") else None,
                lat=s.get("latitude"),
                lng=s.get("longitude"),
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
