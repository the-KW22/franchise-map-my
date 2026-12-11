"""Secret Recipe: the outlet-locator JSON behind https://www.secretrecipe.com.my/restaurants-cafes.
One request; the feed also lists other countries, so keep Malaysia only."""

from __future__ import annotations

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

URL = "https://www.secretrecipe.com.my/our-outlets/getOutletLocation?outlet_id="
PAGE = "https://www.secretrecipe.com.my/restaurants-cafes"


def parse(data: dict, brand: BrandConfig) -> list[RawOutlet]:
    out = []
    for r in data.get("data", []):
        if r.get("country") != "Malaysia" or not r.get("is_active") or r.get("deleted_at"):
            continue
        if r.get("lat") is None or r.get("lng") is None or not clean(r.get("name")):
            continue
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=r["id"],
                name=f"Secret Recipe {clean(r['name']).title()}",
                address=clean(r.get("address")),
                lat=float(r["lat"]),
                lng=float(r["lng"]),
                source_url=PAGE,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    # The endpoint answers an empty body unless it sees a normal AJAX request.
    resp = ctx.client.get(
        URL, headers={"Accept": "application/json", "X-Requested-With": "XMLHttpRequest"}
    )
    return parse(resp.json(), brand)
