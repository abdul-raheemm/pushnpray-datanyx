from pathlib import Path

import pytest

from cropwise.data import load_all
from cropwise.models import SiteInput

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def ds():
    """TEST ONLY data: 6 made-up crops, see tests/fixtures/."""
    return load_all(FIXTURES)


@pytest.fixture(scope="session")
def crops(ds):
    return {c["crop_id"]: c for c in ds.crops}


def site(**kw):
    base = dict(district="Alpha", soil_type="saline", ece_low_dsm=6, ece_high_dsm=10)
    base.update(kw)
    return SiteInput(**base)
