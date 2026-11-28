"""Check every CSV in data/ before you commit.

Run from the repo root:  python scripts/check_data.py
Exit code 0 = all good. Otherwise it prints plain-English problems to fix.
Column lists here must match docs/DATABASE.md and docs/DATA_RETRIEVAL.md.
"""
import csv
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

SCHEMAS = {
    "sources.csv": ["source_id", "title", "url", "publisher", "year", "source_type", "accessed", "notes"],
    "crop_master.csv": ["crop_id", "commodity", "crop", "variety", "scientific_name", "soil_type",
                        "ece_threshold_dsm", "ece_slope_pct_per_dsm", "ece_max_dsm", "ph_max", "esp_max",
                        "water_need", "season", "duration_days", "region_validated",
                        "yield_low_t_ha", "yield_high_t_ha", "is_food", "evidence_grade",
                        "source_id", "source_page", "accessed", "verified", "notes"],
    "fao_tolerance.csv": ["crop", "scientific_name", "ece_threshold_dsm", "ece_slope_pct_per_dsm", "rating",
                          "source_id", "source_page", "accessed", "notes"],
    "prices_gujarat.csv": ["commodity", "price_p10_rs_t", "price_p50_rs_t", "price_p90_rs_t", "n_obs",
                           "period_start", "period_end", "markets", "msp_rs_t", "msp_season",
                           "evidence_grade", "source_id", "accessed", "notes"],
    "costs_gujarat.csv": ["commodity", "cost_low_rs_ha", "cost_high_rs_ha", "cost_basis", "year",
                          "evidence_grade", "source_id", "source_page", "accessed", "notes"],
    "nutrition.csv": ["commodity", "food_part", "edible_fraction", "energy_kcal_100g", "protein_g_100g",
                      "iron_mg_100g", "zinc_mg_100g", "ifct_code", "source_id", "source_page", "accessed", "notes"],
    "reclamation.csv": ["item", "value_low", "value_high", "unit", "applies_to",
                        "evidence_grade", "source_id", "source_page", "accessed", "notes"],
    "district_meta.csv": ["district_old_unit", "hq_town", "lat", "lon", "region_id", "coastal", "main_mandis",
                          "source_id", "accessed", "verified", "notes"],
    "backtest_trials.csv": ["crop_id", "variety", "site", "district_old_unit", "ece_low_dsm", "ece_high_dsm",
                            "yield_low_t_ha", "yield_high_t_ha", "years", "source_id", "source_page",
                            "accessed", "notes"],
    "seed_sources.csv": ["crop", "variety", "source_name", "source_type", "district", "contact", "maps_url",
                         "last_verified", "verified_by", "notes"],
}
# Older files with their own source columns: only checked for being readable.
LEGACY = {"gujarat_salt_affected_by_district.csv", "gujarat_area_estimates.csv"}

NUMERIC_SUFFIXES = ("_dsm", "_t_ha", "_rs_t", "_rs_ha", "_100g", "_pct_per_dsm", "_days")
NUMERIC_EXACT = {"ph_max", "esp_max", "lat", "lon", "value_low", "value_high", "edible_fraction", "n_obs"}
RANGE_PAIRS = [("yield_low_t_ha", "yield_high_t_ha"), ("cost_low_rs_ha", "cost_high_rs_ha"),
               ("ece_low_dsm", "ece_high_dsm"), ("value_low", "value_high"),
               ("price_p10_rs_t", "price_p50_rs_t"), ("price_p50_rs_t", "price_p90_rs_t")]
ENUMS = {
    "evidence_grade": {"A", "B", "C", "D"},
    "soil_type": {"saline", "sodic", "both"},
    "water_need": {"low", "medium", "high"},
    "verified": {"yes", "UNVERIFIED"},
    "coastal": {"yes", "no", "verify"},
    "is_food": {"yes", "no"},
    "source_type": {"official", "peer-reviewed", "portal", "news", "dataset", "other"},
}
# A crop that the engine will score (grade A-C) must have these filled.
CROP_SCORED_NEEDS = ["ece_threshold_dsm", "ece_slope_pct_per_dsm", "yield_low_t_ha", "yield_high_t_ha", "source_id"]


def is_numeric(col):
    return col in NUMERIC_EXACT or col.endswith(NUMERIC_SUFFIXES)


def check_file(path, known_sources):
    name, errors = path.name, []
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []
        expected = SCHEMAS[name]
        if header != expected:
            missing = [c for c in expected if c not in header]
            extra = [c for c in header if c not in expected]
            msg = f"{name}: header does not match docs/DATABASE.md."
            if missing:
                msg += f" Missing: {', '.join(missing)}."
            if extra:
                msg += f" Unexpected: {', '.join(extra)}."
            if not missing and not extra:
                msg += " Columns are in the wrong order."
            return [msg + " Copy the header from docs/DATA_RETRIEVAL.md."]
        for n, row in enumerate(reader, start=2):  # line 1 is the header
            where = f"{name} line {n}"
            for col, val in row.items():
                val = (val or "").strip()
                if not val:
                    continue
                if is_numeric(col):
                    try:
                        float(val.replace(",", ""))
                    except ValueError:
                        errors.append(f"{where}: {col} = '{val}' is not a number (no units or text in number columns).")
                if col in ENUMS and val not in ENUMS[col]:
                    errors.append(f"{where}: {col} = '{val}' must be one of {sorted(ENUMS[col])}.")
            if "source_id" in row and name != "sources.csv":
                sid = (row["source_id"] or "").strip()
                if not sid:
                    errors.append(f"{where}: source_id is empty. Every row needs a source (add it to sources.csv).")
                elif sid not in known_sources:
                    errors.append(f"{where}: source_id '{sid}' is not in sources.csv. Add that source first.")
            if name == "sources.csv":
                if not (row["source_id"] or "").strip() or not (row["url"] or "").strip():
                    errors.append(f"{where}: source_id and url are required.")
            for lo, hi in RANGE_PAIRS:
                a, b = (row.get(lo) or "").strip(), (row.get(hi) or "").strip()
                try:
                    if a and b and float(a.replace(",", "")) > float(b.replace(",", "")):
                        errors.append(f"{where}: {lo} ({a}) is bigger than {hi} ({b}).")
                except ValueError:
                    pass  # already reported as not a number
            if name == "crop_master.csv" and (row.get("evidence_grade") or "").strip() in {"A", "B", "C"}:
                empty = [c for c in CROP_SCORED_NEEDS if not (row.get(c) or "").strip()]
                if empty:
                    errors.append(f"{where}: grade {row['evidence_grade']} but {', '.join(empty)} empty. "
                                  "Fill them from a source, or set evidence_grade to D.")
    return errors


def main(data_dir=DATA):
    data_dir = Path(data_dir)
    src = data_dir / "sources.csv"
    known = set()
    if src.exists():
        with src.open(newline="", encoding="utf-8-sig") as f:
            known = {(r.get("source_id") or "").strip() for r in csv.DictReader(f)}
    errors, checked = [], 0
    for path in sorted(data_dir.glob("*.csv")):
        if path.name in LEGACY:
            continue
        if path.name not in SCHEMAS:
            errors.append(f"{path.name}: unknown file. Add its columns to docs/DATABASE.md and scripts/check_data.py first.")
            continue
        errors += check_file(path, known)
        checked += 1
    for e in errors:
        print("PROBLEM:", e)
    print(f"\nChecked {checked} files: {'all good' if not errors else f'{len(errors)} problem(s) to fix'}.")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else DATA))
