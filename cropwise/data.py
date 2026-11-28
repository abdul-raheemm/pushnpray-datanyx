"""Load and join the CSVs in data/ into plain Python records for the engine."""
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from cropwise.checks import DATA, SCHEMAS, is_numeric, problems

DISTRICT_AREAS = "gujarat_salt_affected_by_district.csv"
AREA_NUMERIC = ["saline_ha", "sodic_ha", "total_ha", "share_of_state_total_pct"]

# Columns taken from each economics/nutrition file; source_id renamed so one crop record keeps all four.
JOINS = {
    "prices_gujarat.csv": (["price_p10_rs_t", "price_p50_rs_t", "price_p90_rs_t", "period_end", "msp_rs_t", "msp_season"],
                           "price_source_id"),
    "costs_gujarat.csv": (["cost_low_rs_ha", "cost_high_rs_ha"], "cost_source_id"),
    "nutrition.csv": (["food_part", "edible_fraction", "energy_kcal_100g", "protein_g_100g",
                       "iron_mg_100g", "zinc_mg_100g"], "nutrition_source_id"),
    "crop_water.csv": (["water_low_mm", "water_high_mm"], "water_source_id"),
}


class DataError(ValueError):
    """The data files break the rules in cropwise/checks.py."""


@dataclass(frozen=True)
class Dataset:
    crops: list        # crop_master rows joined with price, cost and nutrition (one dict per crop)
    districts: dict    # district_old_unit -> areas + district_meta fields
    fao: list          # fao_tolerance rows
    reclamation: dict  # item -> reclamation row
    trials: list       # backtest_trials rows
    sources: dict      # source_id -> sources row


def _read(path, numeric):
    df = pd.read_csv(path, dtype=str, keep_default_na=False).apply(lambda s: s.str.strip())
    for col in numeric:
        df[col] = pd.to_numeric(df[col].str.replace(",", "", regex=False).mask(df[col] == ""))
    return df


def _read_schema(data_dir, name):
    return _read(data_dir / name, [c for c in SCHEMAS[name] if is_numeric(c)])


def _records(df):
    """DataFrame -> list of dicts, with missing numbers as None (never NaN)."""
    return df.astype(object).where(df.notna(), None).to_dict("records")


def load_all(data_dir=DATA):
    data_dir = Path(data_dir)
    errors, _ = problems(data_dir)
    if errors:
        raise DataError("Data files have problems (run python scripts/check_data.py):\n" + "\n".join(errors))

    crops = _read_schema(data_dir, "crop_master.csv")
    for name, (cols, source_col) in JOINS.items():
        part = _read_schema(data_dir, name)[["commodity", *cols, "source_id"]].rename(columns={"source_id": source_col})
        crops = crops.merge(part, on="commodity", how="left")

    areas = _read(data_dir / DISTRICT_AREAS, AREA_NUMERIC)
    areas = areas[areas["district_old_unit"] != "STATE TOTAL"]
    meta = _read_schema(data_dir, "district_meta.csv").drop(columns=["source_id", "accessed", "notes"])
    districts = areas.merge(meta, on="district_old_unit", how="left", suffixes=("", "_meta"))

    return Dataset(
        crops=_records(crops),
        districts={d["district_old_unit"]: d for d in _records(districts)},
        fao=_records(_read_schema(data_dir, "fao_tolerance.csv")),
        reclamation={r["item"]: r for r in _records(_read_schema(data_dir, "reclamation.csv"))},
        trials=_records(_read_schema(data_dir, "backtest_trials.csv")),
        sources={s["source_id"]: s for s in _records(_read_schema(data_dir, "sources.csv"))},
    )
