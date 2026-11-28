import pytest

from cropwise.ranking import PRESETS
from cropwise.recommend import recommend
from tests.conftest import site


def test_end_to_end_saline(ds):
    rec = recommend(site(), ds, n=5000)
    assert [r.crop_id for r in rec.ranked][0] == "hardy_b"           # highest profit, lowest risk, grade B
    assert {r.crop_id for r in rec.ranked} == {"hardy_b", "grain_a", "thirsty_b"}
    assert {d.crop_id: d.reason for d in rec.dropped} == {
        "sodic_c": "wrong_soil_type", "mystery_d": "insufficient_data", "noprice_b": "insufficient_data"}
    scores = [r.score for r in rec.ranked]
    assert scores == sorted(scores, reverse=True)
    assert [w.crop for w in rec.warnings] == ["Groundnut"]
    assert len(rec.limitations) == 5


def test_crop_result_fields(ds):
    grain = {r.crop_id: r for r in recommend(site(), ds, n=5000).ranked}["grain_a"]
    assert grain.rel_yield_low == pytest.approx(0.4)       # at 10 dS/m: 1 - 6 x 0.1
    assert grain.rel_yield_high == pytest.approx(0.8)      # at 6 dS/m:  1 - 2 x 0.1
    assert grain.nutrition.kcal_ha == pytest.approx(grain.sim.yield_p50_t_ha * 10_000 * 350)
    assert grain.source_ids == ("test_src",)
    assert sum(grain.score_parts.values()) == pytest.approx(grain.score)


def test_nutrition_preset_puts_food_crop_first(ds):
    assert recommend(site(), ds, PRESETS["nutrition"], n=5000).ranked[0].crop_id == "grain_a"


def test_deterministic(ds):
    a, b = recommend(site(), ds, n=5000), recommend(site(), ds, n=5000)
    assert [(r.crop_id, r.score) for r in a.ranked] == [(r.crop_id, r.score) for r in b.ranked]


def test_nothing_scorable_is_not_an_error(ds):
    rec = recommend(site(soil_type="sodic", ece_low_dsm=20, ece_high_dsm=25), ds, n=5000)
    assert rec.ranked == () and len(rec.dropped) == 6


def test_unknown_district(ds):
    with pytest.raises(ValueError, match="Unknown district"):
        recommend(site(district="Nowhere"), ds)
