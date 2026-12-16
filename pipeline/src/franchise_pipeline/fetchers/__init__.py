"""Fetchers: one function per source that returns RawOutlet rows. Registry resolves a brand's
`outlet_source` ("atp:<spider>", "locator:<module>", "osm:<Qid>", "csv:<file>") to a function."""

from __future__ import annotations

import html
import importlib
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from ..brands import BrandConfig
from ..http import PoliteClient
from ..models import RawOutlet


@dataclass
class FetchContext:
    client: PoliteClient
    manual_dir: Path
    # shared between brands in one run (e.g. the ATP zip index is read once)
    cache: dict = field(default_factory=dict)


Fetcher = Callable[[BrandConfig, FetchContext], list[RawOutlet]]


def clean(value: object) -> str | None:
    """Collapse whitespace; empty becomes None."""
    if value is None:
        return None
    text = re.sub(r"\s+", " ", str(value)).strip()
    return text or None


def text(fragment: str) -> str | None:
    """The visible text of an HTML fragment."""
    return clean(html.unescape(re.sub(r"<[^>]+>", " ", fragment)))


# A Malaysian phone number left at the end of an address.
TRAILING_PHONE = re.compile(r"[\s,]*\b0\d{1,2}[\s-]*\d{3}[\d\s,/-]*$")


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def get_fetcher(brand: BrandConfig) -> Fetcher:
    kind = brand.source_kind
    if kind == "atp":
        from . import atp

        return atp.fetch
    if kind == "osm":
        from . import osm

        return osm.fetch
    if kind == "csv":
        from . import manual_csv

        return manual_csv.fetch
    module = importlib.import_module(f"{__name__}.{brand.source_arg}")
    return module.fetch
