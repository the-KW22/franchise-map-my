"""Hand-edited outlet lists: data/manual/<file>.csv with columns
source_ref,name,address,postcode,city,lat,lng,source_url (lat/lng may be empty: they get geocoded)."""

from __future__ import annotations

import csv

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean


def load(path, brand: BrandConfig) -> list[RawOutlet]:
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return [
        RawOutlet(
            brand_id=brand.id,
            source="manual",
            source_ref=r["source_ref"],
            name=clean(r["name"]) or brand.name,
            address=clean(r.get("address")),
            postcode=clean(r.get("postcode")),
            city=clean(r.get("city")),
            lat=float(r["lat"]) if clean(r.get("lat")) else None,
            lng=float(r["lng"]) if clean(r.get("lng")) else None,
            source_url=clean(r.get("source_url")),
        )
        for r in rows
        if clean(r.get("source_ref"))
    ]


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return load(ctx.manual_dir / f"{brand.source_arg}.csv", brand)
