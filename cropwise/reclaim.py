"""Reclaim the land and keep the usual crop, or switch to a salt-tolerant crop?

Saline soil: subsurface drainage lowers salinity to target_ece_after_reclaim.
Sodic soil: gypsum restores full yield; before that the usual crop gets sodic_relative_yield_unreclaimed.
Both crops are simulated with the same seed, so differences come from the land, not the random draws.
"""
from cropwise.economics import simulate
from cropwise.gate import SCORING_FIELDS
from cropwise.models import ReclaimResult

NEEDS = {
    "drainage": ("subsurface_drainage_cost", "years_to_reclaim", "target_ece_after_reclaim"),
    "gypsum": ("gypsum_requirement", "gypsum_price", "gypsum_subsidy", "years_to_reclaim",
               "sodic_relative_yield_unreclaimed"),
}


def _missing(usual, tolerant, reclamation, method):
    missing = [f"reclamation.csv: {item}" for item in NEEDS[method]
               if item not in reclamation or reclamation[item]["value_low"] is None or reclamation[item]["value_high"] is None]
    for label, crop in (("usual crop", usual), ("tolerant crop", tolerant)):
        missing += [f"{label} {crop['crop_id']}: {f}" for f in SCORING_FIELDS if crop[f] is None]
    return tuple(missing)


def _cost(reclamation, method):
    """Reclamation cost per ha after subsidy, as (low, high)."""
    if method == "drainage":
        c = reclamation["subsurface_drainage_cost"]
        return c["value_low"], c["value_high"]
    req, price, sub = (reclamation[k] for k in ("gypsum_requirement", "gypsum_price", "gypsum_subsidy"))
    return (req["value_low"] * price["value_low"] * (1 - sub["value_high"] / 100),
            req["value_high"] * price["value_high"] * (1 - sub["value_low"] / 100))


def _better(reclaim_low, reclaim_high, switch):
    if max(reclaim_high, switch) <= 0:
        return "neither"
    if switch > reclaim_high:
        return "switch"
    if reclaim_low > switch:
        return "reclaim"
    return "unclear"  # the switch total sits inside the reclaim range


def compare(site, usual, tolerant, reclamation, horizon_years=10, n=20_000, seed=7):
    """Compare reclaiming (usual crop) with switching (tolerant crop) on one hectare over horizon_years."""
    if site.soil_type not in ("saline", "sodic"):
        raise ValueError("Reclaim vs switch needs a saline or sodic site (soil type is not known).")
    if horizon_years < 1:
        raise ValueError(f"horizon_years must be at least 1 (got {horizon_years}).")
    method = "gypsum" if site.soil_type == "sodic" else "drainage"
    missing = _missing(usual, tolerant, reclamation, method)
    if missing:
        return ReclaimResult(status="insufficient_data", method=method, missing=missing)

    lo, hi = site.ece_low_dsm, site.ece_high_dsm
    if method == "gypsum":
        factor = reclamation["sodic_relative_yield_unreclaimed"]
        today = simulate(usual, lo, hi, n=n, seed=seed, yield_factor=(factor["value_low"] + factor["value_high"]) / 2)
        after = simulate(usual, lo, hi, n=n, seed=seed)
    else:
        target = reclamation["target_ece_after_reclaim"]
        today = simulate(usual, lo, hi, n=n, seed=seed)
        after = simulate(usual, min(target["value_low"], lo), min(target["value_high"], hi), n=n, seed=seed)
    switch = simulate(tolerant, lo, hi, n=n, seed=seed)

    gain = after.p50_rs_ha - today.p50_rs_ha
    switch_gain = switch.p50_rs_ha - today.p50_rs_ha
    cost_low, cost_high = _cost(reclamation, method)
    years = reclamation["years_to_reclaim"]
    y_low, y_high = years["value_low"], years["value_high"]
    reclaim_low = gain * max(horizon_years - y_high, 0) - cost_high     # slow and costly
    reclaim_high = gain * max(horizon_years - y_low, 0) - cost_low      # fast and cheap
    switch_net = switch_gain * horizon_years
    return ReclaimResult(
        status="ok", method=method, cost_low_rs_ha=cost_low, cost_high_rs_ha=cost_high,
        years_low=y_low, years_high=y_high, reclaim_gain_rs_ha_yr=gain, switch_gain_rs_ha_yr=switch_gain,
        payback_years_low=y_low + cost_low / gain if gain > 0 else None,
        payback_years_high=y_high + cost_high / gain if gain > 0 else None,
        horizon_years=horizon_years, reclaim_net_low_rs_ha=reclaim_low, reclaim_net_high_rs_ha=reclaim_high,
        switch_net_rs_ha=switch_net, better=_better(reclaim_low, reclaim_high, switch_net),
        source_ids=tuple(dict.fromkeys(reclamation[i]["source_id"] for i in NEEDS[method])),
    )
