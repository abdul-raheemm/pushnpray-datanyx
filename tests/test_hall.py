"""app/prototype/hall.js (community hall nutrition board) on the real data: which crops it lists, where, and that every
food number it shows is the IFCT 2017 value from the bundle."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_dashboard import build  # noqa: E402
from export_json import bundle, climate  # noqa: E402

from cropwise.checks import DATA  # noqa: E402
from cropwise.data import load_all  # noqa: E402

NODE = shutil.which("node")
APP = ROOT / "app" / "prototype"

RUNNER = r"""
const E = require(%(engine)s), H = require(%(hall)s), fs = require("fs");
const D = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const cases = { kachchh_rabi: ["Kachchh", "saline", 6, 10, "rabi"], junagadh_sodic: ["Junagadh", "sodic", 2, 4, null],
  ahmadabad_kharif: ["Ahmadabad", "saline", 6, 10, "kharif"] };
const out = {};
for (const [k, [district, soil, lo, hi, season]] of Object.entries(cases)) {
  const b = H.bulletin(E, D, { district, soil_type: soil, ece_low_dsm: lo, ece_high_dsm: hi, season });
  out[k] = { b, text: H.text(b) };
}
process.stdout.write(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def boards(tmp_path_factory):
    if NODE is None:
        pytest.skip("Node.js is needed for the hall tests")
    out = tmp_path_factory.mktemp("hall")
    data = {k.removesuffix(".json"): v for k, v in bundle(load_all(DATA), climate(DATA), DATA).items()}
    (out / "bundle.json").write_text(json.dumps(data), encoding="utf-8")
    (out / "run.js").write_text(RUNNER % {"engine": json.dumps((APP / "engine.js").as_posix()),
                                          "hall": json.dumps((APP / "hall.js").as_posix())}, encoding="utf-8")
    proc = subprocess.run([NODE, str(out / "run.js"), str(out / "bundle.json")], capture_output=True, text=True, check=True)
    return json.loads(proc.stdout), {c["crop_id"]: c for c in data["crops"]}


def test_food_crops_that_grow_are_ranked_and_cotton_is_income(boards):
    b, _ = boards
    k = b["kachchh_rabi"]["b"]
    assert [x["crop_id"] for x in k["food"]] == ["mustard_cs", "wheat_krl"]       # mustard: most iron, protein, zinc
    assert k["food"][0]["estimate"] and "estimate" in k["points"][0]             # grade E said out loud
    assert all(x["crop"] != "Desi cotton" for x in k["food"] + k["notProven"])
    assert all(1 <= x["stars"] <= 5 for x in k["food"] + k["notProven"])


def test_numbers_are_the_ifct_values(boards):
    b, crops = boards
    for case in b.values():
        for x in case["b"]["food"] + case["b"]["notProven"]:
            for key, v in x["per100"].items():
                assert v == crops[x["crop_id"]][key]


def test_good_food_not_proven_here_is_listed_with_a_reason(boards):
    b, _ = boards
    k = b["kachchh_rabi"]["b"]
    assert {"Cumin", "Pearl millet"} <= {x["crop"] for x in k["notProven"]}
    assert all(x["why"] for x in k["notProven"])
    a = b["ahmadabad_kharif"]["b"]                                                 # rabi food crops are out in kharif
    assert a["food"] == [] and {"Wheat", "Mustard"} <= {x["crop"] for x in a["notProven"]}
    assert any("not this season" in x["why"] for x in a["notProven"])


def test_sodic_land_has_no_cotton_and_names_the_kvk_when_listed(boards):
    b, _ = boards
    j = b["junagadh_sodic"]["b"]
    assert j["income"] == []                                                       # cotton evidence is saline only
    assert j["kvk"] and "KVK" in b["junagadh_sodic"]["text"]


def test_both_pages_embed_the_board():
    for template in ("dashboard.template.html", "world.template.html"):
        page = build(template)
        assert "/*@HALL@*/" not in page and "window" in page and "CropwiseHall" in page
