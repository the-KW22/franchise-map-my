import json

import httpx
import respx
from conftest import fixture_text, make_brand

from franchise_pipeline.fetchers import (
    cleanpro,
    focus_point,
    manual_csv,
    marrybrown,
    osm,
    q_dees,
    secret_recipe,
    seven_eleven,
    tealive,
)


@respx.mock
def test_secret_recipe_keeps_active_malaysian_rows_with_coordinates(ctx):
    route = respx.get(secret_recipe.URL).mock(
        return_value=httpx.Response(200, text=fixture_text("secret_recipe.json"))
    )
    rows = secret_recipe.fetch(make_brand("secret-recipe"), ctx)
    assert route.call_count == 1
    assert route.calls[0].request.headers["x-requested-with"] == "XMLHttpRequest"
    assert [r.source_ref for r in rows] == ["1", "2"]
    assert rows[0].name == "Secret Recipe Amanjaya Walk"
    assert rows[0].lat == 5.672855636019264 and rows[0].lng == 100.53029060198719
    assert rows[0].outlet_id == "secret-recipe:1"


@respx.mock
def test_marrybrown_joins_rest_list_with_page_addresses(ctx):
    respx.get(marrybrown.REST).mock(
        return_value=httpx.Response(
            200, text=fixture_text("marrybrown_rest.json"), headers={"X-WP-TotalPages": "1"}
        )
    )
    respx.get(marrybrown.PAGE).mock(
        return_value=httpx.Response(200, text=fixture_text("marrybrown_location.html"))
    )
    rows = marrybrown.fetch(make_brand("marrybrown"), ctx)
    by_ref = {r.source_ref: r for r in rows}
    assert len(rows) == 3  # the non-outlet loop item (id 111) is ignored
    assert by_ref["28598"].address.startswith("Lot 4561 (PM 633) & Lot 4566")
    assert by_ref["28600"].name == "Marrybrown KB Mall \u2013 Kota Bharu"  # entity decoded
    assert by_ref["28601"].address is None


@respx.mock
def test_tealive_reads_state_pages(ctx):
    respx.get("https://www.tealive.com.my/outlets/").mock(
        return_value=httpx.Response(200, text=fixture_text("tealive_index.html"))
    )
    page = respx.get(url__regex=r"https://www\.tealive\.com\.my/outlets/(perlis|kedah)/").mock(
        return_value=httpx.Response(200, text=fixture_text("tealive_perlis.html"))
    )
    assert tealive.state_paths(fixture_text("tealive_index.html")) == [
        "/outlets/perlis/",
        "/outlets/kedah/",
    ]
    rows = tealive.fetch(make_brand("tealive"), ctx)
    assert page.call_count == 2  # one request per state page
    assert [r.source_ref for r in rows[:2]] == ["perlis/arau", "perlis/c-mart-kangar"]
    assert (
        rows[1].address
        == "GF-K11, KANGAR JAYA MALL, Plot 20683, Mukim Seriab, 01000 Kangar, Perlis"
    )
    assert all(r.lat is None for r in rows)


@respx.mock
def test_q_dees_centre_page_gives_address_and_coordinates(ctx):
    rest = [
        {
            "id": 8875,
            "link": "https://www.q-dees.com/centre/q-dees-tapah/",
            "title": {"rendered": "Q-dees Tapah"},
        },
        {
            "id": 9000,
            "link": "https://www.q-dees.com/centre/gone/",
            "title": {"rendered": "Q-dees Gone"},
        },
    ]
    respx.get(q_dees.REST).mock(
        return_value=httpx.Response(200, json=rest, headers={"X-WP-TotalPages": "1"})
    )
    respx.get("https://www.q-dees.com/centre/q-dees-tapah/").mock(
        return_value=httpx.Response(200, text=fixture_text("q_dees_centre.html"))
    )
    respx.get("https://www.q-dees.com/centre/gone/").mock(return_value=httpx.Response(404))
    rows = q_dees.fetch(make_brand("q-dees"), ctx)
    assert len(rows) == 1  # the 404 centre is skipped
    r = rows[0]
    assert (r.lat, r.lng) == (3.105904, 101.598139)
    assert r.postcode == "35000" and r.city == "Tapah" and r.address.startswith("Lot No. 117-1A")


def test_focus_point_skips_brunei_and_stays_stable():
    brand = make_brand("focus-point")
    rows = focus_point.parse(fixture_text("focus_point.html"), brand)
    assert [r.name for r in rows] == ["Focus Point Kangar Jaya Mall", "Eyefont Sunway Pyramid"]
    assert rows[0].address.startswith("Lot G-16") and "tel" not in rows[0].address
    assert (
        rows[0].source_ref
        == focus_point.parse(fixture_text("focus_point.html"), brand)[0].source_ref
    )


@respx.mock
def test_cleanpro_pages_until_empty(ctx):
    respx.get(cleanpro.PAGE).mock(
        return_value=httpx.Response(200, text=fixture_text("cleanpro_page.html"))
    )
    ajax = respx.post(cleanpro.AJAX).mock(
        side_effect=lambda req: httpx.Response(
            200,
            text=fixture_text(
                "cleanpro_kedah_1.json"
                if b"state=kedah" in req.content and b"offset" not in req.content
                else "cleanpro_empty.json"
            ),
        )
    )
    rows = cleanpro.fetch(make_brand("cleanpro"), ctx)
    # johor: empty (1 call); kedah: batch of 2 then an empty one (2 calls)
    assert ajax.call_count == 3
    assert {r.source_ref for r in rows} == {"cleanpro-express-taman-jelutong", "1397"}
    assert rows[0].address == "69, Lorong Jelutong 2, Taman Jelutong, 09000 Kulim, Kedah"


@respx.mock
def test_seven_eleven_uses_nonce_and_filters_country(ctx):
    respx.get(seven_eleven.PAGE).mock(
        return_value=httpx.Response(200, text=fixture_text("seven_eleven_page.html"))
    )
    ajax = respx.get(seven_eleven.AJAX).mock(
        return_value=httpx.Response(200, text=fixture_text("seven_eleven_stores.json"))
    )
    rows = seven_eleven.fetch(make_brand("7-eleven"), ctx)
    assert ajax.calls[0].request.url.params["nonce"] == "9fe5e86ef2"
    assert [r.source_ref for r in rows] == ["966", "2068", "5001"]  # US store dropped
    assert rows[0].address.endswith("91000 Tawau, Sabah")
    assert rows[2].lat is None  # to be geocoded


@respx.mock
def test_osm_falls_back_to_next_mirror(ctx):
    respx.post("https://m1.example/api").mock(return_value=httpx.Response(504))
    respx.post("https://m2.example/api").mock(
        return_value=httpx.Response(200, text=fixture_text("osm.json"))
    )
    ctx.client.retries = 0
    brand = make_brand("mixue", "osm:Q107406476")
    rows = osm.fetch(brand, ctx, mirrors=["https://m1.example/api", "https://m2.example/api"])
    assert [r.source_ref for r in rows] == [
        "node/1",
        "way/2",
    ]  # relation without a position is dropped
    assert rows[0].address == "12 Jalan Bukit Bintang, Kuala Lumpur" and rows[0].postcode == "55100"
    assert rows[1].name == "Mixue" and rows[1].lat == 5.4


def test_osm_query_uses_wikidata_id():
    assert '"brand:wikidata"="Q107406476"' in osm.query("Q107406476")


def test_manual_csv(ctx):
    brand = make_brand("mixue", "csv:manual_sample")
    rows = manual_csv.fetch(brand, ctx)
    assert [r.source_ref for r in rows] == ["1", "2"]
    assert rows[0].lat == 4.5975 and rows[1].lat is None and rows[1].source == "manual"
    assert json.loads(rows[0].model_dump_json())["brand_id"] == "mixue"
