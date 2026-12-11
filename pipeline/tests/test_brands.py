import pytest
from pydantic import ValidationError

from franchise_pipeline.brands import BrandConfig, load_brands
from franchise_pipeline.config import REPO_ROOT


def test_real_brands_file_is_valid():
    brands = load_brands(REPO_ROOT / "data" / "brands.yaml")
    assert len(brands) == 10
    assert len({b.id for b in brands}) == 10


def base(**kw):
    d = dict(
        id="x",
        name="X",
        category="c",
        origin="local",
        franchise_model="unit_franchise",
        outlet_source="atp:x_my",
        sources=["https://example.com"],
    )
    return {**d, **kw}


def test_cost_needs_source_and_date():
    with pytest.raises(ValidationError):
        BrandConfig(**base(royalty_pct=4))
    BrandConfig(**base(royalty_pct=4, cost_source_url="https://e.com", cost_as_of="2026-01-01"))


@pytest.mark.parametrize("bad", ["nonsense", "osm:123", "ftp:x"])
def test_bad_outlet_source(bad):
    with pytest.raises(ValidationError):
        BrandConfig(**base(outlet_source=bad))


def test_unknown_field_rejected():
    with pytest.raises(ValidationError):
        BrandConfig(**base(logo_url="x"))
