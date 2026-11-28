"""Which crops can be scored for a site, and why the others are left out."""
from cropwise.models import Dropped

# A crop needs all of these to be simulated; otherwise it is shown as "insufficient data".
SCORING_FIELDS = ["ece_threshold_dsm", "ece_slope_pct_per_dsm", "yield_low_t_ha", "yield_high_t_ha",
                  "price_p10_rs_t", "price_p90_rs_t", "cost_low_rs_ha", "cost_high_rs_ha"]


def num(x):
    """12.0 -> '12', 12.5 -> '12.5' (matches how engine.js prints numbers)."""
    return f"{x:g}"


def seasons(crop):
    return {s.strip() for s in (crop["season"] or "").split(";") if s.strip()}


def _drop_reason(site, crop):
    """(reason, detail) if the crop is left out, else None. Rules run in this order."""
    soil = crop["soil_type"]
    if (site.soil_type == "sodic" and soil == "saline") or (site.soil_type == "saline" and soil == "sodic"):
        return "wrong_soil_type", f"Evidence is for {soil} soil only; this site is {site.soil_type}."
    missing = [f for f in SCORING_FIELDS if crop[f] is None]
    if crop["evidence_grade"] == "D" or missing:
        why = "grade D" if crop["evidence_grade"] == "D" else "missing " + ", ".join(missing)
        return "insufficient_data", f"Insufficient data ({why})."
    if crop["ece_max_dsm"] is not None and site.ece_low_dsm > crop["ece_max_dsm"]:
        return "above_tolerance", f"Salinity {num(site.ece_low_dsm)} dS/m is above this crop's limit of {num(crop['ece_max_dsm'])} dS/m."
    if site.ph is not None and crop["ph_max"] is not None and site.ph > crop["ph_max"]:
        return "above_tolerance", f"pH {num(site.ph)} is above this crop's limit of {num(crop['ph_max'])}."
    if site.esp_pct is not None and crop["esp_max"] is not None and site.esp_pct > crop["esp_max"]:
        return "above_tolerance", f"ESP {num(site.esp_pct)}% is above this crop's limit of {num(crop['esp_max'])}%."
    crop_seasons = seasons(crop)
    if site.season and crop_seasons and site.season not in crop_seasons and "perennial" not in crop_seasons:
        return "season", f"Grown in {', '.join(sorted(crop_seasons))}, not {site.season}."
    if site.water_source == "rain" and crop["water_need"] == "high":
        return "water", "Needs more water than rain alone gives."
    return None


def _caveats(site, crop):
    caveats = []
    if crop["ece_max_dsm"] is not None and site.ece_high_dsm > crop["ece_max_dsm"]:
        caveats.append(f"Part of your salinity range is above this crop's limit ({num(crop['ece_max_dsm'])} dS/m).")
    if site.soil_type == "unknown":
        caveats.append(f"Soil type not known: tolerance values are for {crop['soil_type']} soil.")
    if site.water_source == "well":
        caveats.append("Saline well water can add salt every season.")
    if site.approximate:
        caveats.append("Salinity was estimated from field signs, not a soil test.")
    return tuple(caveats)


def gate(site, crops):
    """Split crops into (kept, dropped). kept is a list of (crop, caveats) pairs."""
    kept, dropped = [], []
    for crop in crops:
        reason = _drop_reason(site, crop)
        if reason:
            dropped.append(Dropped(crop["crop_id"], *reason))
        else:
            kept.append((crop, _caveats(site, crop)))
    return kept, dropped
