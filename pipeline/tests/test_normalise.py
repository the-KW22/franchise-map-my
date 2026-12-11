from conftest import make_brand

from franchise_pipeline.geocode import Geocoder, MemoryCache, address_key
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


def test_geocoder_retries_without_the_lot_part_but_never_goes_town_level():
    seen = []

    def provider(q):
        seen.append(q)
        return (3.1, 101.6) if q.startswith("Jalan Satu") else None

    g = Geocoder(MemoryCache(), provider=provider, min_interval=0, sleep=lambda s: None)
    assert g.geocode("Lot 7A, Jalan Satu, Taman X, 50000 Kuala Lumpur") == (3.1, 101.6)
    assert seen == [
        "Lot 7A, Jalan Satu, Taman X, 50000 Kuala Lumpur, Malaysia",
        "Jalan Satu, Taman X, 50000 Kuala Lumpur, Malaysia",
    ]
    seen.clear()
    assert g.geocode("Lot 9, Jalan Dua, 50000 Kuala Lumpur") is None
    assert len(seen) == 2  # full, then without "Lot 9"; the town-only form is never tried
