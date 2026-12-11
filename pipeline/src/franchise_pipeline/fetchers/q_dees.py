"""Q-dees: centre list from the WordPress REST API, then one centre page each. The page's JSON-LD
(schema.org Preschool) carries the street address and coordinates. Phone/email in it are ignored."""

from __future__ import annotations

import html
import json

import httpx
from bs4 import BeautifulSoup

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

REST = "https://www.q-dees.com/wp-json/wp/v2/centre_list"


def parse_centre(page_html: str, post: dict, brand: BrandConfig) -> RawOutlet | None:
    soup = BeautifulSoup(page_html, "html.parser")
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(tag.string or "")
        except json.JSONDecodeError:
            continue
        for node in data.get("@graph", [data]) if isinstance(data, dict) else []:
            kinds = node.get("@type")
            kinds = kinds if isinstance(kinds, list) else [kinds]
            if "LocalBusiness" not in kinds and "Preschool" not in kinds:
                continue
            addr = node.get("address") or {}
            geo = node.get("geo") or {}
            try:
                lat, lng = float(str(geo["latitude"]).strip()), float(str(geo["longitude"]).strip())
            except (KeyError, ValueError):
                lat = lng = None
            return RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=post["id"],
                name=clean(html.unescape(post["title"]["rendered"])),
                address=clean(addr.get("streetAddress")),
                postcode=clean(addr.get("postalCode")),
                city=clean(addr.get("addressLocality")),
                lat=lat,
                lng=lng,
                source_url=post.get("link"),
            )
    return None


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    posts: list[dict] = []
    page, pages = 1, 1
    while page <= pages:
        resp = ctx.client.get(
            REST, params={"per_page": 100, "page": page, "_fields": "id,slug,link,title"}
        )
        pages = int(resp.headers.get("X-WP-TotalPages", 1))
        posts += resp.json()
        page += 1
    out = []
    for post in posts:
        try:
            outlet = parse_centre(ctx.client.get(post["link"]).text, post, brand)
        except httpx.HTTPStatusError:
            continue  # one missing centre page must not lose the other 260
        if outlet:
            out.append(outlet)
    return out
