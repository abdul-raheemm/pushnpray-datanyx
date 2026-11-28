# Data (no database: CSV files in `data/`)

There is no DB server. The engine reads CSVs from `data/` and validates them on load (`cropwise/data.py`).

## 1. Conventions
- File names: `snake_case.csv`. Column names: `snake_case`, with the **unit as a suffix** (`_dsm`, `_t_ha`, `_rs_t`, `_rs_ha`, `_ha`, `_days`, `_pct`).
- Ranges use `_low` / `_mode` / `_high` columns. Don't put ranges as text in one cell.
- Dates are ISO `YYYY-MM-DD`.
- An empty cell means **unknown**. Never write 0 to mean unknown.
- Every row has `source_url`, `source_date`, `evidence_grade` (A/B/C/D) and `verified` (`yes` / `UNVERIFIED`).
- Unit conversion (q/ha → t/ha, lakh ha → ha, vigha → ha) happens only in `cropwise/units.py`.

## 2. Files
| File | Purpose | Owner | Status |
| ---- | ------- | ----- | ------ |
| `gujarat_salt_affected_by_district.csv` | District saline/sodic/total ha, old 15-district boundaries | A | Done (from CSSRI manual Table 2). `coastal_assumed` is our own guess, so verify it |
| `gujarat_area_estimates.csv` | Competing state totals for the range KPI | A | Done (from the data brief) |
| `crop_master.csv` | One row per crop × variety × soil type | A | Header only, fill from data brief §4 |
| `seed_sources.csv` | Verified "where to ask for seed" rows | D | Header only |
| `backtest_trials.csv` | Published trial results for the back-test | A | To create |
| `cache/` | Cached API responses (NASA POWER, prices) | B | To create |

## 3. `crop_master.csv` schema
| Column | Type | Notes |
| ------ | ---- | ----- |
| crop_id | str | slug, for example `desi_cotton_gcot23_saline` |
| crop, variety, scientific_name | str | |
| soil_type | saline / sodic / both | the gate uses this |
| ece_threshold_dsm, ece_slope_pct_per_dsm | float | Maas-Hoffman; note it if calibrated from only 2 points |
| ece_max_dsm | float | hard drop above this |
| ph_max, esp_max | float | sodic gate |
| water_need | low / medium / high | |
| season | kharif / rabi / zaid / perennial | |
| duration_days | int | |
| region_validated | str | where the trial was done |
| yield_low_t_ha, yield_high_t_ha | float | normal (non-stressed) yield |
| price_low_rs_t, price_mode_rs_t, price_high_rs_t | float | triangular |
| price_source, price_date | str | |
| cost_low_rs_ha, cost_high_rs_ha | float | |
| cost_source | str | |
| edible_fraction | float 0–1 | |
| energy_kcal_per_100g, protein_g_per_100g | float | nutrition |
| nutrition_source | str | |
| evidence_grade | A/B/C/D | |
| source_url, source_date | str | main agronomic source |
| verified | yes / UNVERIFIED | |
| notes | str | caveats |

**Engine rule:** a row with any of threshold, slope, yield, price or cost missing is **not scored**. It is returned as grade D, "insufficient data".

## 4. `seed_sources.csv` schema
`crop, variety, source_name, source_type (ICAR/NSC/state corp/KVK/SAU), district, contact, maps_url, last_verified, verified_by, notes`

Only rows with `last_verified` filled are shown.

## 5. Boundaries
The district table uses the **old 15-district** structure. Options (decision open, owner B):
1. Draw the map with old-district boundaries (best match to the data).
2. Dissolve current districts back into the old ones.

Never split an old district's number across new ones without a stated rule. Boundary sources: Data{Meet} (ODbL), GADM (check licence), OSM.

## 6. Adding data
1. Put the source in `research/` first, if it's new.
2. Add the row with all source columns.
3. Run `pytest tests/test_data.py` (it validates the schema).
4. Note it in your team file.
