"""All the Places (CC0). Read the latest run's per-spider GeoJSON straight out of the 3 GB
output.zip with HTTP Range requests, so only the spiders we need are downloaded."""

from __future__ import annotations

import json
import struct
import zlib

from ..brands import BrandConfig
from ..http import PoliteClient
from ..models import RawOutlet
from . import FetchContext, clean

LATEST_URL = "https://data.alltheplaces.xyz/runs/latest.json"
TAIL_BYTES = 2_000_000  # the central directory of ~6,000 spiders is well under this


class RemoteZip:
    """Minimal read-only zip index over HTTP Range requests (deflate and stored entries)."""

    def __init__(self, client: PoliteClient, url: str, size: int) -> None:
        self.client, self.url, self.size = client, url, size
        self.entries = self._read_directory()

    def _read_directory(self) -> dict[str, tuple[int, int, int, int]]:
        start = max(0, self.size - TAIL_BYTES)
        tail = self.client.get_range(self.url, start, self.size - 1)
        eocd = tail.rfind(b"PK\x05\x06")
        if eocd < 0:
            raise ValueError("zip end-of-central-directory not found")
        total, cd_size, cd_off = struct.unpack("<HII", tail[eocd + 10 : eocd + 20])[0:3]
        if cd_off == 0xFFFFFFFF or total == 0xFFFF:  # zip64
            loc = tail.rfind(b"PK\x06\x07", 0, eocd)
            z64_off = struct.unpack("<Q", tail[loc + 8 : loc + 16])[0]
            rec = tail[z64_off - start : z64_off - start + 56]
            total, cd_size, cd_off = struct.unpack("<QQQ", rec[32:56])
        if cd_off >= start:
            cd = tail[cd_off - start : cd_off - start + cd_size]
        else:
            cd = self.client.get_range(self.url, cd_off, cd_off + cd_size - 1)
        return self._parse_directory(cd)

    @staticmethod
    def _parse_directory(cd: bytes) -> dict[str, tuple[int, int, int, int]]:
        entries, pos = {}, 0
        while pos + 46 <= len(cd) and cd[pos : pos + 4] == b"PK\x01\x02":
            (method, _t, _d, _crc, csize, usize, nlen, elen, clen) = struct.unpack(
                "<HHHIIIHHH", cd[pos + 10 : pos + 34]
            )
            offset = struct.unpack("<I", cd[pos + 42 : pos + 46])[0]
            name = cd[pos + 46 : pos + 46 + nlen].decode("utf-8", "replace")
            extra = cd[pos + 46 + nlen : pos + 46 + nlen + elen]
            if 0xFFFFFFFF in (csize, usize, offset):
                csize, usize, offset = _zip64_extra(extra, csize, usize, offset)
            entries[name] = (method, csize, usize, offset)
            pos += 46 + nlen + elen + clen
        return entries

    def find(self, suffix: str) -> str | None:
        return next((n for n in self.entries if n.endswith(suffix)), None)

    def read(self, name: str) -> bytes:
        method, csize, _usize, offset = self.entries[name]
        header = self.client.get_range(self.url, offset, offset + 29)
        nlen, elen = struct.unpack("<HH", header[26:30])
        start = offset + 30 + nlen + elen
        data = self.client.get_range(self.url, start, start + csize - 1) if csize else b""
        if method == 8:
            return zlib.decompress(data, -15)
        if method == 0:
            return data
        raise ValueError(f"unsupported zip method {method} for {name}")


def _zip64_extra(extra: bytes, csize: int, usize: int, offset: int) -> tuple[int, int, int]:
    pos = 0
    while pos + 4 <= len(extra):
        tag, size = struct.unpack("<HH", extra[pos : pos + 4])
        if tag == 1:
            vals = list(struct.unpack(f"<{size // 8}Q", extra[pos + 4 : pos + 4 + size]))
            if usize == 0xFFFFFFFF:
                usize = vals.pop(0)
            if csize == 0xFFFFFFFF:
                csize = vals.pop(0)
            if offset == 0xFFFFFFFF:
                offset = vals.pop(0)
        pos += 4 + size
    return csize, usize, offset


def _archive(ctx: FetchContext) -> RemoteZip:
    if "atp_zip" not in ctx.cache:
        latest = ctx.client.get(LATEST_URL).json()
        ctx.cache["atp_zip"] = RemoteZip(ctx.client, latest["output_url"], latest["size_bytes"])
        ctx.cache["atp_run"] = latest["run_id"]
    return ctx.cache["atp_zip"]


def parse_geojson(data: dict, brand: BrandConfig, run_id: str) -> list[RawOutlet]:
    country = brand.options.get("country")
    out: list[RawOutlet] = []
    for feat in data.get("features", []):
        p = feat.get("properties") or {}
        if country and p.get("addr:country") != country and p.get("country") != country:
            continue
        geom = feat.get("geometry") or {}
        coords = geom.get("coordinates") if geom.get("type") == "Point" else None
        ref = p.get("ref") or feat.get("id")
        name = clean(p.get("name") or p.get("brand") or brand.name)
        if not ref or not name:
            continue
        branch = clean(p.get("branch"))
        if branch and branch.lower() not in name.lower():
            name = f"{name} {branch}"
        out.append(
            RawOutlet(
                brand_id=brand.id,
                source="alltheplaces",
                source_ref=ref,
                name=name,
                address=clean(p.get("addr:full") or p.get("addr:street_address")),
                postcode=clean(p.get("addr:postcode")),
                city=clean(p.get("addr:city")),
                lat=coords[1] if coords else None,
                lng=coords[0] if coords else None,
                source_url=f"https://data.alltheplaces.xyz/runs/{run_id}",
            )
        )
    return out


def fetch(brand: BrandConfig, ctx: FetchContext) -> list[RawOutlet]:
    archive = _archive(ctx)
    name = archive.find(f"/{brand.source_arg}.geojson") or archive.find(
        f"{brand.source_arg}.geojson"
    )
    if not name:
        raise LookupError(f"spider {brand.source_arg!r} not in the latest All the Places run")
    data = json.loads(archive.read(name))
    ctx.client.note("RANGE", name, 206, json.dumps(data))
    return parse_geojson(data, brand, ctx.cache["atp_run"])
