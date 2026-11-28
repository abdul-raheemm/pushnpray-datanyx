"""Threshold-slope (Maas-Hoffman) salt response."""
import numpy as np


def relative_yield(ece, threshold, slope):
    """Fraction of normal yield (0-1) at soil salinity `ece` (dS/m).

    Full yield up to `threshold`, then `slope` percent lost per dS/m above it.
    Accepts a number or a numpy array; returns the same kind.
    """
    if threshold < 0 or slope < 0:
        raise ValueError(f"Threshold and slope must be >= 0 (got {threshold}, {slope}).")
    ece = np.asarray(ece, dtype=float)
    if np.any(ece < 0):
        raise ValueError("ECe cannot be negative.")
    ry = np.clip(1 - np.maximum(ece - threshold, 0) * slope / 100, 0, 1)
    return float(ry) if ry.ndim == 0 else ry
