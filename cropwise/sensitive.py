"""Warnings for salt-sensitive crops farmers already grow (FAO tolerance table)."""
from cropwise.models import SensitiveWarning
from cropwise.yield_model import relative_yield

WARN_BELOW = 0.9  # warn when the worst case loses more than 10% of normal yield


def sensitive(site, fao_rows):
    """FAO crops losing >10% yield at this site's salinity. FAO values are ECe-based, so never on sodic soil."""
    if site.soil_type == "sodic":
        return ()
    out = []
    for row in fao_rows:
        thr, slope = row["ece_threshold_dsm"], row["ece_slope_pct_per_dsm"]
        if thr is None or slope is None:
            continue
        worst = relative_yield(site.ece_high_dsm, thr, slope)
        if worst < WARN_BELOW:
            out.append(SensitiveWarning(row["crop"], thr, slope, worst, relative_yield(site.ece_low_dsm, thr, slope), row["source_id"]))
    return tuple(sorted(out, key=lambda w: (w.rel_yield_low, w.crop)))
