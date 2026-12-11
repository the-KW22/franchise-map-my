"""7-Eleven Malaysia: the Agile Store Locator plugin behind /store-locator/.
Two requests: the page (for the nonce it embeds), then one call that returns every store as JSON."""

from __future__ import annotations

import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

PAGE = "https://www.7eleven.com.my/store-locator/"
AJAX = "https://www.7eleven.com.my/wp-admin/admin-ajax.php"


def parse(stores: list[dict], brand: BrandConfig) -> list[RawOutlet]:
    out = []
    for s in stores:
        if s.get("country") != "Malaysia" or not clean(s.get("title")):
            continue
        try:
            lat, lng = float(s["lat"]), float(s["lng"])
        except (KeyError, TypeError, ValueError):
            lat = lng = None
        city = clean(s.get("city"))
        postcode = clean(s.get("postal_code"))
        address = ", ".join(
            p
            for p in (
                clean(s.get("street")),
                clean(f"{postcode or ''} {city or ''}"),
                clean(s.get("state")),
            )
            if p
        )
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=s["id"],
                name=clean(s["title"]),
                address=address or None,
                postcode=postcode,
                city=city,
                lat=lat,
                lng=lng,
                source_url=PAGE,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    page = ctx.client.get(PAGE).text
    nonce = re.search(r'ASL_REMOTE\s*=\s*\{[^}]*"nonce":"(\w+)"', page)
    if not nonce:
        raise ValueError("7-Eleven locator page has no ASL_REMOTE nonce; the page changed")
    resp = ctx.client.get(
        AJAX,
        params={"action": "asl_load_stores", "nonce": nonce.group(1), "load_all": 1, "layout": 1},
        headers={"X-Requested-With": "XMLHttpRequest"},
    )
    return parse(resp.json(), brand)
