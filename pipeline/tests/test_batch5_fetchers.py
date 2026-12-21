"""Parsers for the batch 5 locators (#48), run on small hand-made pages shaped like the real ones."""

import json

from conftest import make_brand

from franchise_pipeline.fetchers import texas_chicken, wash_studio

B = make_brand("x-brand")


def test_wash_studio_reads_the_store_page_and_names_it_by_place():
    page = ('<script>var wpslMap_0 = {"shortCode":{"zoomLevel":12},"locations":[{"store":"Abu Bin Ali",'
            '"address":"17-GF, Jalan Murai 1,","address2":"Bukit Pelali","city":"Pengerang","state":"Johor",'
            '"zip":"81600","country":"Malaysia","lat":"1.401021","lng":"104.210233","id":2158}]}; //# x</script>')  # fmt: skip
    [r] = wash_studio.parse(page, B, "https://x/store/")
    assert (r.source_ref, r.name, r.postcode, r.lat) == (
        "2158",
        "Wash Studio Bukit Pelali",
        "81600",
        1.401021,
    )
    assert "Abu" not in r.model_dump_json()
    assert r.address == "17-GF, Jalan Murai 1, Bukit Pelali 81600 Pengerang Johor"
    assert wash_studio.parse("<p>no map</p>", B, "https://x/") == []


def test_wash_studio_fetch_visits_each_store_page():
    page = '"locations":[{"store":"S","address":"1 Jalan A","city":"Klang","zip":"41000","id":7}]}'

    class Client:
        def get(self, url):
            body = json.dumps([{"link": "https://x/s/"}]) if "wp-json" in url else page
            return type("R", (), {"text": body})

    [r] = wash_studio.fetch(B, type("C", (), {"client": Client()}))
    assert (r.source_ref, r.source_url) == ("7", "https://x/s/")


def test_texas_chicken_reads_name_and_address_and_drops_repeats():
    entry = ('<span class="uppercase ltr:font-texas">TEXAS CHICKEN SELAYANG</span><a href="https://g/" '
             'class="mt-2 flex gap-2 text-sm text-third capitalize"><svg a="b"></svg>'
             "168, jalan sg 1/3, 68100 selangor</a>")  # fmt: skip
    rows = texas_chicken.parse(entry + entry, B)
    assert [(r.name, r.address) for r in rows] == [
        ("Texas Chicken Selayang", "168, Jalan Sg 1/3, 68100 Selangor")
    ]
