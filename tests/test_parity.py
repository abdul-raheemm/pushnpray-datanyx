"""Python engine vs app/prototype/engine.js on the same inputs.

Deterministic parts (gate, warnings, caveats, yield curve, table sampling, percentiles) must match exactly.
Simulated parts use different random numbers, so: P50 within 2% of the P10-P90 spread,
loss chance within 2 points, nutrition within 2%, score within 2 points, same ranking order.
"""
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from cropwise.distributions import sample
from cropwise.economics import crop_tables
from cropwise.models import SiteInput
from cropwise.recommend import recommend
from cropwise.sensitivity import tornado
from cropwise.yield_model import relative_yield
from tests.conftest import FIXTURES
from tests.test_export import ex

NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js is needed for the parity test")
ENGINE = (Path(__file__).parent.parent / "app" / "prototype" / "engine.js").as_posix()
N = 20_000
SITES = [
    dict(district="Alpha", soil_type="saline", ece_low_dsm=6, ece_high_dsm=10),
    dict(district="Alpha", soil_type="sodic", ece_low_dsm=1, ece_high_dsm=3),
    dict(district="Alpha", soil_type="unknown", ece_low_dsm=2, ece_high_dsm=5, season="kharif", water_source="well"),
    dict(district="Alpha", soil_type="saline", ece_low_dsm=13, ece_high_dsm=14),
    dict(district="Alpha", soil_type="unknown", ece_low_dsm=6.5, ece_high_dsm=10.5, ph=9.5, esp_pct=20,
         water_source="rain", approximate=True),
]
RUNNER = """
const E = require(%(engine)s), fs = require("fs"), path = require("path");
const dir = process.argv[2], read = (f) => JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
const data = { crops: read("crops.json"), sensitive: read("sensitive.json"), meta: read("meta.json") };
const sites = JSON.parse(fs.readFileSync(path.join(dir, "sites.json"), "utf8"));
const strip = (r) => Object.assign({}, r, { sim: Object.assign({}, r.sim, { draws: undefined }) });
const hardy = data.crops.find((c) => c.crop_id === "hardy_b");
const probes = { u: [0, 0.001, 0.25, 0.5, 0.731, 0.999], ece: [0, 4, 8.5, 12, 40] };
process.stdout.write(JSON.stringify({
  recs: sites.map((s) => { const r = E.recommend(s, data, null, { n: %(n)d }); return Object.assign(r, { ranked: r.ranked.map(strip) }); }),
  tornado: E.tornado(hardy, sites[0], data.meta, { n: %(n)d }),
  sample: probes.u.map((u) => E.sampleTable(hardy.tables.price, u)),
  ry: probes.ece.map((e) => E.relativeYield(e, 8, 5)),
  pct: [10, 37, 50, 90].map((p) => E.percentile([1, 2, 4, 8, 16], p)),
}));
"""


@pytest.fixture(scope="module")
def js(tmp_path_factory):
    out = tmp_path_factory.mktemp("bundle")
    ex.export(FIXTURES, out)
    (out / "sites.json").write_text(json.dumps(SITES), encoding="utf-8")
    (out / "run.js").write_text(RUNNER % {"engine": json.dumps(ENGINE), "n": N}, encoding="utf-8")
    proc = subprocess.run([NODE, str(out / "run.js"), str(out)], capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def close_p50(py, js_value, sim):
    return abs(py - js_value) <= 0.02 * max(sim.p90_rs_ha - sim.p10_rs_ha, 1)


@pytest.mark.parametrize("i", range(len(SITES)))
def test_recommendation_matches(ds, js, i):
    py, got = recommend(SiteInput(**SITES[i]), ds, n=N), js["recs"][i]
    assert [(d.crop_id, d.reason, d.detail) for d in py.dropped] == [(d["crop_id"], d["reason"], d["detail"]) for d in got["dropped"]]
    assert [r.crop_id for r in py.ranked] == [r["crop_id"] for r in got["ranked"]]
    assert [(w.crop, round(w.rel_yield_low, 9)) for w in py.warnings] == [(w["crop"], round(w["rel_yield_low"], 9)) for w in got["warnings"]]
    assert list(py.limitations) == got["limitations"]
    for p, j in zip(py.ranked, got["ranked"]):
        assert list(p.caveats) == j["caveats"]
        assert list(p.source_ids) == j["source_ids"]
        for k in ("p10_rs_ha", "p50_rs_ha", "p90_rs_ha"):
            assert close_p50(getattr(p.sim, k), j["sim"][k], p.sim), (p.crop_id, k)
        assert abs(p.sim.prob_loss - j["sim"]["prob_loss"]) <= 0.02
        assert p.score == pytest.approx(j["score"], abs=2)
        if not p.nutrition.non_food:
            assert p.nutrition.kcal_ha == pytest.approx(j["nutrition"]["kcal_ha"], rel=0.02)
        assert p.rel_yield_low == pytest.approx(j["rel_yield_low"], abs=1e-12)


def test_tornado_matches(crops, js):
    py = tornado(crops["hardy_b"], SiteInput(**SITES[0]), n=N)
    assert [s.input for s in py] == [s["input"] for s in js["tornado"]]
    for p, j in zip(py, js["tornado"]):
        assert abs(p.size - j["size"]) <= 0.02 * max(py[0].size, 1)


def test_deterministic_helpers_match_exactly(crops, js):
    table = np.round(crop_tables(crops["hardy_b"])["price"], 4)    # export rounds tables to 4 decimals
    np.testing.assert_allclose(sample(table, [0, 0.001, 0.25, 0.5, 0.731, 0.999]), js["sample"], rtol=0, atol=1e-9)
    np.testing.assert_allclose(relative_yield(np.array([0, 4, 8.5, 12, 40]), 8, 5), js["ry"], rtol=0, atol=1e-12)
    np.testing.assert_allclose(np.percentile([1, 2, 4, 8, 16], [10, 37, 50, 90]), js["pct"], rtol=0, atol=1e-12)
