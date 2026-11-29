"""The farmer voice Worker's guard rails and the built farmer page."""
import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
WORKER = (ROOT / "app" / "farmer" / "src" / "worker.js").as_uri()
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js is needed")

CASES = {
    "good": {"district": "Bhavnagar", "soil_signs": ["white_crust", "salty"], "water": "well", "water_salty": True,
             "season": "rabi", "crop_now": "groundnut", "crop_asked": None, "land_size": 10, "land_unit": "vigha",
             "ece": 8, "intent": "recommend"},
    "junk": {"district": "Atlantis", "soil_signs": ["purple", "cracks", "cracks"], "water": "river", "water_salty": "yes",
             "season": "spring", "land_size": -3, "ece": 999, "intent": "hack", "crop_now": "x" * 200},
    "empty": None,
}


@pytest.fixture(scope="module")
def cleaned(tmp_path_factory):
    run = tmp_path_factory.mktemp("farmer") / "run.mjs"
    run.write_text(f"import {{ clean, DISTRICTS }} from {json.dumps(WORKER)};\n"
                   f"const cases = {json.dumps(CASES)};\n"
                   "process.stdout.write(JSON.stringify({ districts: DISTRICTS, out: Object.fromEntries("
                   "Object.entries(cases).map(([k, v]) => [k, clean(v)])) }));\n", encoding="utf-8")
    return json.loads(subprocess.run([NODE, str(run)], capture_output=True, text=True, check=True).stdout)


def test_valid_answers_pass_through(cleaned):
    g = cleaned["out"]["good"]
    assert (g["district"], g["water"], g["water_salty"], g["season"], g["ece"]) == ("Bhavnagar", "well", True, "rabi", 8)
    assert g["soil_signs"] == ["white_crust", "salty"] and g["land_unit"] == "vigha"


def test_invalid_ai_output_is_dropped_not_guessed(cleaned):
    j = cleaned["out"]["junk"]
    assert j["district"] is None and j["water"] is None and j["water_salty"] is None and j["season"] is None
    assert j["soil_signs"] == ["cracks"] and j["land_size"] is None and j["ece"] is None
    assert j["intent"] == "other" and j["crop_now"] is None
    assert cleaned["out"]["empty"]["soil_signs"] == [] and cleaned["out"]["empty"]["district"] is None


def test_new_district_names_map_only_to_a_single_sourced_parent(tmp_path):
    run = tmp_path / "places.mjs"
    names = ["Porbandar", "navsari district", "Gir Somnath", "Devbhoomi Dwarka", "Tapi", "Kutch", "Bhavnagar",
             "Morbi", "Botad", "Patan", "Gandhinagar", "Aravalli", "Paris", None]
    run.write_text(f"import {{ mapPlace, clean, NEW_DISTRICTS, DISTRICTS }} from {json.dumps(WORKER)};\n"
                   f"const names = {json.dumps(names)};\n"
                   "process.stdout.write(JSON.stringify({ map: names.map((n) => mapPlace(n)), parents: Object.values(NEW_DISTRICTS),"
                   " districts: DISTRICTS, viaClean: clean({ district: null, place_said: 'Porbandar', land_unit: 'guntha', soil_signs: [] }),"
                   " trusted: clean({ district: 'Bhavnagar', place_said: 'Porbandar', soil_signs: [] }).district }));\n", encoding="utf-8")
    out = json.loads(subprocess.run([NODE, str(run)], capture_output=True, text=True, check=True).stdout)
    assert out["map"] == ["Junagadh", "Valsad", "Junagadh", "Jamnagar", "Surat", "Kachchh", "Bhavnagar",
                          None, None, None, None, None, None, None]     # two-parent / no-salt-data districts stay unset
    assert set(out["parents"]) <= set(out["districts"])
    assert out["viaClean"]["district"] == "Junagadh" and out["viaClean"]["land_unit"] == "guntha"
    assert out["trusted"] == "Bhavnagar"                                      # a valid district from the AI wins


def test_browser_recording_types_are_sent_bare(tmp_path):
    """Real phones send 'audio/webm;codecs=opus' or 'audio/mp4'; Sarvam rejects types with parameters (found 29 Nov)."""
    run = tmp_path / "types.mjs"
    cases = [["audio/webm;codecs=opus", "speech.webm"], ["audio/mp4", "speech.m4a"], ["video/mp4", "speech.m4a"],
             ["", "speech.m4a"], ["audio/ogg; codecs=opus", "x.ogg"], ["weird/type", "x.bin"]]
    run.write_text(f"import {{ audioType }} from {json.dumps(WORKER)};\n"
                   f"process.stdout.write(JSON.stringify({json.dumps(cases)}.map(([t, n]) => audioType(t, n))));\n", encoding="utf-8")
    out = json.loads(subprocess.run([NODE, str(run)], capture_output=True, text=True, check=True).stdout)
    assert out == ["audio/webm", "audio/mp4", "audio/mp4", "audio/mp4", "audio/ogg", "application/octet-stream"]


def test_worker_districts_match_the_data(cleaned):
    from cropwise.data import load_all
    assert set(cleaned["districts"]) == set(load_all().districts)


def test_farmer_page_is_built_with_engine_and_data():
    spec = importlib.util.spec_from_file_location("bd", ROOT / "scripts" / "build_dashboard.py")
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    page = bd.build("../farmer/farmer.template.html")
    assert all(m not in page for m in ("/*@ENGINE@*/", "/*@WORLD@*/", "/*@DATA@*/"))
    assert "const REVIEWED = false;" in page                     # flips only after a Gujarati speaker signs off
    assert "SARVAM" not in page.upper().replace("SARVAM'S", "")   # no key or key name in the public page
    for body in re.findall(r"<script>(.*?)</script>", page, re.S):
        subprocess.run([NODE, "--check", "-"], input=body, text=True, check=True)


def test_every_language_has_every_text():
    src = (ROOT / "app" / "farmer" / "farmer.template.html").read_text(encoding="utf-8")
    blocks = {n: re.search(rf"^const {n} = (\{{.*?^\}});", src, re.M | re.S).group(1) for n in ("GU_TEXT", "EN_TEXT", "HI_TEXT")}
    js = "".join(f"const {n} = {b};\n" for n, b in blocks.items()) + r"""
const shape = (o) => Object.entries(o).map(([k, v]) => k + (v && typeof v === 'object' && !Array.isArray(v) ? '{' + shape(v) + '}' : Array.isArray(v) ? '[' + v.length + ']' : '')).sort().join(',');
process.stdout.write(JSON.stringify([shape(GU_TEXT), shape(EN_TEXT), shape(HI_TEXT)]));"""
    gu, en, hi = json.loads(subprocess.run([NODE, "-"], input=js, capture_output=True, text=True, check=True).stdout)
    assert gu == en == hi
