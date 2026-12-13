"""brands.yaml: the curated brand list, validated with pydantic."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

OutletSourceKind = Literal["atp", "locator", "osm", "csv"]
DB_SOURCE = {"atp": "alltheplaces", "locator": "locator", "osm": "osm", "csv": "manual"}


class BrandConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
    name: str
    category: str
    # a sentence or two in our own words (not copied from the brand's site)
    description: str = Field(min_length=1)
    origin: Literal["local", "international", "china"]
    franchise_model: Literal["unit_franchise", "master_franchise_only", "company_owned", "mixed"]
    accepting_franchisees: Literal["yes", "no", "unknown"] = "unknown"
    franchisor_company: str | None = None
    website: str | None = None
    franchise_url: str | None = None
    franchise_fee_min: float | None = Field(default=None, ge=0)
    franchise_fee_max: float | None = Field(default=None, ge=0)
    initial_capital_min: float | None = Field(default=None, ge=0)
    initial_capital_max: float | None = Field(default=None, ge=0)
    royalty_pct: float | None = Field(default=None, ge=0, le=100)
    cost_source_url: str | None = None
    cost_as_of: date | None = None
    cost_source_type: Literal["official", "media", "blog"] | None = None
    # a short snippet copied from the source as evidence for the figures above
    cost_quoted_text: str | None = None
    wikidata_id: str | None = Field(default=None, pattern=r"^Q[0-9]+$")
    # "atp:<spider>", "locator:<module>", "osm:<Qid>" or "csv:<file stem>"
    outlet_source: str
    # per-brand knobs for the fetcher, e.g. {country: MY}
    options: dict[str, Any] = Field(default_factory=dict)
    # where the facts above came from (kept in git, not in the database)
    sources: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def _check(self) -> BrandConfig:
        kind, _, arg = self.outlet_source.partition(":")
        if kind not in DB_SOURCE or not arg:
            raise ValueError(
                f"outlet_source must look like atp:<spider>, got {self.outlet_source!r}"
            )
        if kind == "osm" and not re.fullmatch(r"Q[0-9]+", arg):
            raise ValueError("osm source needs a Wikidata id, e.g. osm:Q107406476")
        for lo, hi in (
            (self.franchise_fee_min, self.franchise_fee_max),
            (self.initial_capital_min, self.initial_capital_max),
        ):
            if lo is not None and hi is not None and lo > hi:
                raise ValueError("a minimum cost is above its maximum")
        costs = [
            self.franchise_fee_min, self.franchise_fee_max, self.initial_capital_min,
            self.initial_capital_max, self.royalty_pct,
        ]  # fmt: skip
        has_costs = any(c is not None for c in costs)
        if has_costs and not (
            self.cost_source_url
            and self.cost_as_of
            and self.cost_source_type
            and self.cost_quoted_text
        ):
            raise ValueError(
                "a cost figure needs cost_source_url, cost_as_of, cost_source_type and "
                "cost_quoted_text"
            )
        if not has_costs and (self.cost_source_url or self.cost_quoted_text):
            raise ValueError("cost source fields are set but there is no cost figure")
        return self

    @property
    def source_kind(self) -> OutletSourceKind:
        return self.outlet_source.split(":", 1)[0]  # type: ignore[return-value]

    @property
    def source_arg(self) -> str:
        return self.outlet_source.split(":", 1)[1]

    @property
    def db_source(self) -> str:
        return DB_SOURCE[self.source_kind]


class BrandFile(BaseModel):
    brands: list[BrandConfig]

    @model_validator(mode="after")
    def _unique(self) -> BrandFile:
        ids = [b.id for b in self.brands]
        dupes = {i for i in ids if ids.count(i) > 1}
        if dupes:
            raise ValueError(f"duplicate brand ids: {sorted(dupes)}")
        return self


def load_brands(path: Path) -> list[BrandConfig]:
    return BrandFile.model_validate(yaml.safe_load(path.read_text(encoding="utf-8"))).brands


def select_brands(all_brands: list[BrandConfig], wanted: list[str] | None) -> list[BrandConfig]:
    if not wanted:
        return all_brands
    by_id = {b.id: b for b in all_brands}
    unknown = [w for w in wanted if w not in by_id]
    if unknown:
        raise ValueError(f"unknown brand(s): {', '.join(unknown)}")
    return [by_id[w] for w in wanted]
