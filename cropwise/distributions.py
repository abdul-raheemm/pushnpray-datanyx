"""Uncertainty shapes for yield, price and cost, and the quantile tables both engines sample from.

Python and engine.js draw from the same 101-point tables, so the only difference
between them is the random numbers. Table point i sits at probability (i + 0.5) / 101,
which trims the outer 0.5% tails (a log-normal has no upper limit).
"""
import math

import numpy as np
from scipy import stats

TABLE_SIZE = 101
TABLE_PROBS = (np.arange(TABLE_SIZE) + 0.5) / TABLE_SIZE
_Z90 = stats.norm.ppf(0.9)


class Fixed:
    """A value with no uncertainty (low == high in the data)."""

    def __init__(self, value):
        self.value = float(value)

    def ppf(self, q):
        return np.full(np.shape(q), self.value)


def lognormal_from_quantiles(p10, p90):
    """Log-normal whose 10th and 90th percentiles are p10 and p90 (used for prices)."""
    if not 0 < p10 <= p90:
        raise ValueError(f"Need 0 < P10 <= P90 (got P10={p10}, P90={p90}).")
    if p10 == p90:
        return Fixed(p10)
    mu = (math.log(p10) + math.log(p90)) / 2
    sigma = (math.log(p90) - math.log(p10)) / (2 * _Z90)
    return stats.lognorm(s=sigma, scale=math.exp(mu))


def pert(low, mode, high):
    """Beta-PERT (lambda = 4): most likely value at the mode, bounded by low and high (used for yield)."""
    if not low <= mode <= high:
        raise ValueError(f"Need low <= mode <= high (got {low}, {mode}, {high}).")
    if low == high:
        return Fixed(low)
    width = high - low
    return stats.beta(1 + 4 * (mode - low) / width, 1 + 4 * (high - mode) / width, loc=low, scale=width)


def uniform(low, high):
    """Every value between low and high equally likely (used for cost)."""
    if low > high:
        raise ValueError(f"Need low <= high (got {low}, {high}).")
    if low == high:
        return Fixed(low)
    return stats.uniform(loc=low, scale=high - low)


def quantile_table(dist):
    """The distribution's values at the 101 table probabilities, lowest first."""
    return np.asarray(dist.ppf(TABLE_PROBS), dtype=float)


def sample(table, u):
    """Inverse-transform sampling: map uniform draws u in [0, 1) onto the table, interpolating linearly."""
    table = np.asarray(table, dtype=float)
    position = np.asarray(u, dtype=float) * len(table) - 0.5
    return np.interp(position, np.arange(len(table)), table)  # np.interp clamps beyond the ends
