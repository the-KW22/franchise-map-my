"""Eye Level Malaysia: the centre finder page posts to `getCenterList.do`, which returns every
Malaysian centre as JSON (name, address, coordinates). The request carries a fixed point in Kuala
Lumpur only because the endpoint sorts by distance; it is not anyone's location. The response also
holds a teacher's name, email and phone, so only the fields below are ever read."""

from __future__ import annotations

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

URL = "https://www.myeyelevel.com/Malaysia/getCenterList.do"
FORM = {"centerLati": "3.139", "centerLongi": "101.687", "surDistance": "", "listSort": "A"}
PAGE = "https://www.myeyelevel.com/Malaysia/find-a-center.do"


def _num(v: object) -> float | None:
    try:
        return float(v) if v not in (None, "") else None
    except (TypeError, ValueError):
        return None


def parse(data: list[dict], brand: BrandConfig) -> list[RawOutlet]:
    out = []
    for c in data:
        name = clean(c.get("centerName"))
        if not name or c.get("centerNo") is None:
            continue
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=str(c["centerNo"]),
                name=f"Eye Level {name}",
                address=clean(c.get("address")),
                lat=_num(c.get("locLati")),
                lng=_num(c.get("locLongi")),
                source_url=PAGE,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.post(URL, data=FORM).json(), brand)
