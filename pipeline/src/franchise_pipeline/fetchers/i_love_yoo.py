"""I Love Yoo: one static page per region, a heading and address per outlet. Closed outlets are
left in HTML comments, so comments are removed first. No coordinates."""

from __future__ import annotations

import html
import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean, slugify

BASE = "https://www.iloveyoo.com.my/"
PAGES = ("kuala-lumpur", "selangor", "southern", "northern", "east-coast", "sabah-sarawak")
CARD = re.compile(r"<h4>(.*?)</h4>\s*<p>(.*?)</p>", re.S)


def _text(fragment: str) -> str | None:
    return clean(html.unescape(re.sub(r"<[^>]+>", " ", fragment)))


def parse(page: str, brand: BrandConfig, url: str = BASE) -> list[RawOutlet]:
    out = []
    for heading, body in CARD.findall(re.sub(r"<!--.*?-->", "", page, flags=re.S)):
        name, address = _text(heading), _text(body)
        if not name or not address:
            continue
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=slugify(name),
                name=f"I Love Yoo {name}",
                address=address,
                source_url=url,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    found: dict[str, RawOutlet] = {}
    for page in PAGES:
        url = f"{BASE}{page}"
        found.update({r.source_ref: r for r in parse(ctx.client.get(url).text, brand, url)})
    return list(found.values())
