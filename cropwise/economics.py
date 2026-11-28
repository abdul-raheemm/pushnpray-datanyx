"""Monte Carlo net return per hectare, one season at a time, vectorised with numpy."""
import numpy as np

from cropwise.distributions import lognormal_from_quantiles, pert, quantile_table, sample, uniform
from cropwise.models import SimResult
from cropwise.yield_model import relative_yield

INPUTS = ("salinity", "yield", "price", "cost")  # row order of the uniform draws (engine.js uses the same)


def crop_tables(crop):
    """101-point quantile tables for the crop's uncertain inputs (shared with engine.js via export)."""
    lo, hi = crop["yield_low_t_ha"], crop["yield_high_t_ha"]
    return {
        "yield": quantile_table(pert(lo, (lo + hi) / 2, hi)),
        "price": quantile_table(lognormal_from_quantiles(crop["price_p10_rs_t"], crop["price_p90_rs_t"])),
        "cost": quantile_table(uniform(crop["cost_low_rs_ha"], crop["cost_high_rs_ha"])),
    }


def simulate(crop, ece_low, ece_high, n=20_000, seed=7, fixed_u=None, yield_factor=1.0, tables=None):
    """Simulate n seasons of net return (Rs/ha) for a crop whose scoring fields are all present.

    fixed_u holds an input at one percentile of its own range, e.g. {"price": 0.1} (used by sensitivity).
    yield_factor scales yield for effects outside the salinity curve (e.g. unreclaimed sodic soil).
    """
    if n < 100:
        raise ValueError(f"Need at least 100 draws (got {n}).")
    if not 0 <= ece_low <= ece_high:
        raise ValueError(f"Need 0 <= ece_low <= ece_high (got {ece_low}, {ece_high}).")
    if not 0 <= yield_factor <= 1:
        raise ValueError(f"yield_factor must be 0-1 (got {yield_factor}).")
    tables = tables or crop_tables(crop)
    u = np.random.default_rng(seed).random((len(INPUTS), n))
    for name, q in (fixed_u or {}).items():
        if name not in INPUTS or not 0 <= q <= 1:
            raise ValueError(f"fixed_u must map one of {INPUTS} to 0-1 (got {name}={q}).")
        u[INPUTS.index(name)] = q

    ece = ece_low + (ece_high - ece_low) * u[0]
    harvest = sample(tables["yield"], u[1]) * relative_yield(ece, crop["ece_threshold_dsm"], crop["ece_slope_pct_per_dsm"]) * yield_factor
    net = harvest * sample(tables["price"], u[2]) - sample(tables["cost"], u[3])
    p10, p50, p90 = np.percentile(net, [10, 50, 90])
    return SimResult(float(p10), float(p50), float(p90), float(np.mean(net < 0)), float(np.median(harvest)), net)
