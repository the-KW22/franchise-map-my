import pytest
from pydantic import ValidationError

from franchise_pipeline.brands import BrandConfig, load_brands
from franchise_pipeline.config import REPO_ROOT


def test_real_brands_file_is_valid():
    brands = load_brands(REPO_ROOT / "data" / "brands.yaml")
    assert len(brands) == 20
    assert len({b.id for b in brands}) == 20


def base(**kw):
    d = dict(
        id="x",
        name="X",
        category="c",
        description="d",
        origin="local",
        franchise_model="unit_franchise",
        outlet_source="atp:x_my",
        sources=["https://example.com"],
    )
    return {**d, **kw}


FULL_SOURCE = dict(
    cost_source_url="https://e.com",
    cost_as_of="2026-01-01",
    cost_source_type="official",
    cost_quoted_text="Royalty 4% of Gross Sales",
)


def test_cost_needs_full_provenance():
    with pytest.raises(ValidationError):
        BrandConfig(**base(royalty_pct=4))
    for missing in FULL_SOURCE:
        partial = {k: v for k, v in FULL_SOURCE.items() if k != missing}
        with pytest.raises(ValidationError):
            BrandConfig(**base(royalty_pct=4, **partial))
    BrandConfig(**base(royalty_pct=4, **FULL_SOURCE))


def test_source_without_cost_rejected():
    with pytest.raises(ValidationError):
        BrandConfig(**base(**FULL_SOURCE))


def test_bad_source_type_rejected():
    with pytest.raises(ValidationError):
        BrandConfig(**base(royalty_pct=4, **{**FULL_SOURCE, "cost_source_type": "rumour"}))


@pytest.mark.parametrize("bad", ["nonsense", "osm:123", "ftp:x"])
def test_bad_outlet_source(bad):
    with pytest.raises(ValidationError):
        BrandConfig(**base(outlet_source=bad))


def test_unknown_field_rejected():
    with pytest.raises(ValidationError):
        BrandConfig(**base(logo_url="x"))
