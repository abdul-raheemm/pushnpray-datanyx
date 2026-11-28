import numpy as np
import pytest

from cropwise.yield_model import relative_yield


def test_full_yield_up_to_threshold():
    assert relative_yield(0, 8, 5) == 1.0
    assert relative_yield(8, 8, 5) == 1.0


def test_one_dsm_above_threshold_loses_slope():
    assert relative_yield(9, 8, 5) == pytest.approx(0.95)       # 1 - 1 x 5/100
    assert relative_yield(6, 3.2, 29) == pytest.approx(0.188)    # groundnut: 1 - 2.8 x 0.29


def test_never_below_zero():
    assert relative_yield(100, 3.2, 29) == 0.0


def test_works_on_arrays():
    out = relative_yield(np.array([2, 9, 30]), 8, 5)
    assert isinstance(out, np.ndarray)
    np.testing.assert_allclose(out, [1.0, 0.95, 0.0])


@pytest.mark.parametrize("ece,thr,slope", [(5, 8, -1), (5, -1, 5), (-1, 8, 5)])
def test_bad_inputs_rejected(ece, thr, slope):
    with pytest.raises(ValueError):
        relative_yield(ece, thr, slope)
