"""Cleanpro: the locator posts to admin-ajax.php (action update_outlet_list) per state and returns
HTML fragments in batches. Name and address only (no coordinates). Batches are fetched until empty."""

from __future__ import annotations

import re
from urllib.parse import parse_qs, urlsplit

from bs4 import BeautifulSoup

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean, slugify

PAGE = "https://www.cleanpro.asia/locate-outlets/"
AJAX = "https://www.cleanpro.asia/wp-admin/admin-ajax.php"
MAX_BATCHES = 60  # per state, a safety stop


def state_slugs(page_html: str) -> list[str]:
    soup = BeautifulSoup(page_html, "html.parser")
    sel = soup.find("select", id="state-dropdown")
    return [o["value"] for o in sel.find_all("option") if o.get("value")] if sel else []


def parse_fragment(fragment: str, brand: BrandConfig) -> list[RawOutlet]:
    soup = BeautifulSoup(fragment, "html.parser")
    out = []
    for card in soup.select("div.column.one"):
        paras = card.find_all("p")
        if len(paras) < 2:
            continue
        name, address = clean(paras[0].get_text()), clean(paras[1].get_text())
        link = card.find("a", string=re.compile("About Outlet"))
        href = link["href"] if link else ""
        q = parse_qs(urlsplit(href).query)
        ref = (
            q["page_id"][0]
            if "page_id" in q
            else urlsplit(href).path.strip("/") or slugify(name or "")
        )
        if name:
            out.append(
                RawOutlet(
                    brand_id=brand.id,
                    source="locator",
                    source_ref=ref,
                    name=name,
                    address=address,
                    source_url=href or PAGE,
                )
            )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    states = state_slugs(ctx.client.get(PAGE).text)
    if not states:
        raise ValueError("Cleanpro locator page has no state list; the page changed")
    out: dict[str, RawOutlet] = {}
    for state in states:
        count = 0
        for _ in range(MAX_BATCHES):
            data = {"action": "update_outlet_list", "state": state, "outlet": "all"}
            if count:
                data["offset"] = count
            resp = ctx.client.post(AJAX, data=data, headers={"X-Requested-With": "XMLHttpRequest"})
            body = resp.json()
            batch = parse_fragment(body.get("data", ""), brand) if body.get("success") else []
            if not batch:
                break
            count += len(batch)
            for o in batch:
                out[o.source_ref] = o
    return list(out.values())
