"""Parsers for the batch 3 locators (#46), run on small hand-made pages shaped like the real ones."""

import json

from conftest import make_brand

from franchise_pipeline.fetchers import (
    asterspring,
    cambridge_english,
    coolblog,
    i_love_yoo,
    mail_boxes_etc,
    ms_read,
    vincci,
)

B = make_brand("x-brand")


def test_coolblog_reads_embedded_json():
    data = [{"id": "A-1", "name": "TAMAN DAYA", "address": "Lot 1, 81100 Johor", "lat": 1.5, "lng": 103.7},
            {"id": "", "name": "x"}]  # fmt: skip
    page = f'<script type="application/json" data-cb-data>{json.dumps(data)}</script>'
    [r] = coolblog.parse(page, B)
    assert (r.source_ref, r.name, r.lat) == ("A-1", "Coolblog TAMAN DAYA", 1.5)
    assert coolblog.parse("<p></p>", B) == []


def test_asterspring_keeps_malaysia_and_no_phone():
    base = {
        "address": "Lot 1, KL",
        "postcode": 47800,
        "phone": "019-3830087",
        "latitude": 3.1,
        "longitude": 101.6,
    }
    data = [{**base, "store_id": 1, "title": "1 Utama", "country": "MY"},
            {**base, "store_id": 2, "title": "Orchard", "country": "SG"}]  # fmt: skip
    [r] = asterspring.parse(f"var locations = {json.dumps(data)[:-1]},];", B)
    assert (r.source_ref, r.name, r.postcode) == ("1", "AsterSpring 1 Utama", "47800")
    assert "3830087" not in r.model_dump_json()


def test_vincci_keeps_only_vincci_cards_in_malaysian_states():
    def card(i, badge, address):
        return (f'<li class="psf__card" data-id="{i}" data-lat="1.48" data-lng="103.6">'
                f'<p class="psf__badge psf__badge--{badge}">B</p><h2 class="psf__name">Store {i}</h2>'
                f'<p class="psf__addr">{address}</p><a href="tel:072328355">07</a></li>')  # fmt: skip

    page = (card(1, "vincci", "Lot 1, 81200 Johor Bahru, Johor") + card(2, "bo", "Lot 2, Johor")
            + card(3, "va", "10230 Bangkok, Bangkok") + card(4, "va", "Mall, Petaling Jaya, Selangor."))  # fmt: skip
    rows = vincci.parse(page, B)
    assert [(r.source_ref, r.lat) for r in rows] == [("1", 1.48), ("4", 1.48)]


def test_mail_boxes_etc_pages_until_nothing_new():
    card = """<a href="https://www.mbe.com.my/store_details/selangor/{s}" class="store_card hvr-float">
    <img alt="x"><div><h3>{s}</h3> <p> Lot 1, 43300 Selangor.</p></div></a>"""
    pages = [card.format(s="amerin") + card.format(s="ara"), card.format(s="ara")]

    class Client:
        def get(self, url):
            number = int(url.rsplit("=", 1)[1])
            return type("R", (), {"text": pages[number - 1]})

    rows = mail_boxes_etc.fetch(B, type("C", (), {"client": Client()}))
    assert [r.source_ref for r in rows] == ["selangor/amerin", "selangor/ara"]
    assert rows[0].address == "Lot 1, 43300 Selangor."


def test_i_love_yoo_skips_commented_out_outlets():
    page = """<h4>AEON A</h4><p>LOT 57,<br />43200 SELANGOR.</p>
    <!--<h4>OLD</h4><p>closed</p>-->"""
    [r] = i_love_yoo.parse(page, B)
    assert (r.name, r.address) == ("I Love Yoo AEON A", "LOT 57, 43200 SELANGOR.")


def test_cambridge_reads_coordinates_and_no_contacts():
    page = """<div class="centre-list p-4 border-bottom" data-state="kl" data-lat="3.07" data-lng="101.73">
    <h4>Alam Damai</h4><p class="address mb-0">No. 21-2, 56000 Cheras</p><p>012-3700035</p></div>"""
    [r] = cambridge_english.parse(page, B)
    assert (r.source_ref, r.lat, r.lng) == ("alam-damai", 3.07, 101.73)
    assert "3700035" not in r.model_dump_json()


def test_ms_read_cuts_off_phone_numbers():
    page = """<details><summary>
    MS. READ MELAWATI MALL <span></span></summary><div><p>GF-09, Ground Floor | Tel: +603 2858 6506</p>
    </div></details>"""
    [r] = ms_read.parse(page, B)
    assert (r.name, r.address) == ("Ms. Read Melawati Mall", "GF-09, Ground Floor, Melawati Mall")
    assert "2858" not in r.model_dump_json()
