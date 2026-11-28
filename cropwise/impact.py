"""District-scale impact for the government planner."""
from cropwise.models import Impact


def district_impact(district, soil_type, adoption_pct, gain_rs_ha_yr, extra_t_ha=None, public_cost_rs_ha=0.0):
    """Scale a per-hectare result to a district.

    district is a row from Dataset.districts; soil_type picks its saline_ha or sodic_ha.
    gain_rs_ha_yr / extra_t_ha come from recommend() or reclaim.compare(); public_cost_rs_ha is the scheme cost.
    """
    if soil_type not in ("saline", "sodic"):
        raise ValueError(f"soil_type must be saline or sodic (got {soil_type!r}).")
    if not 0 <= adoption_pct <= 100:
        raise ValueError(f"adoption_pct must be 0-100 (got {adoption_pct}).")
    if public_cost_rs_ha < 0:
        raise ValueError(f"public_cost_rs_ha cannot be negative (got {public_cost_rs_ha}).")
    hectares = district[f"{soil_type}_ha"] * adoption_pct / 100
    return Impact(
        district=district["district_old_unit"], soil_type=soil_type, hectares=hectares,
        extra_income_rs_yr=hectares * gain_rs_ha_yr,
        extra_tonnes_yr=None if extra_t_ha is None else hectares * extra_t_ha,
        public_cost_rs=hectares * public_cost_rs_ha,
    )
