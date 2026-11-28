import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "check_data", Path(__file__).resolve().parent.parent / "scripts" / "check_data.py")
cd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cd)


def write(dir_, name, rows):
    header = ",".join(cd.SCHEMAS[name])
    (dir_ / name).write_text("\n".join([header, *rows]) + "\n", encoding="utf-8")


def test_repo_data_passes():
    assert cd.main() == 0


def test_catches_bad_rows(tmp_path, capsys):
    write(tmp_path, "sources.csv", ["fao29,FAO I&D 29,https://www.fao.org/3/Y4263E/y4263e0e.htm,FAO,1985,official,2026-11-28,"])
    write(tmp_path, "fao_tolerance.csv", [
        "Groundnut,Arachis hypogaea,3.2,29,MS,fao29,Table A1.1,2026-11-28,",   # good
        "Wheat,Triticum,six,7.1,MT,fao29,Table A1.1,2026-11-28,",              # not a number
        "Barley,Hordeum,8,5,T,missing_src,Table A1.1,2026-11-28,",             # unknown source
    ])
    assert cd.main(tmp_path) == 1
    out = capsys.readouterr().out
    assert "line 3: ece_threshold_dsm = 'six' is not a number" in out
    assert "'missing_src' is not in sources.csv" in out
    assert "line 2" not in out


def test_scored_crop_needs_numbers(tmp_path, capsys):
    write(tmp_path, "sources.csv", ["s1,x,https://x,y,2020,official,2026-11-28,"])
    row = ["c1", "cotton", "Cotton", "V", "", "saline", "", "", "", "", "", "", "", "", "",
           "", "", "no", "B", "s1", "", "2026-11-28", "yes", ""]
    write(tmp_path, "crop_master.csv", [",".join(row)])
    assert cd.main(tmp_path) == 1
    assert "set evidence_grade to D" in capsys.readouterr().out


def test_duplicate_key_and_bad_season(tmp_path, capsys):
    write(tmp_path, "sources.csv", ["s1,x,https://x,y,2020,official,2026-11-28,"])
    write(tmp_path, "costs_gujarat.csv", ["cotton,1,2,A2+FL,2024,B,s1,p,2026-11-28,", "cotton,3,4,A2+FL,2023,B,s1,p,2026-11-28,"])
    row = ["c1", "cotton", "Cotton", "V", "", "saline", "", "", "", "", "", "", "winter", "", "",
           "", "", "no", "D", "s1", "", "2026-11-28", "yes", ""]
    write(tmp_path, "crop_master.csv", [",".join(row)])
    assert cd.main(tmp_path) == 1
    out = capsys.readouterr().out
    assert "commodity 'cotton' already appears on line 2" in out
    assert "season 'winter'" in out


def test_negative_and_zero_price_rejected(tmp_path, capsys):
    write(tmp_path, "sources.csv", ["s1,x,https://x,y,2020,official,2026-11-28,"])
    write(tmp_path, "prices_gujarat.csv", ["cotton,0,5,6,10,2024-01-01,2025-01-01,m,,,B,s1,2026-11-28,"])
    write(tmp_path, "costs_gujarat.csv", ["cotton,-5,4,A2+FL,2024,B,s1,p,2026-11-28,"])
    assert cd.main(tmp_path) == 1
    out = capsys.readouterr().out
    assert "price_p10_rs_t = 0 must be above 0" in out
    assert "cost_low_rs_ha = -5 cannot be negative" in out


def test_reclamation_items_and_units(tmp_path, capsys):
    write(tmp_path, "sources.csv", ["s1,x,https://x,y,2020,official,2026-11-28,"])
    write(tmp_path, "reclamation.csv", [
        "gypsum_price,2000,3000,Rs per tonne,sodic,B,s1,p,2026-11-28,",
        "magic_dust,1,2,t/ha,both,B,s1,p,2026-11-28,",
        "sodic_relative_yield_unreclaimed,0.5,1.5,fraction,sodic,B,s1,p,2026-11-28,",
    ])
    assert cd.main(tmp_path) == 1
    out = capsys.readouterr().out
    assert "unit for gypsum_price must be 'Rs/t' (got 'Rs per tonne')" in out
    assert "item 'magic_dust' must be one of" in out
    assert "value_high for sodic_relative_yield_unreclaimed cannot be above 1 fraction" in out


def test_wrong_header(tmp_path, capsys):
    (tmp_path / "nutrition.csv").write_text("commodity,energy\n", encoding="utf-8")
    assert cd.main(tmp_path) == 1
    assert "header does not match" in capsys.readouterr().out


def test_seed_source_type_is_institution(tmp_path, capsys):
    write(tmp_path, "sources.csv", ["s1,x,https://x,y,2020,official,2026-11-28,"])
    write(tmp_path, "seed_sources.csv", ["Cotton,G Cot 23,Station,ICAR,Bharuch,a@b,https://m,2026-11-28,web,",
                                         "Cotton,X,Shop,official,Bharuch,a@b,https://m,2026-11-28,web,"])
    assert cd.main(tmp_path) == 1
    out = capsys.readouterr().out
    assert "seed_sources.csv line 3: source_type = 'official'" in out and "line 2" not in out
