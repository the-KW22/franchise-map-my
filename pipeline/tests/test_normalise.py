from conftest import make_brand

from franchise_pipeline.geocode import Geocoder, Located, MemoryCache, address_key, place_hint
from franchise_pipeline.models import RawOutlet
from franchise_pipeline.normalise import clean_address, clean_name, normalise


def raw(ref, lat=None, lng=None, name="Shop", address="1 Jalan Satu, 50000 Kuala Lumpur"):
    return RawOutlet(
        brand_id="b", source="locator", source_ref=ref, name=name, address=address, lat=lat, lng=lng
    )


def geocoder(points):
    calls = []

    def provider(q):
        calls.append(q)
        return points.get(q.removesuffix(", Malaysia"))

    return Geocoder(MemoryCache(), provider=provider, min_interval=0, sleep=lambda s: None), calls


def test_cleaning():
    assert clean_name("  TEALIVE   SUNWAY , ") == "Tealive Sunway"
    assert clean_name("7-Eleven KLCC") == "7-Eleven KLCC"
    assert clean_address(" Lot 1 ,  Jalan  2 ,, 50000 KL. ") == "Lot 1, Jalan 2, 50000 KL"
    assert clean_address("  ") is None


def test_rejects_points_outside_malaysia_and_fixes_swapped_coordinates():
    res = normalise(
        [
            raw("ok", 3.1, 101.6),
            raw("bkk", 13.7, 100.5),
            raw("zero", 0, 0),
            raw("swapped", 101.6, 3.1),
        ],
        None,
    )
    assert [r.source_ref for r in res.rows] == ["ok", "swapped"]
    assert res.outside_malaysia == 2
    swapped = res.rows[1]
    assert (swapped.lat, swapped.lng) == (3.1, 101.6)


def test_geocodes_missing_coordinates_and_counts_failures():
    g, calls = geocoder({"1 Jalan Satu, 50000 Kuala Lumpur": (3.14, 101.69)})
    res = normalise([raw("a"), raw("b", address="Unknown place"), raw("c", address=None)], g)
    assert [r.source_ref for r in res.rows] == ["a"]
    assert res.rows[0].geocoded and res.rows[0].postcode == "50000"
    assert (res.geocoded, res.geocode_failed) == (1, 2)
    assert len(calls) == 2  # no address, no lookup


def test_geocode_result_outside_malaysia_is_a_failure():
    g, _ = geocoder({"1 Jalan Satu, 50000 Kuala Lumpur": (51.5, -0.12)})
    res = normalise([raw("a")], g)
    assert res.rows == [] and res.geocode_failed == 1


def test_drops_repeated_outlet_ids():
    res = normalise([raw("a", 3.1, 101.6), raw("a", 3.2, 101.7)], None)
    assert len(res.rows) == 1 and res.duplicates == 1


def test_address_key_ignores_case_and_punctuation():
    assert address_key("1, Jalan  Satu.") == address_key("1 jalan satu")
    assert make_brand().id  # keep the shared helper imported


def make_geocoder(answers):
    seen = []

    def provider(q):
        seen.append(q)
        return answers.get(q)

    g = Geocoder(MemoryCache(), provider=provider, min_interval=0, sleep=lambda s: None)
    return g, seen


def test_geocoder_retries_without_the_lot_part():
    g, seen = make_geocoder({"Jalan Satu, Taman X, 50000 Kuala Lumpur, Malaysia": (3.1, 101.6)})
    assert g.geocode("Lot 7A, Jalan Satu, Taman X, 50000 Kuala Lumpur") == Located(
        3.1, 101.6, False
    )
    assert seen == [
        "Lot 7A, Jalan Satu, Taman X, 50000 Kuala Lumpur, Malaysia",
        "Jalan Satu, Taman X, 50000 Kuala Lumpur, Malaysia",
    ]


def test_geocoder_drops_unit_floor_and_lot_fragments_anywhere_in_the_address():
    address = (
        "Lot LG316D, Lower Ground Floor, 1 Utama, No 1, Lebuh Bandar Utama, Bandar Utama, "
        "47301 Petaling Jaya, Selangor"
    )
    g, seen = make_geocoder(
        {
            "1 Utama, Lebuh Bandar Utama, Bandar Utama, 47301 Petaling Jaya, Selangor, Malaysia": (
                3.15,
                101.6,
            )
        }
    )
    assert g.geocode(address) == Located(3.15, 101.6, False)  # street level, not approximate
    assert len(seen) < 6


def test_geocoder_falls_back_to_the_postcode_and_flags_it_approximate():
    address = "No 264, 265, 266 & 267, Tingkat 1, Jalan Bandar Senawang 15, 70450 Senawang, Negeri Sembilan"
    g, seen = make_geocoder({"70450 Senawang, Negeri Sembilan, Malaysia": (2.7, 101.97)})
    assert g.geocode(address) == Located(2.7, 101.97, True)
    assert seen[-1] == "70450 Senawang, Negeri Sembilan, Malaysia"
    assert "Jalan Bandar Senawang 15, 70450 Senawang, Negeri Sembilan, Malaysia" in seen  # cleaned


def test_geocoder_without_a_postcode_never_goes_coarser_than_the_street():
    g, seen = make_geocoder({})
    assert g.geocode("Lot 9, Jalan Dua, Kuala Lumpur") is None
    assert seen and all("Jalan Dua" in q for q in seen)


def test_a_shop_in_a_mall_falls_back_to_the_mall_flagged_approximate():
    address = (
        "Lot G-12, Ground Floor, Plaza Abdul Razak, Jalan Laksamana, Taman Maju, Bandar Baru, Johor"
    )
    g, seen = make_geocoder(
        {"Plaza Abdul Razak, Taman Maju, Bandar Baru, Johor, Malaysia": (1.5, 103.7)}
    )
    assert g.geocode(address) == Located(1.5, 103.7, True)


def test_a_street_address_falls_back_to_the_street_without_the_number():
    address = "Ground Floor, 3, Jalan Anggerik, Pusat Komersial, Taman Kulai Utama, Kulai"
    g, seen = make_geocoder({"Jalan Anggerik, Taman Kulai Utama, Kulai, Malaysia": (1.66, 103.6)})
    assert g.geocode(address) == Located(1.66, 103.6, True)


def test_a_postcode_is_never_mistaken_for_a_unit_fragment():
    g, seen = make_geocoder({})
    g.geocode("Lot 1, 43650, Bandar Baru Bangi")
    assert any("43650" in q for q in seen)


def test_normalise_counts_and_flags_approximate_rows():
    g, _ = make_geocoder({"50000 Kuala Lumpur, Malaysia": (3.14, 101.69)})
    res = normalise([raw("a", address="Lot 3, Aras 2, Menara X, 50000 Kuala Lumpur")], g)
    assert res.rows[0].approximate and res.rows[0].geocoded
    assert (res.geocoded, res.approximate) == (1, 1)


def test_a_lot_number_is_not_used_as_the_postcode():
    g, seen = make_geocoder({"48200 Serendah, Selangor, Malaysia": (3.4, 101.6)})
    assert g.geocode(
        "Petronas, Lot 10496, Bandar Bukit Beruntung, 48200 Serendah, Selangor"
    ) == Located(3.4, 101.6, True)
    assert seen[-1] == "48200 Serendah, Selangor, Malaysia"
    g, seen = make_geocoder({})
    g.geocode(
        "LG 05, Paragon Market Place, PTB 20126, Jalan Tampoi"
    )  # a lot number and no postcode
    assert not any(q.startswith("20126") for q in seen)


def test_repeated_address_parts_are_queried_once():
    g, seen = make_geocoder({})
    g.geocode(
        "Lot 5, Jalan Sultan, 26600 Pekan, Pahang, Lot 5, Jalan Sultan, 26600 Pekan, Pahang, Daruk Makmur"
    )
    assert all(q.lower().count("jalan sultan") <= 1 for q in seen)


def test_a_brunei_address_is_outside_malaysia_and_never_looked_up():
    g, seen = make_geocoder({})
    res = normalise(
        [raw("a", address="Unit G18, Plaza Abdul Razak, Bandar Seri Begawan, Brunei Darussalam")], g
    )
    assert (res.outside_malaysia, res.geocode_failed, len(res.rows)) == (1, 0, 0)
    assert seen == []


def test_jalan_brunei_is_a_street_in_malaysia():
    g, _ = make_geocoder({})
    res = normalise([raw("a", address="14G, Jalan Brunei, Off Jalan Pudu, 55100 Kuala Lumpur")], g)
    assert res.outside_malaysia == 0


def test_a_mall_is_found_by_its_name_alone_but_a_chain_branch_is_not():
    g, seen = make_geocoder({"Kluang Mall, Malaysia": (2.03, 103.3)})
    assert g.geocode("Ground Floor, Kluang Mall, Jalan Rambutan, Taman X, Kluang") == Located(
        2.03, 103.3, True
    )
    g, seen = make_geocoder({})
    g.geocode("Ground Floor, Petronas Sungai Buaya, Jalan Rambutan, Taman X, Kluang")
    assert "Petronas Sungai Buaya, Malaysia" not in seen


def test_place_hint_is_the_place_part_of_the_outlet_name():
    assert place_hint("Marrybrown Pekan Kapar DT", "marrybrown") == "Pekan Kapar"
    assert place_hint("Secret Recipe Kluang Mall", "secret-recipe") == "Kluang Mall"
    assert place_hint("Marrybrown DT", "marrybrown") is None


def test_the_outlet_name_places_a_bare_street_as_a_last_resort():
    g, seen = make_geocoder({"Jalan Besar, Pekan Kapar, Malaysia": (2.9, 103.1)})
    assert g.geocode("No.531, Jalan Besar", "Pekan Kapar") == Located(2.9, 103.1, True)
    g, seen = make_geocoder({})
    g.geocode("No.531, Jalan Besar")
    assert not any("Kapar" in q for q in seen)


def test_a_chain_name_hint_is_never_searched_alone():
    g, seen = make_geocoder({})
    g.geocode("No.9, Jalan Besar", "Petronas Seksyen 15")
    assert "Petronas Seksyen 15, Malaysia" not in seen
    assert "Jalan Besar, Petronas Seksyen 15, Malaysia" in seen
