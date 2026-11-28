import pytest

from cropwise.gate import gate
from tests.conftest import site


def run(ds, **kw):
    kept, dropped = gate(site(**kw), ds.crops)
    return {c["crop_id"]: cav for c, cav in kept}, {d.crop_id: d for d in dropped}


def test_saline_site(ds):
    kept, dropped = run(ds)                         # saline, ECe 6-10, any season/water
    assert set(kept) == {"hardy_b", "grain_a", "thirsty_b"}
    assert dropped["sodic_c"].reason == "wrong_soil_type"
    assert dropped["mystery_d"].reason == "insufficient_data" and "grade D" in dropped["mystery_d"].detail
    assert dropped["noprice_b"].reason == "insufficient_data" and "price_p10_rs_t" in dropped["noprice_b"].detail


def test_sodic_site_drops_saline_only(ds):
    kept, dropped = run(ds, soil_type="sodic", ece_low_dsm=1, ece_high_dsm=3)
    assert set(kept) == {"grain_a", "sodic_c", "thirsty_b"}
    assert dropped["hardy_b"].reason == "wrong_soil_type"


def test_unknown_soil_keeps_all_with_caveat(ds):
    kept, _ = run(ds, soil_type="unknown")
    assert {"hardy_b", "grain_a", "sodic_c", "thirsty_b"} <= set(kept)
    assert any("Soil type not known" in c for c in kept["sodic_c"])


def test_above_tolerance(ds):
    kept, dropped = run(ds, ece_low_dsm=13, ece_high_dsm=14)   # grain max 12, thirsty max 10
    assert dropped["grain_a"].reason == dropped["thirsty_b"].reason == "above_tolerance"
    assert "hardy_b" in kept


def test_part_of_range_above_limit_is_a_caveat(ds):
    kept, _ = run(ds, ece_low_dsm=8, ece_high_dsm=11)          # thirsty max 10
    assert any("above this crop's limit" in c for c in kept["thirsty_b"])


@pytest.mark.parametrize("kw,crop", [(dict(ph=9.5), "grain_a"), (dict(esp_pct=40), "grain_a")])
def test_sodicity_limits(ds, kw, crop):
    _, dropped = run(ds, soil_type="unknown", **kw)
    assert dropped[crop].reason == "above_tolerance"


def test_season(ds):
    kept, dropped = run(ds, season="kharif")
    assert dropped["grain_a"].reason == "season"               # rabi only
    assert "thirsty_b" in kept                                 # perennial fits any season


def test_rain_only_drops_thirsty(ds):
    kept, dropped = run(ds, water_source="rain")
    assert dropped["thirsty_b"].reason == "water"
    assert "grain_a" in kept                                   # medium need is fine


def test_every_drop_has_reason_and_detail(ds):
    _, dropped = run(ds, soil_type="sodic", ece_low_dsm=1, ece_high_dsm=3, season="kharif", water_source="rain")
    assert all(d.reason and d.detail for d in dropped.values())


@pytest.mark.parametrize("kw", [dict(soil_type="clay"), dict(ece_low_dsm=5, ece_high_dsm=2), dict(ph=15),
                                dict(esp_pct=120), dict(water_source="river"), dict(season="winter")])
def test_site_input_validation(kw):
    with pytest.raises(ValueError):
        site(**kw)
