import pytest

from cropwise.backtest import run


def test_verdicts(ds):
    rows = {r.site: r for r in run(ds.trials, ds.crops)}
    hit = rows["Overlap site"]
    # Hardy 2-3 t/ha, threshold 8, slope 5, trial at 9-10 dS/m:
    # low = 2 x RY(10) = 2 x 0.90 = 1.80; high = 3 x RY(9) = 3 x 0.95 = 2.85; published 2.2-2.4 -> overlaps
    assert (hit.predicted_low_t_ha, hit.predicted_high_t_ha) == pytest.approx((1.8, 2.85))
    assert hit.verdict == "overlaps"
    # Grain 3-4 t/ha, threshold 4, slope 10, at 10 dS/m: RY 0.4 -> 1.2-1.6 vs published 3.5-3.8 -> misses
    assert rows["Miss site"].verdict == "misses"
    assert rows["No ECe site"].verdict == "cannot test: no ECe reported"
    assert rows["No tolerance site"].verdict == "cannot test: crop tolerance or yield missing"
    assert rows["No ECe site"].predicted_low_t_ha is None


def test_unknown_crop():
    trial = dict(crop_id="ghost", variety="v", site="s", ece_low_dsm=1, ece_high_dsm=2,
                 yield_low_t_ha=1, yield_high_t_ha=2, source_id="x")
    assert run([trial], [])[0].verdict == "cannot test: crop not in crop_master"


def test_real_trials_give_known_verdicts():
    from cropwise.data import load_all
    ds = load_all()
    rows = run(ds.trials, ds.crops)
    allowed = {"overlaps", "misses"} | {v for v in (r.verdict for r in rows) if v.startswith("cannot test: ")}
    assert rows and {r.verdict for r in rows} <= allowed
    assert all(r.crop_id in {c["crop_id"] for c in ds.crops} for r in rows)  # no unknown crop ids in real data
