"""Step 2: clean names and addresses, drop points outside Malaysia, geocode what has no coordinates."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .geocode import Geocoder, place_hint
from .models import CleanOutlet, RawOutlet

# Peninsular + East Malaysia, with a margin. Anything outside is a bad coordinate, not an outlet.
LAT_RANGE = (0.8, 7.6)
LNG_RANGE = (98.9, 119.6)


# The country, not a street named after it ("Jalan Brunei" is in Kuala Lumpur).
_NOT_MALAYSIA = re.compile(r"(?<!jalan )\bbrunei\b", re.I)


def in_malaysia(lat: float, lng: float) -> bool:
    return LAT_RANGE[0] <= lat <= LAT_RANGE[1] and LNG_RANGE[0] <= lng <= LNG_RANGE[1]


def clean_name(name: str) -> str:
    name = re.sub(r"\s+", " ", name).strip(" ,.;-")
    return name.title() if name.isupper() and len(name) > 3 else name


def clean_address(address: str | None) -> str | None:
    if not address:
        return None
    address = re.sub(r"\s+", " ", address)
    address = re.sub(r"\s+,", ",", address)
    address = re.sub(r",\s*,+", ",", address).strip(" ,;")
    address = address.rstrip(".")
    return address or None


def guess_postcode(address: str | None, postcode: str | None) -> str | None:
    if postcode and re.fullmatch(r"\d{5}", postcode.strip()):
        return postcode.strip()
    m = re.search(r"\b(\d{5})\b", address or "")
    return m.group(1) if m else None


@dataclass
class NormaliseResult:
    rows: list[CleanOutlet] = field(default_factory=list)
    outside_malaysia: int = 0
    geocoded: int = 0
    approximate: int = 0  # of the geocoded rows, how many are postcode-level pins
    geocode_failed: int = 0
    duplicates: int = 0

    @property
    def rejected(self) -> int:
        return self.outside_malaysia + self.geocode_failed + self.duplicates


def normalise(
    raws: list[RawOutlet], geocoder: Geocoder | None, source_priority: int = 100
) -> NormaliseResult:
    result = NormaliseResult()
    seen: set[str] = set()
    for raw in raws:
        if raw.outlet_id in seen:
            result.duplicates += 1
            continue
        seen.add(raw.outlet_id)
        address = clean_address(raw.address)
        lat, lng, geocoded, approximate = raw.lat, raw.lng, False, False
        if (
            lat is not None
            and lng is not None
            and not in_malaysia(lat, lng)
            and in_malaysia(lng, lat)
        ):
            lat, lng = lng, lat  # latitude and longitude swapped in the source
        if lat is not None and lng is not None:
            if not in_malaysia(lat, lng):
                result.outside_malaysia += 1
                continue
        elif address and _NOT_MALAYSIA.search(address):
            result.outside_malaysia += 1  # a Brunei address: never looked up
            continue
        else:
            hint = place_hint(raw.name, raw.brand_id)
            point = geocoder.geocode(address, hint) if geocoder and address else None
            if point is None or not in_malaysia(point.lat, point.lng):
                result.geocode_failed += 1
                continue
            lat, lng, geocoded, approximate = point.lat, point.lng, True, point.approximate
            result.geocoded += 1
            result.approximate += approximate
        result.rows.append(
            CleanOutlet(
                **{
                    **raw.model_dump(),
                    "name": clean_name(raw.name),
                    "address": address,
                    "postcode": guess_postcode(address, raw.postcode),
                    "lat": lat,
                    "lng": lng,
                    "geocoded": geocoded,
                    "approximate": approximate,
                    "source_priority": source_priority,
                }
            )
        )
    return result
