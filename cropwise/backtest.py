"""Does the model's yield range contain what published trials measured?"""
from cropwise.models import BacktestRow
from cropwise.yield_model import relative_yield

NEEDED = ("ece_threshold_dsm", "ece_slope_pct_per_dsm", "yield_low_t_ha", "yield_high_t_ha")


def _verdict(trial, crop):
    if crop is None:
        return "cannot test: crop not in crop_master", None
    if trial["ece_low_dsm"] is None or trial["ece_high_dsm"] is None:
        return "cannot test: no ECe reported", None
    if any(crop[f] is None for f in NEEDED):
        return "cannot test: crop tolerance or yield missing", None
    thr, slope = crop["ece_threshold_dsm"], crop["ece_slope_pct_per_dsm"]
    low = crop["yield_low_t_ha"] * relative_yield(trial["ece_high_dsm"], thr, slope)
    high = crop["yield_high_t_ha"] * relative_yield(trial["ece_low_dsm"], thr, slope)
    overlaps = low <= trial["yield_high_t_ha"] and high >= trial["yield_low_t_ha"]
    return ("overlaps" if overlaps else "misses"), (low, high)


def run(trials, crops):
    """One row per published trial: predicted yield range at the trial's salinity vs what was measured."""
    by_id = {c["crop_id"]: c for c in crops}
    rows = []
    for t in trials:
        verdict, predicted = _verdict(t, by_id.get(t["crop_id"]))
        rows.append(BacktestRow(
            crop_id=t["crop_id"], variety=t["variety"], site=t["site"], ece_low_dsm=t["ece_low_dsm"],
            ece_high_dsm=t["ece_high_dsm"], published_low_t_ha=t["yield_low_t_ha"], published_high_t_ha=t["yield_high_t_ha"],
            predicted_low_t_ha=None if predicted is None else predicted[0],
            predicted_high_t_ha=None if predicted is None else predicted[1],
            verdict=verdict, source_id=t["source_id"],
        ))
    return tuple(rows)
