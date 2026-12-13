"""Data models shared by every pipeline step."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator

Source = Literal["alltheplaces", "locator", "osm", "manual"]


class RawOutlet(BaseModel):
    """One outlet as a source reports it, before cleaning. No phone numbers or personal names."""

    brand_id: str
    source: Source
    source_ref: str = Field(min_length=1)
    name: str
    address: str | None = None
    postcode: str | None = None
    city: str | None = None
    lat: float | None = None
    lng: float | None = None
    source_url: str | None = None

    @field_validator("source_ref", mode="before")
    @classmethod
    def _ref_to_str(cls, v: object) -> str:
        return str(v).strip()

    @property
    def outlet_id(self) -> str:
        return f"{self.brand_id}:{self.source_ref}"


class CleanOutlet(RawOutlet):
    """A normalised outlet. `lat` and `lng` are set; geocoded rows keep `geocoded = True`."""

    lat: float
    lng: float
    geocoded: bool = False
    # postcode-level pin from the geocoder fallback, not the outlet's own address
    approximate: bool = False
    source_priority: int = 100
