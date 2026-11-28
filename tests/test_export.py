import importlib.util
import json
from pathlib import Path

from tests.conftest import FIXTURES

spec = importlib.util.spec_from_file_location("export_json", Path(__file__).parent.parent / "scripts" / "export_json.py")
ex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ex)


def load(out, name):
    return json.loads((out / name).read_text(encoding="utf-8"))


def test_bundle_files_and_size(tmp_path):
    written = ex.export(FIXTURES, tmp_path)
    assert set(written) == {"crops.json", "districts.json", "sensitive.json", "reclaim.json", "backtest.json", "sources.json", "meta.json",
                            "seeds.json", "kvks.json", "practices.json"}
    assert sum(written.values()) < 1_000_000


def test_tables_only_for_scorable_crops(tmp_path):
    ex.export(FIXTURES, tmp_path)
    crops = {c["crop_id"]: c for c in load(tmp_path, "crops.json")}
    assert crops["hardy_b"]["tables"]["price"][50] > 0 and len(crops["hardy_b"]["tables"]["yield"]) == 101
    assert crops["mystery_d"]["tables"] is None and crops["noprice_b"]["tables"] is None
    assert crops["sodic_c"]["seasons"] == ["kharif", "rabi"]


def test_every_source_id_exists(tmp_path):
    ex.export(FIXTURES, tmp_path)
    known = {s["source_id"] for s in load(tmp_path, "sources.json")}
    used = {c[f] for c in load(tmp_path, "crops.json") for f in ex.SOURCE_FIELDS if c[f]}
    used |= {r["source_id"] for name in ("sensitive.json", "reclaim.json") for r in load(tmp_path, name)}
    assert used and used <= known


def test_backtest_exported(tmp_path):
    ex.export(FIXTURES, tmp_path)
    rows = {r["site"]: r for r in load(tmp_path, "backtest.json")}
    assert rows["Overlap site"]["verdict"] == "overlaps" and rows["No ECe site"]["predicted_low_t_ha"] is None


def test_meta_carries_engine_settings(tmp_path):
    ex.export(FIXTURES, tmp_path)
    meta = load(tmp_path, "meta.json")
    assert meta["presets"]["income"]["profit"] == 0.6 and meta["inputs"] == ["salinity", "yield", "price", "cost"]


def test_climate_attached_when_fetched(tmp_path):
    import shutil
    data = tmp_path / "data"
    shutil.copytree(FIXTURES, data)
    ex.export(data, tmp_path / "out")
    assert all(d["climate"] is None for d in load(tmp_path / "out", "districts.json"))
    clim = {"source_id": "test_src", "period": "p", "accessed": "2026-11-28", "units": {},
            "districts": {"Alpha": {"annual": {"rain_mm": 500.0}}}}
    (data / "climate_gujarat.json").write_text(json.dumps(clim), encoding="utf-8")
    ex.export(data, tmp_path / "out")
    by_name = {d["district_old_unit"]: d for d in load(tmp_path / "out", "districts.json")}
    assert by_name["Alpha"]["climate"]["annual"]["rain_mm"] == 500.0 and by_name["Beta"]["climate"] is None
    assert load(tmp_path / "out", "meta.json")["climate"]["period"] == "p"


def test_real_data_exports(tmp_path):
    assert ex.export(out_dir=tmp_path)["districts.json"] > 0
