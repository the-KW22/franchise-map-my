"""Bonia: the store-locator page loads a Stockist widget; this reads the same public JSON list
(name, address, coordinates). The `description`, `phone` and `email` fields name store managers and
give phone numbers, so they are never read. Only Malaysian entries are kept."""

from __future__ import annotations

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

URL = "https://stockist.co/api/v1/map_93g8xxpq/locations/all"


def _num(v: object) -> float | None:
    try:
        return float(v) if v not in (None, "") else None
    except (TypeError, ValueError):
        return None


def parse(data: list[dict], brand: BrandConfig) -> list[RawOutlet]:
    out = []
    for loc in data:
        if (
            clean(loc.get("country")) != "Malaysia"
            or not loc.get("id")
            or not clean(loc.get("name"))
        ):
            continue
        address = ", ".join(
            p for p in (clean(loc.get("address_line_1")), clean(loc.get("address_line_2"))) if p
        )
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=loc["id"],
                name=f"Bonia {clean(loc['name'])}",
                address=address or None,
                postcode=clean(loc.get("postal_code")),
                city=clean(loc.get("city")),
                lat=_num(loc.get("latitude")),
                lng=_num(loc.get("longitude")),
                source_url="https://www.bonia.com.my/pages/store-locator",
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).json(), brand)
