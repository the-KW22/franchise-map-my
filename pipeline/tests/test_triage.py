import csv

import pytest
import respx

from franchise_pipeline import triage
from franchise_pipeline.http import PoliteClient

HOME = """
<a href="/franchise">Franchise with us</a>
<a href="/our-outlets">Outlets</a>
<a href="mailto:a@b.c">Contact</a>
<a href="#top">Top</a>
<a href="/about">About</a>
<a href="/franchise">Franchise with us</a>
"""


def test_find_links_sorts_into_franchise_and_locator():
    franchise, locator = triage.find_links(HOME, "https://brand.my/")
    assert franchise == ["https://brand.my/franchise"]
    assert locator == ["https://brand.my/our-outlets"]


def test_atp_spiders_match_ignoring_punctuation_and_prefer_my():
    names = ["output/mcdonalds_us.geojson", "output/mcdonalds_my.geojson", "output/kfc_my.geojson"]
    assert triage.atp_spiders(names, "McDonald's") == ["mcdonalds_my", "mcdonalds_us"]
    assert triage.atp_spiders(names, "Pizza Hut") == []


def test_load_candidates_rejects_duplicates(tmp_path):
    f = tmp_path / "c.yaml"
    f.write_text("candidates:\n  - {id: a, name: A}\n  - {id: a, name: B}\n")
    with pytest.raises(ValueError, match="duplicate"):
        triage.load_candidates(f)


@pytest.fixture
def client():
    c = PoliteClient("t", None, min_interval=0, retries=0, sleep=lambda s: None)
    yield c
    c.close()


@respx.mock
def test_triage_candidate_collects_every_check(client):
    respx.get("https://brand.my/").respond(200, text=HOME)
    respx.get(triage.WIKIDATA_API).respond(
        200, json={"search": [{"id": "Q1", "label": "Brand", "description": "tea chain"}]}
    )
    respx.post("https://overpass-api.de/api/interpreter").respond(
        200, json={"elements": [{"type": "count", "tags": {"total": "42"}}]}
    )
    c = triage.Candidate(id="brand", name="Brand", website="https://brand.my/")
    row = triage.triage_candidate(c, client, ["output/brand_my.geojson"])
    assert row["franchise_links"] == "https://brand.my/franchise"
    assert row["wikidata_id"] == "Q1"
    assert row["osm_outlets"] == "42"
    assert row["atp_spiders"] == "brand_my"
    assert "check it" in row["notes"]


@respx.mock
def test_a_blocked_site_is_noted_not_worked_around(client):
    site = respx.get("https://brand.my/").respond(403)
    respx.get(triage.WIKIDATA_API).respond(200, json={"search": []})
    c = triage.Candidate(id="brand", name="Brand", website="https://brand.my/")
    row = triage.triage_candidate(c, client, None)
    assert site.call_count == 1
    assert "site: HTTPStatusError" in row["notes"]
    assert "atp: index not read" in row["notes"]
    assert row["osm_outlets"] == ""


@respx.mock
def test_without_a_website_the_other_checks_still_run(client):
    respx.get(triage.WIKIDATA_API).respond(200, json={"search": []})
    row = triage.triage_candidate(triage.Candidate(id="b", name="B"), client, [])
    assert "no website given" in row["notes"]


def test_write_csv_has_the_header_and_rows(tmp_path):
    row = dict.fromkeys(triage.COLUMNS, "x")
    triage.write_csv([row], tmp_path / "sub" / "t.csv")
    rows = list(csv.DictReader((tmp_path / "sub" / "t.csv").open(encoding="utf-8")))
    assert list(rows[0]) == triage.COLUMNS
