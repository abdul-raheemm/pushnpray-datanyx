"""Nutrition per hectare from yield and per-100 g composition (IFCT 2017)."""
from cropwise.models import Nutrition
from cropwise.units import t_to_100g_units

# nutrition.csv column -> (Nutrition field, divisor to reach the reported unit)
NUTRIENTS = {
    "energy_kcal_100g": ("kcal_ha", 1),         # kcal
    "protein_g_100g": ("protein_kg_ha", 1000),  # g -> kg
    "iron_mg_100g": ("iron_g_ha", 1000),        # mg -> g
    "zinc_mg_100g": ("zinc_g_ha", 1000),        # mg -> g
}


def per_hectare(crop, yield_t_ha):
    """Nutrients in the edible harvest of one hectare. Missing data stays None, never 0."""
    if crop["is_food"] != "yes":
        return Nutrition(non_food=True)
    if crop["edible_fraction"] is None:
        return Nutrition(non_food=False)
    portions = t_to_100g_units(yield_t_ha) * crop["edible_fraction"]
    return Nutrition(non_food=False, **{
        field: None if crop[col] is None else crop[col] * portions / divisor
        for col, (field, divisor) in NUTRIENTS.items()
    })
