"""Build the JSON bundle the dashboard reads: data/*.csv -> app/prototype/data/*.json.

Run from the repo root:  python scripts/export_json.py
Re-run whenever a CSV in data/ changes, then commit the JSON.
"""
import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cropwise.backtest import run as run_backtest  # noqa: E402
from cropwise.checks import DATA  # noqa: E402
from cropwise.data import _read_schema, _records, load_all  # noqa: E402
from cropwise.distributions import TABLE_SIZE  # noqa: E402
from cropwise.economics import INPUTS, crop_tables  # noqa: E402
from cropwise.gate import SCORING_FIELDS, seasons  # noqa: E402
from cropwise.ranking import CRITERIA, GRADE_SCORE, PRESETS  # noqa: E402
from cropwise.recommend import LIMITATIONS, SOURCE_FIELDS  # noqa: E402
from cropwise.sensitive import WARN_BELOW  # noqa: E402

OUT = ROOT / "app" / "prototype" / "data"
BROWSER_DRAWS = 5000
SEED = 7


def crop_entry(crop):
    """A crop with its 101-point tables when every scoring field is present (else tables = null)."""
    scorable = all(crop[f] is not None for f in SCORING_FIELDS)
    tables = {k: [round(float(v), 4) for v in t] for k, t in crop_tables(crop).items()} if scorable else None
    return {**crop, "seasons": sorted(seasons(crop)), "tables": tables}


def climate(data_dir):
    """data/climate_gujarat.json from scripts/fetch_climate.py, or None if it has not been fetched yet."""
    path = Path(data_dir) / "climate_gujarat.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def farmer_tables(data_dir):
    """Display-only tables for the farmer page: seed sources, district KVKs, crop practices."""
    return {f"{name}.json": _records(_read_schema(Path(data_dir), f"{csv}.csv")) for name, csv in
            (("seeds", "seed_sources"), ("kvks", "kvk_gujarat"), ("practices", "crop_practices"))}


def bundle(ds, clim=None, data_dir=None):
    per_district = clim["districts"] if clim else {}
    return {
        "crops.json": [crop_entry(c) for c in ds.crops],
        "districts.json": [{**d, "climate": per_district.get(name)} for name, d in ds.districts.items()],
        "sensitive.json": ds.fao,
        "reclaim.json": list(ds.reclamation.values()),
        "backtest.json": [asdict(r) for r in run_backtest(ds.trials, ds.crops)],
        "sources.json": list(ds.sources.values()),
        "meta.json": {
            "inputs": INPUTS, "table_size": TABLE_SIZE, "draws": BROWSER_DRAWS, "seed": SEED,
            "criteria": CRITERIA, "presets": PRESETS, "grade_score": GRADE_SCORE, "warn_below": WARN_BELOW,
            "scoring_fields": SCORING_FIELDS, "source_fields": SOURCE_FIELDS, "limitations": LIMITATIONS,
            "climate": None if clim is None else {k: clim[k] for k in ("source_id", "period", "accessed", "units")},
        },
        **(farmer_tables(data_dir) if data_dir is not None else {}),
    }


def export(data_dir=DATA, out_dir=OUT):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written = {}
    for name, payload in bundle(load_all(data_dir), climate(data_dir), data_dir).items():
        text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        (out_dir / name).write_text(text, encoding="utf-8")
        written[name] = len(text.encode("utf-8"))
    return written


if __name__ == "__main__":
    for name, size in export().items():
        print(f"wrote {OUT.relative_to(ROOT) / name}  ({size:,} bytes)")
