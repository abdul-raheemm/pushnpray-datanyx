import time

import numpy as np
import pytest

from cropwise.economics import simulate

FIXED = dict(ece_threshold_dsm=4, ece_slope_pct_per_dsm=10, yield_low_t_ha=3, yield_high_t_ha=3,
             price_p10_rs_t=20000, price_p90_rs_t=20000, cost_low_rs_ha=25000, cost_high_rs_ha=25000)


def test_all_fixed_inputs_give_exact_profit():
    r = simulate(FIXED, 5, 5)
    # relative yield at 5 dS/m = 1 - (5 - 4) x 10% = 0.9 -> 3 x 0.9 = 2.7 t/ha
    # 2.7 t x Rs 20,000/t - Rs 25,000 = Rs 29,000/ha
    assert (r.p10_rs_ha, r.p50_rs_ha, r.p90_rs_ha) == pytest.approx((29000, 29000, 29000))
    assert r.prob_loss == 0 and r.yield_p50_t_ha == pytest.approx(2.7)


def test_near_zero_price_always_loses():
    assert simulate({**FIXED, "price_p10_rs_t": 1, "price_p90_rs_t": 1}, 5, 5).prob_loss == 1


def test_percentile_order_and_bounds(crops):
    r = simulate(crops["hardy_b"], 6, 10)
    assert r.p10_rs_ha <= r.p50_rs_ha <= r.p90_rs_ha
    assert 0 <= r.prob_loss <= 1
    assert r.draws.shape == (20_000,)


def test_seed_reproducible(crops):
    a, b = simulate(crops["grain_a"], 6, 10, seed=1), simulate(crops["grain_a"], 6, 10, seed=1)
    c = simulate(crops["grain_a"], 6, 10, seed=2)
    np.testing.assert_array_equal(a.draws, b.draws)
    assert not np.array_equal(a.draws, c.draws)


def test_more_salt_means_less_profit(crops):
    assert simulate(crops["grain_a"], 9, 11).p50_rs_ha < simulate(crops["grain_a"], 2, 4).p50_rs_ha


def test_fixed_u_holds_an_input(crops):
    low = simulate(crops["hardy_b"], 6, 10, fixed_u={"price": 0.1})
    high = simulate(crops["hardy_b"], 6, 10, fixed_u={"price": 0.9})
    assert low.p50_rs_ha < high.p50_rs_ha


def test_yield_factor_halves_harvest():
    assert simulate(FIXED, 5, 5, yield_factor=0.5).yield_p50_t_ha == pytest.approx(1.35)


def test_fast_enough(crops):
    start = time.perf_counter()
    simulate(crops["hardy_b"], 6, 10)
    assert time.perf_counter() - start < 1.0


@pytest.mark.parametrize("kw", [dict(n=10), dict(ece_low=5, ece_high=2), dict(yield_factor=1.5),
                                dict(fixed_u={"rain": 0.5}), dict(fixed_u={"price": 2})])
def test_bad_inputs_rejected(kw):
    args = dict(ece_low=5, ece_high=5) | kw
    with pytest.raises(ValueError):
        simulate(FIXED, **args)
