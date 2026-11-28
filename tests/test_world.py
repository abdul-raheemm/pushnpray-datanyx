"""app/prototype/world.js on the real data: the scene follows each district's figures, and the helpers it
copies from the classic dashboard give the same answers as the originals."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from export_json import bundle, climate  # noqa: E402

from cropwise.checks import DATA  # noqa: E402
from cropwise.data import load_all  # noqa: E402

NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js is needed for the world tests")
APP = ROOT / "app" / "prototype"

RUNNER = r"""
const E = require(%(engine)s), W = require(%(world)s), fs = require("fs");
const D = JSON.parse(fs.readFileSync(process.argv[2], "utf8")), META = D.meta;
const MONSOON = ["JUN", "JUL", "AUG", "SEP"], fmt = (n) => Math.round(n).toLocaleString("en-IN");
%(dash)s
const maxTotal = Math.max(...D.districts.map((d) => d.total_ha));
const out = {};
for (const d of D.districts) {
  const site = { district: d.district_old_unit, soil_type: W.defaultSoil(d), ece_low_dsm: 6, ece_high_dsm: 10 };
  const rec = E.recommend(site, D, META.presets.balanced, { n: 2000 });
  const p = W.worldParams(d, rec, maxTotal), again = W.worldParams(d, rec, maxTotal);
  const dd = { sodic: d.sodic_ha, saline: d.saline_ha, total: d.total_ha, hq: d.hq_town, climate: d.climate };
  out[d.district_old_unit] = {
    counts: p.counts, coastal: p.coastal, ponds: p.ponds, plots: p.plots.map((x) => x.id), fallow: p.fallow && p.fallow.count,
    same: JSON.stringify(p) === JSON.stringify(again), heights: p.plots.map((x) => x.height),
    soil: [W.defaultSoil(d), defaultSoil(dd)],
    water: D.crops.filter((c) => c.water_low_mm != null).map((c) => [JSON.stringify(W.waterCheck(c, d)), JSON.stringify(waterCheck(c, dd))]),
  };
}
process.stdout.write(JSON.stringify(out));
"""


def dashboard_helpers():
    """defaultSoil and waterCheck exactly as the classic dashboard defines them."""
    src = (APP / "dashboard.template.html").read_text(encoding="utf-8")
    soil = re.search(r"^const defaultSoil = .*?;$", src, re.M).group(0)
    water = re.search(r"^function waterCheck\(c, d\) \{.*?^\}$", src, re.M | re.S).group(0)
    return soil + "\n" + water


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    out = tmp_path_factory.mktemp("world")
    data = {k.removesuffix(".json"): v for k, v in bundle(load_all(DATA), climate(DATA)).items()}
    (out / "bundle.json").write_text(json.dumps(data), encoding="utf-8")
    (out / "run.js").write_text(RUNNER % {"engine": json.dumps((APP / "engine.js").as_posix()),
                                          "world": json.dumps((APP / "world.js").as_posix()),
                                          "dash": dashboard_helpers()}, encoding="utf-8")
    proc = subprocess.run([NODE, str(out / "run.js"), str(out / "bundle.json")], capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def test_kachchh_is_salt_crust_by_the_sea(world):
    c = world["Kachchh"]["counts"]
    assert c["salt"] >= 0.9 * (c["salt"] + c.get("sodic", 0))      # 98% saline (CSSRI 2017)
    assert world["Kachchh"]["coastal"] and c["sea"] > 0
    assert world["Kachchh"]["ponds"] == 0                            # 489 mm/yr at Bhuj


def test_junagadh_is_mostly_sodic_with_only_wheat(world):
    j = world["Junagadh"]
    assert j["counts"]["sodic"] > j["counts"]["salt"]                # 64% sodic
    assert j["plots"] == ["wheat_krl", "mustard_cs"]                 # mustard: grade E estimate, ranked last


def test_wetter_districts_get_more_ponds(world):
    assert world["Valsad"]["ponds"] > world["Kachchh"]["ponds"]


def test_inland_districts_have_no_sea_and_crust_scales_with_area(world):
    assert "sea" not in world["Mehsana"]["counts"]                   # coastal = no
    affected = lambda n: world[n]["counts"].get("salt", 0) + world[n]["counts"].get("sodic", 0)  # noqa: E731
    assert affected("Kachchh") > affected("Vadodara")                # 6.2 lakh ha vs 4 thousand ha


def test_layout_is_repeatable_and_heights_are_relative_yields(world):
    assert all(d["same"] for d in world.values())
    assert all(0 <= h <= 1 for d in world.values() for h in d["heights"])


def test_copied_helpers_match_the_dashboard(world):
    for d in world.values():
        assert d["soil"][0] == d["soil"][1]
        assert d["water"] and all(a == b for a, b in d["water"])
