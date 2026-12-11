import io
import json
import re
import zipfile

import httpx
import respx
from conftest import make_brand

from franchise_pipeline.fetchers import atp

FEATURES = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "id": "a1",
            "properties": {
                "ref": "MY-1",
                "name": "Anytime Fitness",
                "branch": "Bangsar",
                "addr:street_address": "1 Jalan Satu",
                "addr:city": "KL",
                "addr:postcode": "59000",
                "addr:country": "MY",
                "phone": "+60 3 0000",
            },
            "geometry": {"type": "Point", "coordinates": [101.67, 3.13]},
        },
        {
            "type": "Feature",
            "id": "a2",
            "properties": {"ref": "AU-1", "name": "Anytime Fitness", "addr:country": "AU"},
            "geometry": {"type": "Point", "coordinates": [151.1, -33.8]},
        },
    ],
}


def build_zip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("output/other_spider.geojson", json.dumps({"features": []}))
        z.writestr("output/anytime_fitness.geojson", json.dumps(FEATURES))
    return buf.getvalue()


def range_handler(blob: bytes):
    def handler(request: httpx.Request) -> httpx.Response:
        m = re.fullmatch(r"bytes=(\d+)-(\d+)", request.headers["range"])
        start, end = int(m.group(1)), min(int(m.group(2)), len(blob) - 1)
        return httpx.Response(206, content=blob[start : end + 1])

    return handler


@respx.mock
def test_reads_one_spider_out_of_a_remote_zip(ctx):
    blob = build_zip()
    respx.get(atp.LATEST_URL).mock(
        return_value=httpx.Response(
            200,
            json={
                "run_id": "2026-12-05",
                "output_url": "https://cdn.example/output.zip",
                "size_bytes": len(blob),
            },
        )
    )
    zip_route = respx.get("https://cdn.example/output.zip").mock(side_effect=range_handler(blob))
    brand = make_brand("anytime-fitness", "atp:anytime_fitness", options={"country": "MY"})
    rows = atp.fetch(brand, ctx)
    assert len(rows) == 1
    r = rows[0]
    assert (r.source_ref, r.name, r.lat, r.lng) == ("MY-1", "Anytime Fitness Bangsar", 3.13, 101.67)
    assert r.source == "alltheplaces" and r.postcode == "59000"
    assert (
        zip_route.call_count == 3
    )  # directory tail, local header, file data: never the whole archive


@respx.mock
def test_second_brand_reuses_the_zip_index(ctx):
    blob = build_zip()
    latest = respx.get(atp.LATEST_URL).mock(
        return_value=httpx.Response(
            200,
            json={
                "run_id": "r",
                "output_url": "https://cdn.example/output.zip",
                "size_bytes": len(blob),
            },
        )
    )
    respx.get("https://cdn.example/output.zip").mock(side_effect=range_handler(blob))
    atp.fetch(make_brand("a", "atp:anytime_fitness", options={"country": "MY"}), ctx)
    atp.fetch(make_brand("b", "atp:other_spider"), ctx)
    assert latest.call_count == 1


@respx.mock
def test_unknown_spider_is_an_error(ctx):
    import pytest

    blob = build_zip()
    respx.get(atp.LATEST_URL).mock(
        return_value=httpx.Response(
            200,
            json={
                "run_id": "r",
                "output_url": "https://cdn.example/output.zip",
                "size_bytes": len(blob),
            },
        )
    )
    respx.get("https://cdn.example/output.zip").mock(side_effect=range_handler(blob))
    with pytest.raises(LookupError):
        atp.fetch(make_brand("z", "atp:nope"), ctx)
