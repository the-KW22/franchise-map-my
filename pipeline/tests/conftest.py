from pathlib import Path

import pytest

from franchise_pipeline.brands import BrandConfig
from franchise_pipeline.fetchers import FetchContext
from franchise_pipeline.http import PoliteClient

FIX = Path(__file__).parent / "fixtures"


def fixture_text(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


def make_brand(brand_id: str = "x-brand", source: str = "locator:x", **kw) -> BrandConfig:
    data = dict(
        id=brand_id,
        name="X Brand",
        category="c",
        description="d",
        origin="local",
        franchise_model="unit_franchise",
        outlet_source=source,
        sources=["https://e.com"],
    )
    return BrandConfig(**{**data, **kw})


@pytest.fixture
def ctx(tmp_path):
    client = PoliteClient("t", tmp_path / "raw", min_interval=0, sleep=lambda s: None)
    client.begin_brand("x-brand")
    yield FetchContext(client=client, manual_dir=FIX)
    client.close()
