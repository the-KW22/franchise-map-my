"""SugarBun: static HTML pages per region, a block per outlet (name, address, phone, map link).
Brunei and the Pezzo pizza pages are skipped. No coordinates. Phone numbers are ignored."""

from __future__ import annotations

import hashlib
import html
import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean, slugify

BASE = "https://sugarbun.com/"
PAGES = ["find-us", "find-us-btu", "find-us-myy", "find-us-sbh", "find-us-sbw", "find-us-wm"]


def parse(page: str, brand: BrandConfig, url: str = BASE) -> list[RawOutlet]:
    out: dict[str, RawOutlet] = {}
    for chunk in page.split("<b>")[1:]:
        name_part, _, rest = chunk.partition("</b>")
        # a region heading has no phone line and no map link after it
        body = re.split(r"Tel\s*:", rest, maxsplit=1)
        if len(body) < 2 and "maps.app.goo.gl" not in rest:
            continue
        name = clean(html.unescape(re.sub(r"<[^>]+>", " ", name_part)))
        address = clean(html.unescape(re.sub(r"<[^>]*>", ", ", body[0])).replace(" ,", ","))
        if not name or not address:
            continue
        address = re.sub(r"(,\s*)+", ", ", address).strip(", ")
        digest = hashlib.sha1(f"{name}|{address}".encode()).hexdigest()[:8]
        ref = f"{slugify(name)}-{digest}"
        out[ref] = RawOutlet(
            brand_id=brand.id, source="locator", source_ref=ref,
            name=name, address=address, source_url=url,
        )  # fmt: skip
    return list(out.values())


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    rows: dict[str, RawOutlet] = {}
    for page in PAGES:
        url = f"{BASE}{page}.html"
        for r in parse(ctx.client.get(url).text, brand, url):
            rows.setdefault(r.source_ref, r)
    return list(rows.values())
