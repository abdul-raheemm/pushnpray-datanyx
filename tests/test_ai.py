"""AI guard rails: the number check, intent cleaning, and the facts the pages send (built from the same engine)."""
import json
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
pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js is needed")
SERVER = (ROOT / "app" / "farmer" / "src" / "ai_server.js").as_uri()
APP = ROOT / "app" / "prototype"

RUNNER = r"""
import { createRequire } from "module";
import * as S from %(server)s;
import fs from "fs";
const require = createRequire(import.meta.url);
const E = require(%(engine)s), A = require(%(ai)s), W = require(%(world)s);
const D = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const out = {};

const facts = { a: 82586, b: "1.7-1.9", c: { d: 6.25 }, ids: ["cssri_manual_2017"], "9.4 dS/m": true };
const allowed = S.allowedNumbers(facts);
out.check = {
  exact: S.checkNumbers("Typical Rs 82,586 per ha, yield 1.7-1.9 t/ha [cssri_manual_2017].", allowed),
  rounded: S.checkNumbers("about 6.3 dS/m and 6.25", allowed),
  invented: S.checkNumbers("about Rs 90,000 per ha", allowed),
  small: S.checkNumbers("3 crops, ranked 1 and 2", allowed),
};
const choices = { districts: ["Kachchh", "Rajkot"], crops: [{ id: "wheat_krl", name: "Wheat KRL" }] };
out.intent = S.cleanIntent({ kind: "farming", district: "Atlantis", soil: "salty", ece_low: 12, ece_high: 4, season: "rabi",
  water: "river", crop_ids: ["wheat_krl", "made_up"] }, choices);
out.badChoices = S.readChoices({ districts: "Kachchh", crops: [] });

const site = { district: "Kachchh", season: "rabi" };
const f = A.recommendFacts(E, D, site), wired = A.wire(f);
const rec = E.recommend(A.completeSite(D, site), D, D.meta.presets.balanced, { n: 5000 });
out.recommend = { first: wired.ranked[0], engineP50: Math.round(rec.ranked[0].sim.p50_rs_ha), soil: wired.inputs.soil,
  assumed: wired.inputs.salinity_is_assumed, hasPrivate: JSON.stringify(wired).includes("_rec"), size: JSON.stringify(wired).length };
const all = [A.recommendFacts(E, D, { district: "Junagadh" }), A.briefFacts(E, D, { district: "Ahmadabad" }),
  A.explainFacts(E, D, { district: "Bharuch" }, "wheat_krl")];
out.fallbacks = all.map((x) => ({ kind: x.kind, text: A.fallback(A.wire(x)), check: S.checkNumbers(A.fallback(A.wire(x)), S.allowedNumbers(A.wire(x))),
  size: JSON.stringify(A.wire(x)).length }));
out.brief = A.wire(all[1]).reclaim;
out.soilAgrees = D.districts.every((d) => A.defaultSoil(d) === W.defaultSoil(d));
process.stdout.write(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def r(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("ai")
    data = {k.removesuffix(".json"): v for k, v in bundle(load_all(DATA), climate(DATA), DATA).items()}
    (tmp / "bundle.json").write_text(json.dumps(data), encoding="utf-8")
    (tmp / "run.mjs").write_text(RUNNER % {
        "server": json.dumps(SERVER), "engine": json.dumps((APP / "engine.js").as_posix()),
        "ai": json.dumps((APP / "ai.js").as_posix()), "world": json.dumps((APP / "world.js").as_posix())}, encoding="utf-8")
    proc = subprocess.run([NODE, str(tmp / "run.mjs"), str(tmp / "bundle.json")], capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def test_number_check_accepts_facts_and_rejects_invented_numbers(r):
    c = r["check"]
    assert c["exact"]["ok"] and c["rounded"]["ok"] and c["small"]["ok"]
    assert not c["invented"]["ok"] and c["invented"]["unknown"] == ["90000"]


def test_intent_keeps_only_allowed_values(r):
    i = r["intent"]
    assert i["district"] is None and i["soil"] is None and i["water"] is None
    assert (i["ece_low"], i["ece_high"]) == (4, 12) and i["season"] == "rabi" and i["crop_ids"] == ["wheat_krl"]
    assert r["badChoices"] is None


def test_facts_carry_the_engines_numbers(r):
    rec = r["recommend"]
    assert rec["first"]["typical_net_rs_per_ha"] == rec["engineP50"]
    assert rec["soil"] == "saline" and rec["assumed"] is True        # Kachchh 98% saline; no soil test given
    assert not rec["hasPrivate"] and rec["size"] < 24_000            # fits the server's MAX_FACTS


def test_plain_summaries_always_pass_the_number_check(r):
    for fb in r["fallbacks"]:
        assert fb["check"]["ok"], fb
        assert fb["size"] < 24_000
    assert {fb["kind"] for fb in r["fallbacks"]} == {"recommendation", "district_brief", "explain_rank"}


def test_brief_has_cssri_drainage_and_flags_gypsum(r):
    b = r["brief"]
    assert b["drainage_cost_rs_per_ha"] == "140500-155500" and b["needs_gypsum_too"] is True   # Ahmadabad starts as mixed soil
    assert b["gypsum_data"] == "not available"


def test_ai_soil_rule_matches_the_world_page(r):
    assert r["soilAgrees"]
