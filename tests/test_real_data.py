"""The engine on the REAL data in data/. These guard the sourced numbers: if a CSV edit breaks
a source-backed relationship, these fail before the dashboard shows it. Expected values come
from the sources named in each comment, not from the engine itself."""
import csv
from pathlib import Path

import pytest

from cropwise.backtest import run as backtest
from cropwise.data import load_all
from cropwise.models import SiteInput
from cropwise.reclaim import compare
from cropwise.recommend import recommend

DATA = Path(__file__).parent.parent / "data"


@pytest.fixture(scope="module")
def real():
    return load_all()


@pytest.fixture(scope="module")
def crops(real):
    return {c["crop_id"]: c for c in real.crops}


def test_scorable_crops_are_the_sourced_ones(real):
    rec = recommend(SiteInput("Bharuch", "saline", 5, 7), real, n=5000)
    assert {r.crop_id for r in rec.ranked if r.evidence_grade != "E"} == {"gcot23_saline", "csc057_saline", "wheat_krl"}
    assert [r.crop_id for r in rec.ranked if r.evidence_grade == "E"] == ["mustard_cs"]       # estimate, DECISIONS #25
    assert rec.ranked[-1].crop_id == "mustard_cs"                                           # estimates rank last
    assert all(d.reason in {"insufficient_data", "wrong_soil_type", "above_tolerance"} for d in rec.dropped)


def test_prices_match_the_saved_ceda_series(real, crops):
    # P50 must sit inside the min..max of the last 36 monthly modal prices it came from (x10 for Rs/t).
    for commodity in ("cotton", "wheat"):
        with open(Path(__file__).parent.parent / "research" / "market" / f"ceda_{commodity}_gujarat_monthly.csv", encoding="utf-8") as f:
            modal = [float(r["modal_rs_q"]) * 10 for r in csv.DictReader(f)][:36]   # file is newest first
        crop = next(c for c in real.crops if c["commodity"] == commodity and c["price_p50_rs_t"])
        assert min(modal) <= crop["price_p10_rs_t"] <= crop["price_p50_rs_t"] <= crop["price_p90_rs_t"] <= max(modal)


def test_gcot23_profit_consistent_with_icar_income(real):
    # ICAR: net Rs 45,000-50,000/ha in 2011-13 on saline soils up to 8-10 dS/m. Prices have roughly
    # doubled since (kapas ~Rs 3,500-4,000/q then vs ~Rs 7,000/q now), so today's typical profit should be
    # clearly positive and well above the 2011-13 net, but not absurd.
    r = {x.crop_id: x for x in recommend(SiteInput("Ahmadabad", "saline", 8, 10), real, n=5000).ranked}["gcot23_saline"]
    assert 45_000 < r.sim.p50_rs_ha < 150_000
    assert r.sim.prob_loss < 0.05


def test_more_salt_hurts_wheat_more_than_desi_cotton(real):
    mild = {x.crop_id: x for x in recommend(SiteInput("Bharuch", "saline", 5, 7), real, n=5000).ranked}
    harsh = {x.crop_id: x for x in recommend(SiteInput("Bharuch", "saline", 11, 13), real, n=5000).ranked}
    wheat_drop = 1 - harsh["wheat_krl"].sim.p50_rs_ha / mild["wheat_krl"].sim.p50_rs_ha
    cotton_drop = 1 - harsh["gcot23_saline"].sim.p50_rs_ha / mild["gcot23_saline"].sim.p50_rs_ha
    assert wheat_drop > cotton_drop      # FAO: wheat threshold 6.0 vs desi cotton tolerant to ~9-10 dS/m


def test_sodic_site_scores_nothing_from_saline_evidence(real):
    rec = recommend(SiteInput("Mehsana", "sodic", 1, 3), real, n=5000)
    assert [r.crop_id for r in rec.ranked] == ["wheat_krl", "mustard_cs"]   # only crops marked 'both'; the estimate last


def test_groundnut_warning_from_fao(real):
    w = {x.crop: x for x in recommend(SiteInput("Junagadh", "saline", 4, 6), real, n=5000).warnings}
    assert w["Groundnut"].rel_yield_low == pytest.approx(1 - (6 - 3.2) * 0.29)   # FAO 3.2 dS/m, 29%/dS/m


def test_reclaim_drainage_uses_cssri_costs_and_sodic_reports_gaps(real, crops):
    r = compare(SiteInput("Ahmadabad", "saline", 7, 9), crops["wheat_krl"], crops["gcot23_saline"], real.reclamation, n=5000)
    assert (r.cost_low_rs_ha, r.cost_high_rs_ha) == (140500, 155500)        # CSSRI 2024, Vertisols, 30 m
    assert r.status == "ok" and r.better in {"reclaim", "switch", "unclear", "neither"}
    s = compare(SiteInput("Ahmadabad", "sodic", 1, 3), crops["wheat_krl"], crops["gcot23_saline"], real.reclamation, n=5000)
    assert s.status == "insufficient_data" and "reclamation.csv: gypsum_requirement" in s.missing


def test_independent_backtest_passes(real):
    rows = {(r.crop_id, r.site[:20]): r for r in backtest(real.trials, real.crops)}
    assert rows[("gcot23_saline", "Coastal Gujarat fiel")].verdict == "overlaps"   # not used for calibration


def test_every_district_has_coordinates_region_and_climate(real):
    assert all(d["lat"] is not None and d["region_id"] for d in real.districts.values())
    import json
    climate = json.loads((DATA / "climate_gujarat.json").read_text(encoding="utf-8"))
    assert set(climate["districts"]) == set(real.districts)


def test_mustard_estimate_uses_its_stated_sources(crops):
    m = crops["mustard_cs"]
    assert m["evidence_grade"] == "E" and m["source_id"] == "cssri_varieties"
    assert (m["ece_threshold_dsm"], m["ece_slope_pct_per_dsm"]) == (9.0, 14)         # CSSRI CS 52 limit; B. campestris slope
    assert (m["yield_low_t_ha"], m["yield_high_t_ha"]) == (1.5, 1.6)                 # 15-16 q/ha on salt-affected soil
    assert (m["price_p10_rs_t"], m["price_p90_rs_t"]) == (62000, 66130)              # MSP RMS 2026-27 to 2027-28


def test_kvks_and_practices_point_at_real_districts_and_crops(real):
    import csv
    def rows(name):
        with open(DATA / name, encoding="utf-8") as f:
            return list(csv.DictReader(f))
    kvks, practices = rows("kvk_gujarat.csv"), rows("crop_practices.csv")
    assert kvks and all(k["district_old_unit"] in real.districts for k in kvks)
    assert all(k["phone"] or k["email"] or k["address"] for k in kvks)              # something to contact them by
    crop_ids = {c["crop_id"] for c in real.crops}
    assert practices and all(p["crop_id"] in crop_ids for p in practices)
