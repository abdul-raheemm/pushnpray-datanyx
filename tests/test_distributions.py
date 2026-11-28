import numpy as np
import pytest

from cropwise import distributions as d


def test_lognormal_returns_its_quantiles():
    dist = d.lognormal_from_quantiles(40_000, 60_000)
    assert dist.ppf(0.1) == pytest.approx(40_000, rel=0.01)
    assert dist.ppf(0.9) == pytest.approx(60_000, rel=0.01)
    assert dist.ppf(0.5) == pytest.approx((40_000 * 60_000) ** 0.5, rel=1e-9)  # median = geometric mean


def test_pert_bounds_and_peak():
    dist = d.pert(2.0, 2.5, 3.0)
    assert dist.ppf(0) == pytest.approx(2.0)
    assert dist.ppf(1) == pytest.approx(3.0)
    assert dist.pdf(2.5) > dist.pdf(2.3) and dist.pdf(2.5) > dist.pdf(2.7)


def test_equal_bounds_give_fixed_value():
    for dist in (d.lognormal_from_quantiles(5, 5), d.pert(3, 3, 3), d.uniform(7, 7)):
        assert np.all(d.quantile_table(dist) == dist.ppf(0.5))


@pytest.mark.parametrize("call", [
    lambda: d.lognormal_from_quantiles(0, 10),
    lambda: d.lognormal_from_quantiles(10, 5),
    lambda: d.pert(3, 1, 2),
    lambda: d.uniform(5, 1),
])
def test_bad_inputs_rejected(call):
    with pytest.raises(ValueError):
        call()


def test_table_shape_and_order():
    table = d.quantile_table(d.lognormal_from_quantiles(20_000, 30_000))
    assert table.shape == (101,)
    assert np.all(np.diff(table) >= 0)
    assert np.all(np.isfinite(table))


def test_sample_reads_table():
    table = np.arange(101, dtype=float)          # value == index
    assert d.sample(table, 0.5) == pytest.approx(50)    # 0.5 * 101 - 0.5 = 50
    assert d.sample(table, 0.0) == 0                     # clamped at the low end
    assert d.sample(table, 0.9999) == pytest.approx(100, abs=0.02)
    assert d.sample(table, (50.5 + 0.5) / 101) == pytest.approx(50.5)  # halfway between points
