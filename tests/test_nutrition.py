import pytest

from cropwise.nutrition import per_hectare

FOOD = dict(is_food="yes", edible_fraction=1.0, energy_kcal_100g=100, protein_g_100g=10, iron_mg_100g=4, zinc_mg_100g=2)


def test_per_hectare_maths():
    n = per_hectare(FOOD, 2)
    # 2 t = 20,000 portions of 100 g
    assert n.kcal_ha == pytest.approx(2_000_000)      # 100 kcal x 20,000
    assert n.protein_kg_ha == pytest.approx(200)      # 10 g x 20,000 = 200,000 g
    assert n.iron_g_ha == pytest.approx(80)           # 4 mg x 20,000 = 80,000 mg
    assert n.zinc_g_ha == pytest.approx(40)
    assert n.non_food is False


def test_edible_fraction_applied():
    assert per_hectare({**FOOD, "edible_fraction": 0.5}, 2).kcal_ha == pytest.approx(1_000_000)


def test_non_food():
    n = per_hectare({**FOOD, "is_food": "no"}, 2)
    assert n.non_food and n.kcal_ha is None


def test_missing_stays_none_never_zero():
    assert per_hectare({**FOOD, "edible_fraction": None}, 2).kcal_ha is None
    n = per_hectare({**FOOD, "zinc_mg_100g": None}, 2)
    assert n.zinc_g_ha is None and n.kcal_ha == pytest.approx(2_000_000)
