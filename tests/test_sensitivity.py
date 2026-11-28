import pytest

from cropwise.sensitivity import tornado
from tests.conftest import site

ONLY_PRICE_VARIES = dict(ece_threshold_dsm=4, ece_slope_pct_per_dsm=10, yield_low_t_ha=3, yield_high_t_ha=3,
                         price_p10_rs_t=20000, price_p90_rs_t=30000, cost_low_rs_ha=10000, cost_high_rs_ha=10000)


def test_only_varying_input_swings():
    swings = tornado(ONLY_PRICE_VARIES, site(ece_low_dsm=5, ece_high_dsm=5), n=2000)
    assert swings[0].input == "price" and swings[0].size > 0
    assert all(s.size == pytest.approx(0) for s in swings[1:])


def test_directions_and_order(crops):
    swings = {s.input: s for s in tornado(crops["hardy_b"], site(), n=5000)}
    assert swings["salinity"].p50_at_high < swings["salinity"].p50_at_low   # more salt, less profit
    assert swings["cost"].p50_at_high < swings["cost"].p50_at_low
    assert swings["price"].p50_at_high > swings["price"].p50_at_low
    sizes = [s.size for s in tornado(crops["hardy_b"], site(), n=5000)]
    assert sizes == sorted(sizes, reverse=True)
