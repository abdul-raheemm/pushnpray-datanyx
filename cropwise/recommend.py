"""The single entry point: gate -> simulate -> nutrition -> rank, plus warnings and limitations."""
from cropwise.economics import simulate
from cropwise.gate import gate
from cropwise.models import CropResult, Recommendation
from cropwise.nutrition import per_hectare
from cropwise.ranking import PRESETS, rank
from cropwise.sensitive import sensitive
from cropwise.yield_model import relative_yield

LIMITATIONS = (
    "Salinity varies within a field and across seasons, so results use your salinity range, not one value.",
    "Salt tolerance comes from trials at specific sites; your field may differ.",
    "Prices and costs are ranges from past data and can change.",
    "This supports decisions; it does not replace a soil test or local extension advice.",
    "District areas use the old 15-district boundaries (ICAR-CSSRI 2017).",
)
SOURCE_FIELDS = ("source_id", "price_source_id", "cost_source_id", "nutrition_source_id")


def source_ids(crop):
    return tuple(dict.fromkeys(crop[f] for f in SOURCE_FIELDS if crop[f]))


def recommend(site, ds, weights=PRESETS["balanced"], n=20_000, seed=7):
    if site.district not in ds.districts:
        raise ValueError(f"Unknown district {site.district!r}. Use one of: {', '.join(sorted(ds.districts))}.")
    kept, dropped = gate(site, ds.crops)
    results = []
    for crop, caveats in kept:
        sim = simulate(crop, site.ece_low_dsm, site.ece_high_dsm, n=n, seed=seed)
        thr, slope = crop["ece_threshold_dsm"], crop["ece_slope_pct_per_dsm"]
        results.append(CropResult(
            crop_id=crop["crop_id"], crop=crop["crop"], variety=crop["variety"], commodity=crop["commodity"],
            evidence_grade=crop["evidence_grade"], sim=sim,
            rel_yield_low=relative_yield(site.ece_high_dsm, thr, slope),
            rel_yield_high=relative_yield(site.ece_low_dsm, thr, slope),
            nutrition=per_hectare(crop, sim.yield_p50_t_ha), caveats=caveats, source_ids=source_ids(crop),
        ))
    return Recommendation(site, rank(results, weights), tuple(dropped), sensitive(site, ds.fao), LIMITATIONS)
