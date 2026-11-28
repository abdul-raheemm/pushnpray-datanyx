import pytest

from cropwise.sensitive import sensitive
from tests.conftest import site


def test_groundnut_warning(ds):
    w = sensitive(site(ece_low_dsm=4, ece_high_dsm=6), ds.fao)
    assert [x.crop for x in w] == ["Groundnut"]                 # rating-only row is skipped
    assert w[0].rel_yield_low == pytest.approx(0.188)           # 1 - (6 - 3.2) x 0.29
    assert w[0].rel_yield_high == pytest.approx(0.768)          # 1 - (4 - 3.2) x 0.29


def test_no_warning_when_salinity_is_low(ds):
    assert sensitive(site(ece_low_dsm=1, ece_high_dsm=3), ds.fao) == ()


def test_never_on_sodic(ds):
    assert sensitive(site(soil_type="sodic", ece_low_dsm=4, ece_high_dsm=6), ds.fao) == ()
