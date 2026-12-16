"""Parsers for the batch 2 locators (#45), run on small hand-made pages shaped like the real ones."""

import json

from conftest import make_brand

from franchise_pipeline.fetchers import (
    big_apple,
    bonia,
    boost_juice,
    curves,
    dobiqueen,
    eye_level,
    oldtown,
    subway,
    sugarbun,
)

B = make_brand("x-brand")


def no_phone(rows):
    assert not any("012" in (r.address or "") or "Tel" in (r.address or "") for r in rows)


def test_oldtown_reads_cards_and_ignores_phone_and_hours():
    html = """<div class="item KUL"><div class="sloc">Taman Maluri 2</div>
    <div class="sadd">74, Jalan Jejaka 9, 55100 Kuala Lumpur</div>
    <div class="opnhrs">Mon - Sun : 7 am</div><div class="opnhrs"><span>Tel:</span> 011-2130 6529</div></div>
    <div class="item"><div class="sloc"></div></div>"""
    rows = oldtown.parse(html, B)
    assert [(r.name, r.address) for r in rows] == [
        ("Taman Maluri 2", "74, Jalan Jejaka 9, 55100 Kuala Lumpur")
    ]
    assert rows == oldtown.parse(html, B)  # refs are stable
    assert "011" not in rows[0].model_dump_json()


def test_sugarbun_skips_region_headings_and_phones():
    html = """<p><b>SARAWAK - Kuching Area</b></p>
    <p><b>SB ONE TJ</br></b>UNIT 1, 19 &amp; 20, </br>ONE TJ, 93350 KUCHING, SARAWAK</br></br>
    Tel:+60 82 573 332 </br><a href="https://maps.app.goo.gl/x">Google Map</a></p>
    <p><b>SB MATANG</br></b>LOT 9808, </br>93050 KUCHING</br></br>Tel: - na - </br></p>"""
    rows = sugarbun.parse(html, B)
    assert [r.name for r in rows] == ["SB ONE TJ", "SB MATANG"]
    assert rows[0].address == "UNIT 1, 19 & 20, ONE TJ, 93350 KUCHING, SARAWAK"
    assert "573" not in rows[0].model_dump_json()


def test_boost_juice_keeps_only_open_locations_and_reads_coordinates():
    def loc(i, status, ll):
        return {"id": i, "name": f"Boost Juice @ {i}", "address1": "Lot 1", "address2": "Jalan A",
                "city": "Johor Bahru", "latLong": ll, "gmbFkLocationStatus": status}  # fmt: skip

    data = {"props": {"pageProps": {"data": [
        loc("a", "OPEN", [1.5, 103.7]), loc("b", "OPEN", []), loc("c", "CLOSED_TEMPORARILY", [1, 2]),
    ]}}}  # fmt: skip
    html = f'<script id="__NEXT_DATA__" type="application/json">{json.dumps(data)}</script>'
    rows = boost_juice.parse(html, B)
    assert [(r.source_ref, r.lat, r.lng) for r in rows] == [("a", 1.5, 103.7), ("b", None, None)]
    assert rows[0].address == "Lot 1, Jalan A"


def test_subway_decodes_marker_data():
    marker = {"id": 2, "position": {"lat": "3.128", "lng": "101.678"}, "infoBox": {"content":
        '<h4>Subway UOA</h4><div class="infoboxcontent"><p>Jalan Bangsar 1, 59000</p><p>Mon 8am</p></div>'}}  # fmt: skip
    html = f'x "markerData":{json.dumps([marker])},"other":1 y'
    [r] = subway.parse(html, B)
    assert (r.source_ref, r.name, r.address, r.lat, r.lng) == (
        "2", "Subway UOA", "Jalan Bangsar 1, 59000", 3.128, 101.678,
    )  # fmt: skip


def test_big_apple_reads_store_cards():
    html = """<div class="stores-info selangor"><div class="et_pb_text_inner"><h4>168 Selayang</h4>
    <div class="stores-add"><p>Lot GK-03A,<br />168 Park Selayang Mall,<br />68100 Batu Caves</p>
    <p class="btn-more-stores"><a href="https://www.bigappledonuts.com/stores/malaysia/168-selayang/">VIEW MORE</a></p>
    </div></div></div>"""
    [r] = big_apple.parse(html, B)
    assert (r.source_ref, r.name) == ("168-selayang", "Big Apple 168 Selayang")
    assert r.address == "Lot GK-03A, 168 Park Selayang Mall, 68100 Batu Caves"


def test_bonia_keeps_malaysia_and_never_reads_contact_fields():
    base = {"name": "AEON", "address_line_1": "Lot G-38", "address_line_2": None, "city": "Klang",
            "postal_code": "41200", "phone": "03-1234", "email": "boutique.manager@example.com",
            "description": "Manager Ms. Yati 011-3671 7162"}  # fmt: skip
    data = [
        {**base, "id": "l1", "country": "Malaysia", "latitude": "3.0", "longitude": "101.4"},
        {**base, "id": "l2", "country": "Malaysia", "latitude": "", "longitude": None},
        {**base, "id": "l3", "country": "Indonesia", "latitude": "-6", "longitude": "106"},
    ]
    rows = bonia.parse(data, B)
    assert [(r.source_ref, r.lat) for r in rows] == [("l1", 3.0), ("l2", None)]
    dumped = " ".join(r.model_dump_json() for r in rows)
    assert "Yati" not in dumped and "example.com" not in dumped and "03-1234" not in dumped


def test_curves_reads_club_blocks_and_waze_coordinates():
    block = """<div class="wp-block-media-text__content"><h3>{name}</h3><table><tbody>
    <tr><td>Operation Hours<br>Mon</td></tr><tr><td><a href="tel:6036">+603-6</a></td></tr>
    <tr><td>{addr}</td></tr>
    <tr><td><a href="https://ul.waze.com/ul?place=x&amp;ll=3.19657800%2C101.61642020&amp;navigate=yes">Waze</a></td></tr>
    </tbody></table></div>"""
    hq = '<div class="wp-block-media-text__content"><h3>HQ Address</h3><p>G-01</p></div>'
    html = block.format(name="Setia Alam", addr="No. 46A, 40170 Shah Alam") + hq
    [r] = curves.parse(html, B)
    assert (r.name, r.address, r.lat, r.lng) == (
        "Curves Setia Alam", "No. 46A, 40170 Shah Alam", 3.196578, 101.6164202,
    )  # fmt: skip
    assert "603" not in r.model_dump_json()


def test_dobiqueen_index_and_outlet_page():
    index = """<a class="x-outlet-item-link" href="/outlets/section-9-shah-alam">Section 9</a>
    <a class="x-outlet-item-link" href="/outlets/section-9-shah-alam">Section 9</a>"""
    assert dobiqueen.parse_index(index) == ["https://www.dobiqueen.my/outlets/section-9-shah-alam"]
    page = """<h1 class="x-h1">Dobi in Section 9, Shah Alam</h1><div class="x-outlet-address-block">
    <div>22, Jalan Tengku Ampuan Zabedah</div><div>40200</div><div>Shah Alam</div></div>
    <a href="https://ul.waze.com/ul?place=x&amp;ll=3.0857649%2C101.5219382&amp;navigate=yes">Waze</a>"""
    r = dobiqueen.parse_outlet(page, "https://www.dobiqueen.my/outlets/section-9-shah-alam", B)
    assert (r.source_ref, r.name, r.address, r.lat) == (
        "section-9-shah-alam", "dobiQueen Section 9, Shah Alam",
        "22, Jalan Tengku Ampuan Zabedah, 40200, Shah Alam", 3.0857649,
    )  # fmt: skip
    assert dobiqueen.parse_outlet("<p>nothing</p>", "u", B) is None


def test_eye_level_reads_only_name_address_and_coordinates():
    data = [
        {"centerNo": 1456, "centerName": "16 Sierra, Puchong", "address": "No. 1-27, Puchong",
         "locLati": "2.97", "locLongi": "101.65", "email": "teacher@myeyelevel.com",
         "phone": "012-345 0603", "introduction": "Ms. Chang Pei Feng"},
        {"centerNo": None, "centerName": "x"},
    ]  # fmt: skip
    [r] = eye_level.parse(data, B)
    assert (r.source_ref, r.name, r.lat) == ("1456", "Eye Level 16 Sierra, Puchong", 2.97)
    dumped = r.model_dump_json()
    assert "Chang" not in dumped and "012" not in dumped and "teacher" not in dumped
