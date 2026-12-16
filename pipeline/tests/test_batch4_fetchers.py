"""Parsers for the batch 4 locators (#47), run on small hand-made pages shaped like the real ones."""

import json

from conftest import make_brand

from franchise_pipeline.fetchers import (
    ayam_penyet_ap,
    celmonze,
    daily_fresh,
    daves_deli,
    kyros_kebab,
    laundrybar,
    manhattan_fish_market,
    natural_health_farm,
    nelsons,
    us_pizza,
)

B = make_brand("x-brand")


def test_daily_fresh():
    page = ('<a id="a" class="ct-link div-location" href="https://goo.gl/x"><h6><span>Kluang Mall</span></h6>'
            "<div><span>Lot 1, 86000 Kluang, Johor.</span></div></a>")  # fmt: skip
    [r] = daily_fresh.parse(page, B)
    assert (r.source_ref, r.name, r.address) == (
        "kluang-mall", "Daily Fresh Kluang Mall", "Lot 1, 86000 Kluang, Johor.")  # fmt: skip


def test_nelsons_skips_names_without_an_address():
    page = ("<p><strong>APU University</strong></p><p><b>Sogo KL</b><br />\n"
            '<span style="color: #c7c7c7;">Jalan TAR, 50100 Kuala Lumpur</span></p>')  # fmt: skip
    [r] = nelsons.parse(page, B)
    assert (r.name, r.address) == ("Nelson's Sogo KL", "Jalan TAR, 50100 Kuala Lumpur")


def test_kyros_kebab():
    page = ('<h3 class="elementor-image-box-title">KYROS KEBAB <br><span>@ Sogo</span></h3>'
            '<p class="elementor-image-box-description">Lot LG, <br>50100 Kuala Lumpur.</p>')  # fmt: skip
    [r] = kyros_kebab.parse(page, B)
    assert (r.name, r.address) == ("Kyros Kebab Sogo", "Lot LG, 50100 Kuala Lumpur.")


def test_us_pizza_reads_no_phone():
    page = ('<p><strong>US PIZZA AMPANG</strong><br />\n<span class="font-152325">375, 50450 Ampang 03-7887 7187</span><br />'
            '<strong><a href="tel:0342660028">03-4266 0028</a></strong></p>')  # fmt: skip
    [r] = us_pizza.parse(page, B)
    assert (r.source_ref, r.name, r.address) == ("ampang", "US Pizza AMPANG", "375, 50450 Ampang")


def test_natural_health_farm_keeps_only_its_own_outlets():
    page = ("<p><strong>NHF Aeon Tebrau, Johor</strong><br /> Lot S41, 81100 Johor Bahru</p>"
            "<p><strong>Doodoo Collection</strong><br />Shop 6, 76100 Melaka</p>"
            "<p><strong>NHF Brunei</strong><br />The Mall Gadong, BE3519, Brunei</p>")  # fmt: skip
    [r] = natural_health_farm.parse(page, B)
    assert r.name == "NHF Aeon Tebrau, Johor"


def test_ayam_penyet_ap_cuts_phone_numbers():
    page = ('<h3>Our Outlets</h3><p><a href="x"><b>Empire Mall <i></i></b></a><br />\nJalan SS 16/1,<br />\n'
            "47500 Subang Jaya,<br />\n03-80207499</p>"
            "<p><b>Gong Badak</b><br />21300 Terengganu. 09-6225011, 016-3859222</p></section>"
            "<p><b>Not an outlet</b><br />footer</p>")  # fmt: skip
    rows = ayam_penyet_ap.parse(page, B)
    assert [r.address for r in rows] == ["Jalan SS 16/1, 47500 Subang Jaya,", "21300 Terengganu."]


def test_celmonze_keeps_malaysia():
    def place(i, country):
        return {"id": i, "title": f"T{i}", "address": "A",
                "location": {"lat": "3.1", "lng": "101.6,", "country": country}}  # fmt: skip

    data = [place("1", "Malaysia"), place("2", None), place("3", "Singapore")]
    rows = celmonze.parse(f'x = {{"places":{json.dumps(data)},"other":1}}', B)
    assert [(r.source_ref, r.lat) for r in rows] == [("1", 3.1), ("2", 3.1)]


def test_manhattan_fish_market_uses_the_mall_name():
    page = json.dumps([{"id": 7, "title": {"rendered": "Sunway Putra Mall"}}])
    [r] = manhattan_fish_market.parse(page, B)
    assert (r.source_ref, r.address) == ("7", "Sunway Putra Mall")


def test_daves_deli_skips_head_office_and_closed_outlets():
    page = ("<head><p>x</p></head><p>LOCATE US</p><p>Dave's Deli HQ (Office)</p><p>Jalan 1A</p><p>Tel: 03-1</p>"
            "<p>Directions</p><p>Subang Parade (Closed for Renovation)</p><p>Lot G24C</p><p>Tel: 017-1</p>"
            "<p>View Menu</p><p>Directions</p><p>Atria</p><p>C26, Atria,</p><p>47400 Selangor</p><p>Tel: 017-2</p>")  # fmt: skip
    [r] = daves_deli.parse(page, B)
    assert (r.source_ref, r.name, r.address) == (
        "atria",
        "Dave's Deli Atria",
        "C26, Atria, 47400 Selangor",
    )


def test_laundrybar_reads_every_page_and_no_phone():
    def record(i):
        return {"id": i, "title": {"rendered": f"Shop {i}"}, "link": "https://x/",
                "acf": {"address": "31, Puchong", "phone_no": "012-3456789"}}  # fmt: skip

    class Client:
        def get(self, url):
            number = int(url.rsplit("=", 1)[1])
            body = json.dumps([record(number)])
            return type("R", (), {"text": body, "headers": {"x-wp-totalpages": "2"}})

    rows = laundrybar.fetch(B, type("C", (), {"client": Client()}))
    assert [(r.source_ref, r.name) for r in rows] == [
        ("1", "LaundryBar Shop 1"),
        ("2", "LaundryBar Shop 2"),
    ]
    assert "3456789" not in rows[0].model_dump_json()
