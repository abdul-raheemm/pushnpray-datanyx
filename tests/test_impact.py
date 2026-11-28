import pytest

from cropwise.impact import district_impact


def test_hand_case(ds):
    # Alpha has 1,000 saline ha; 25% adoption = 250 ha
    i = district_impact(ds.districts["Alpha"], "saline", 25, gain_rs_ha_yr=24000, extra_t_ha=1.2, public_cost_rs_ha=20000)
    assert i.hectares == 250
    assert i.extra_income_rs_yr == 6_000_000      # 250 x 24,000
    assert i.extra_tonnes_yr == pytest.approx(300)  # 250 x 1.2
    assert i.public_cost_rs == 5_000_000          # 250 x 20,000


def test_sodic_uses_sodic_hectares_and_zero_adoption(ds):
    assert district_impact(ds.districts["Alpha"], "sodic", 10, 1000).hectares == 50
    zero = district_impact(ds.districts["Alpha"], "sodic", 0, 1000)
    assert zero.hectares == zero.extra_income_rs_yr == zero.public_cost_rs == 0
    assert zero.extra_tonnes_yr is None


@pytest.mark.parametrize("args", [("loam", 10, 1), ("saline", 120, 1), ("saline", -1, 1)])
def test_bad_inputs(ds, args):
    with pytest.raises(ValueError):
        district_impact(ds.districts["Alpha"], *args)


def test_negative_public_cost(ds):
    with pytest.raises(ValueError):
        district_impact(ds.districts["Alpha"], "saline", 10, 1, public_cost_rs_ha=-5)
