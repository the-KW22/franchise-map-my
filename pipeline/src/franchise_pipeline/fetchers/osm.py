"""OpenStreetMap via Overpass, by `brand:wikidata`. ODbL: the site must credit OpenStreetMap contributors.
Tries each mirror in turn because the public servers are often overloaded."""

from __future__ import annotations

import httpx

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

MIRRORS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]


def query(qid: str) -> str:
    return (
        '[out:json][timeout:120];area["ISO3166-1"="MY"][admin_level=2]->.my;'
        f'nwr["brand:wikidata"="{qid}"](area.my);out center tags;'
    )


def parse(data: dict, brand: BrandConfig) -> list[RawOutlet]:
    out = []
    for el in data.get("elements", []):
        tags = el.get("tags", {})
        lat = el.get("lat") or el.get("center", {}).get("lat")
        lng = el.get("lon") or el.get("center", {}).get("lon")
        if lat is None or lng is None:
            continue
        street = clean(
            " ".join(filter(None, [tags.get("addr:housenumber"), tags.get("addr:street")]))
        )
        address = clean(tags.get("addr:full")) or ", ".join(
            p for p in (street, clean(tags.get("addr:suburb")), clean(tags.get("addr:city"))) if p
        )
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="osm",
                source_ref=f"{el['type']}/{el['id']}",
                name=clean(tags.get("name") or tags.get("brand")) or brand.name,
                address=address or None,
                postcode=clean(tags.get("addr:postcode")),
                city=clean(tags.get("addr:city")),
                lat=lat,
                lng=lng,
                source_url=f"https://www.openstreetmap.org/{el['type']}/{el['id']}",
            )
        )
    return out


def fetch(
    brand: BrandConfig, ctx: FetchContext, mirrors: list[str] | None = None
) -> list[RawOutlet]:
    last: Exception | None = None
    for url in mirrors or MIRRORS:
        try:
            resp = ctx.client.post(url, data={"data": query(brand.source_arg)}, timeout=180)
            return parse(resp.json(), brand)
        except (httpx.HTTPError, ValueError) as e:
            last = e
    raise RuntimeError(f"every Overpass mirror failed for {brand.id}") from last
