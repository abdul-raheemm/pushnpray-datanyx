import numpy as np
import pytest

from cropwise.models import CropResult, Nutrition, SimResult
from cropwise.ranking import PRESETS, rank

FOOD = Nutrition(False, 1e6, 100, 50, 30)
NON_FOOD = Nutrition(True)


def result(crop_id, p50, loss, grade, nutrition):
    sim = SimResult(p50, p50, p50, loss, 1.0, np.zeros(1))
    return CropResult(crop_id, crop_id, "v", "c", grade, sim, 1.0, 1.0, nutrition, (), ("s",))


# profit scaled: hardy 1, grain (20k-10k)/70k = 0.143, safe 0
# risk scaled (lower is better): hardy 0, grain 0.5, safe 1
# nutrition: grain 1, others 0 | evidence: B 0.75, A 1.0
THREE = [result("hardy", 80_000, 0.10, "B", NON_FOOD),
         result("grain", 20_000, 0.05, "A", FOOD),
         result("safe", 10_000, 0.00, "B", NON_FOOD)]


@pytest.mark.parametrize("preset,first,score", [
    ("income", "hardy", 75.0),       # 100 x (0.6x1 + 0.2x0 + 0x0 + 0.2x0.75)
    ("nutrition", "grain", 79.64),   # 100 x (0.15x0.143 + 0.15x0.5 + 0.5x1 + 0.2x1)
    ("low_risk", "safe", 70.0),      # 100 x (0.15x0 + 0.55x1 + 0.1x0 + 0.2x0.75)
])
def test_presets_pick_expected_crop(preset, first, score):
    top = rank(THREE, PRESETS[preset])[0]
    assert top.crop_id == first
    assert top.score == pytest.approx(score, abs=0.01)


def test_parts_add_up():
    for r in rank(THREE):
        assert sum(r.score_parts.values()) == pytest.approx(r.score)
        assert set(r.score_parts) == {"profit", "risk", "nutrition", "evidence"}


def test_single_complete_food_crop_scores_100():
    assert rank([result("only", 5000, 0.2, "A", FOOD)])[0].score == pytest.approx(100)


def test_missing_nutrition_scores_zero_on_that_criterion():
    partial = Nutrition(False, None, None, None, None)
    r = {x.crop_id: x for x in rank([result("a", 1, 0, "A", FOOD), result("b", 1, 0, "A", partial)])}
    assert r["b"].score_parts["nutrition"] == 0 and r["a"].score_parts["nutrition"] > 0


def test_weights_are_normalised():
    scaled = rank(THREE, {"profit": 3, "risk": 3, "nutrition": 2, "evidence": 2})
    assert [r.score for r in scaled] == pytest.approx([r.score for r in rank(THREE, PRESETS["balanced"])])


def test_empty():
    assert rank([]) == ()


@pytest.mark.parametrize("w", [{"profit": 1}, {"profit": -1, "risk": 1, "nutrition": 1, "evidence": 1},
                               {"profit": 0, "risk": 0, "nutrition": 0, "evidence": 0}])
def test_bad_weights(w):
    with pytest.raises(ValueError):
        rank(THREE, w)


def test_estimates_rank_after_evidence_backed_crops():
    # An estimate with far better profit and risk still sits below every A-C crop (DECISIONS #25).
    est = result("guess", 200_000, 0.0, "E", FOOD)
    ranked = rank(THREE + [est], PRESETS["income"])
    assert ranked[-1].crop_id == "guess"
    assert ranked[-1].score > ranked[0].score            # it would have been first on score alone
