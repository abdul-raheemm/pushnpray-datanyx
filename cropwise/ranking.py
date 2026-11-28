"""Weighted multi-criteria score (0-100) for crops that passed the gate."""
from dataclasses import replace

CRITERIA = ("profit", "risk", "nutrition", "evidence")
GRADE_SCORE = {"A": 1.0, "B": 0.75, "C": 0.5, "E": 0.25}   # E = estimate (DECISIONS #25)
NUTRITION_FIELDS = ("kcal_ha", "protein_kg_ha", "iron_g_ha", "zinc_g_ha")

# Design choice (not data): how much each criterion counts in each preset. Each preset sums to 1.
PRESETS = {
    "balanced": {"profit": 0.30, "risk": 0.30, "nutrition": 0.20, "evidence": 0.20},
    "income": {"profit": 0.60, "risk": 0.20, "nutrition": 0.00, "evidence": 0.20},
    "nutrition": {"profit": 0.15, "risk": 0.15, "nutrition": 0.50, "evidence": 0.20},
    "low_risk": {"profit": 0.15, "risk": 0.55, "nutrition": 0.10, "evidence": 0.20},
}


def normalise_weights(weights):
    if set(weights) != set(CRITERIA):
        raise ValueError(f"Weights must have exactly {CRITERIA} (got {sorted(weights)}).")
    if any(w < 0 for w in weights.values()) or sum(weights.values()) <= 0:
        raise ValueError("Weights must be >= 0 and not all zero.")
    total = sum(weights.values())
    return {k: weights[k] / total for k in CRITERIA}


def _scale(values, higher_is_better=True):
    """Min-max scale to 0-1 across crops. None (no data) scores 0. All-equal values score 1."""
    known = [v for v in values if v is not None]
    if not known:
        return [0.0] * len(values)
    lo, hi = min(known), max(known)
    if lo == hi:
        return [0.0 if v is None else 1.0 for v in values]
    return [0.0 if v is None else ((v - lo) if higher_is_better else (hi - v)) / (hi - lo) for v in values]


def _nutrition_index(results):
    """Mean of the four nutrients, each scaled across crops. Non-food crops and missing values score 0."""
    columns = [_scale([None if r.nutrition.non_food else getattr(r.nutrition, f) for r in results])
               for f in NUTRITION_FIELDS]
    return [sum(col[i] for col in columns) / len(columns) for i in range(len(results))]


def rank(results, weights=PRESETS["balanced"]):
    """Return results with score and score_parts filled, best first (ties: higher P50, then crop_id).
    Estimates (grade E) always come after evidence-backed crops, whatever their score."""
    if not results:
        return ()
    w = normalise_weights(weights)
    scaled = {
        "profit": _scale([r.sim.p50_rs_ha for r in results]),
        "risk": _scale([r.sim.prob_loss for r in results], higher_is_better=False),
        "nutrition": _nutrition_index(results),
        "evidence": [GRADE_SCORE[r.evidence_grade] for r in results],
    }
    scored = []
    for i, r in enumerate(results):
        parts = {k: 100 * w[k] * scaled[k][i] for k in CRITERIA}
        scored.append(replace(r, score=sum(parts.values()), score_parts=parts))
    return tuple(sorted(scored, key=lambda r: (r.evidence_grade == "E", -r.score, -r.sim.p50_rs_ha, r.crop_id)))
