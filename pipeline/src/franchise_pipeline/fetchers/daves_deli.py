"""Dave's Deli: the locate-us page is free text (name, address lines, "Tel:", links). The head office
and outlets marked closed are skipped; phone lines are never kept."""

from __future__ import annotations

import html
import re

from ..brands import BrandConfig
from ..models import RawOutlet
from . import FetchContext, clean, slugify

URL = "https://www.davesdeli.com.my/location"
HIDDEN = re.compile(r"<(script|style|head)\b.*?</\1>", re.S)
BLOCK_END = re.compile(r"</(?:p|div|h\d|li)>|<br[^>]*>")


def parse(page: str, brand: BrandConfig) -> list[RawOutlet]:
    visible = BLOCK_END.sub("\n", HIDDEN.sub(" ", page))
    visible = html.unescape(re.sub(r"<[^>]+>", "", visible)).replace("\u200b", "")
    lines = [line for raw in visible.split("\n") if (line := clean(raw))]
    out, entry = [], []
    for line in lines:
        if line.startswith("Tel:"):
            name, address = entry[0] if entry else "", clean(" ".join(entry[1:]))
            if address and "HQ" not in name and "closed" not in name.lower():
                out.append(
                    RawOutlet(
                        brand_id=brand.id,
                        source="locator",
                        source_ref=slugify(name),
                        name=f"Dave's Deli {name}",
                        address=address,
                        source_url=URL,
                    )
                )
            entry = []
        elif line in ("LOCATE US", "Directions", "View Menu"):
            entry = []
        else:
            entry.append(line)
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    return parse(ctx.client.get(URL).text, brand)
