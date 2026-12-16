"""Vincci: Padini's store page lists every group store as a card. Only Vincci and Vincci
Accessories cards in a Malaysian state are kept (the page also has Thailand and Cambodia)."""

from __future__ import annotations

import html
import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean

URL = "https://corporate.padini.com/about-us/our-stores/"
STATES = (
    "Johor", "Kedah", "Kelantan", "Melaka", "Malacca", "Negeri Sembilan", "Pahang", "Penang",
    "Pulau Pinang", "Perak", "Perlis", "Sabah", "Sarawak", "Selangor", "Terengganu",
    "Kuala Lumpur", "Labuan", "Putrajaya",
)  # fmt: skip
VINCCI = re.compile(r'psf__badge--(?:vincci|va)"')


def _field(pattern: str, card: str) -> str | None:
    match = re.search(pattern, card, re.S)
    return clean(html.unescape(match.group(1))) if match else None


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    out = []
    for card in page.split('<li class="psf__card"')[1:]:
        ref = _field(r'data-id="(\d+)"', card)
        name = _field(r'class="psf__name">([^<]*)<', card)
        address = _field(r'class="psf__addr">([^<]*)<', card)
        if not (VINCCI.search(card) and ref and name and address):
            continue
        if not address.rstrip(" .").endswith(STATES):
            continue
        lat = _field(r'data-lat="(-?[\d.]+)"', card)
        lng = _field(r'data-lng="(-?[\d.]+)"', card)
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="locator",
                source_ref=ref,
                name=name,
                address=address,
                lat=float(lat) if lat else None,
                lng=float(lng) if lng else None,
                source_url=URL,
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
