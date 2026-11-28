import pytest

from cropwise.reclaim import compare
from tests.conftest import site


def fixed_crop(crop_id, thr, slope, yld, price, cost):
    """All inputs fixed, so every simulated season gives the same exact profit."""
    return dict(crop_id=crop_id, ece_threshold_dsm=thr, ece_slope_pct_per_dsm=slope, yield_low_t_ha=yld, yield_high_t_ha=yld,
                price_p10_rs_t=price, price_p90_rs_t=price, cost_low_rs_ha=cost, cost_high_rs_ha=cost)


USUAL = fixed_crop("usual", 4, 10, 3, 20000, 25000)


def test_saline_drainage_hand_case(ds):
    tolerant = fixed_crop("tolerant", 8, 5, 2, 50000, 30000)
    r = compare(site(ece_low_dsm=8, ece_high_dsm=8), USUAL, tolerant, ds.reclamation, n=500)
    # today: RY at 8 dS/m = 1 - 4 x 10% = 0.6 -> 1.8 t x 20,000 - 25,000 = 11,000
    # after drainage to 3-4 dS/m: RY 1 -> 3 t x 20,000 - 25,000 = 35,000  => gain 24,000 / yr
    # tolerant at 8 dS/m: RY 1 -> 2 t x 50,000 - 30,000 = 70,000        => switch gain 59,000 / yr
    assert r.status == "ok" and r.method == "drainage"
    assert r.reclaim_gain_rs_ha_yr == pytest.approx(24000) and r.switch_gain_rs_ha_yr == pytest.approx(59000)
    assert (r.cost_low_rs_ha, r.cost_high_rs_ha) == (60000, 80000)
    assert r.payback_years_low == pytest.approx(2 + 60000 / 24000)     # 4.5 years
    assert r.payback_years_high == pytest.approx(3 + 80000 / 24000)    # 6.33 years
    assert r.reclaim_net_low_rs_ha == pytest.approx(24000 * 7 - 80000)   # 88,000 over 10 years
    assert r.reclaim_net_high_rs_ha == pytest.approx(24000 * 8 - 60000)  # 132,000
    assert r.switch_net_rs_ha == pytest.approx(590000) and r.better == "switch"


def test_sodic_gypsum_hand_case(ds):
    tolerant = fixed_crop("tolerant", 6, 6, 2, 25000, 26000)
    r = compare(site(soil_type="sodic", ece_low_dsm=1, ece_high_dsm=1), USUAL, tolerant, ds.reclamation, n=500)
    # today: 3 t x 0.5 (unreclaimed sodic) = 1.5 t -> 30,000 - 25,000 = 5,000; after gypsum: 35,000 => gain 30,000
    # gypsum cost after 50% subsidy: 4 t x 2,000 x 0.5 = 4,000 to 6 t x 3,000 x 0.5 = 9,000
    # tolerant: 2 t x 25,000 - 26,000 = 24,000 => switch gain 19,000 => 190,000 over 10 years
    # reclaim over 10 years: 30,000 x 7 - 9,000 = 201,000 to 30,000 x 8 - 4,000 = 236,000 => reclaim wins
    assert r.method == "gypsum"
    assert (r.cost_low_rs_ha, r.cost_high_rs_ha) == pytest.approx((4000, 9000))
    assert r.reclaim_gain_rs_ha_yr == pytest.approx(30000) and r.switch_gain_rs_ha_yr == pytest.approx(19000)
    assert (r.reclaim_net_low_rs_ha, r.reclaim_net_high_rs_ha) == pytest.approx((201000, 236000))
    assert r.better == "reclaim"


def test_never_pays_back_when_no_gain(ds):
    hardy_usual = fixed_crop("usual", 20, 5, 3, 20000, 25000)       # already full yield at 8 dS/m
    r = compare(site(ece_low_dsm=8, ece_high_dsm=8), hardy_usual, USUAL, ds.reclamation, n=500)
    assert r.reclaim_gain_rs_ha_yr == pytest.approx(0)
    assert r.payback_years_low is None and r.payback_years_high is None


def test_missing_data_reported_not_raised(ds):
    no_price = {**USUAL, "price_p10_rs_t": None}
    r = compare(site(), no_price, USUAL, {}, n=500)
    assert r.status == "insufficient_data"
    assert "reclamation.csv: subsurface_drainage_cost" in r.missing and "usual crop usual: price_p10_rs_t" in r.missing
    assert r.better is None


@pytest.mark.parametrize("kw,args", [(dict(soil_type="unknown"), {}), ({}, dict(horizon_years=0))])
def test_bad_inputs(ds, kw, args):
    with pytest.raises(ValueError):
        compare(site(**kw), USUAL, USUAL, ds.reclamation, **args)
