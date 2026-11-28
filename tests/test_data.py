import shutil

import pytest

from cropwise.data import DataError, load_all
from tests.conftest import FIXTURES


def test_joins_price_cost_nutrition_on_commodity(crops):
    grain = crops["grain_a"]
    assert (grain["price_p10_rs_t"], grain["price_p90_rs_t"]) == (20000, 30000)
    assert (grain["cost_low_rs_ha"], grain["cost_high_rs_ha"]) == (25000, 35000)
    assert grain["energy_kcal_100g"] == 350
    assert grain["price_source_id"] == grain["cost_source_id"] == "test_src"


def test_missing_values_are_none_not_nan(crops):
    assert crops["noprice_b"]["price_p10_rs_t"] is None
    assert crops["hardy_b"]["energy_kcal_100g"] is None
    assert crops["mystery_d"]["ece_threshold_dsm"] is None


def test_districts_exclude_state_total_and_join_meta(ds):
    assert set(ds.districts) == {"Alpha", "Beta"}
    assert ds.districts["Alpha"]["hq_town"] == "Alphaville"
    assert ds.districts["Beta"]["hq_town"] is None
    assert ds.districts["Alpha"]["sodic_ha"] == 500


def test_other_tables(ds):
    assert ds.reclamation["gypsum_price"]["value_high"] == 3000
    assert len(ds.fao) == 2 and len(ds.trials) == 4
    assert "test_src" in ds.sources


def test_real_data_folder_loads():
    ds = load_all()
    assert len(ds.districts) == 15
    assert sum(d["total_ha"] for d in ds.districts.values()) == 2_222_000


def test_bad_data_refused(tmp_path):
    shutil.copytree(FIXTURES, tmp_path / "d")
    p = tmp_path / "d" / "prices_gujarat.csv"
    p.write_text(p.read_text(encoding="utf-8").replace("40000", "forty"), encoding="utf-8")
    with pytest.raises(DataError, match="'forty' is not a number"):
        load_all(tmp_path / "d")
