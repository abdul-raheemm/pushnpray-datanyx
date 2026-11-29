# Data (no database: CSV files in `data/`)

There is no DB server. The engine reads CSVs from `data/`. `scripts/check_data.py` validates them before every commit.

> **Collecting data? Use [DATA_RETRIEVAL.md](DATA_RETRIEVAL.md).** It has a step-by-step card and a copy-paste AI prompt for every file below.

## 1. Conventions
- **Names:** files are `snake_case.csv`. Columns are `snake_case`, with the **unit as a suffix** (`_dsm`, `_t_ha`, `_rs_t`, `_rs_ha`, `_100g`, `_days`, `_pct_per_dsm`).
- **Ranges:** use `_low` / `_high` columns (or `p10/p50/p90` for prices). Never put a range as text in one cell.
- **Dates:** ISO `YYYY-MM-DD`.
- **Unknown values:** an empty cell means unknown. Never write 0 to mean unknown.
- **Sources:** every row has a `source_id` that exists in `sources.csv`, plus `source_page` and `accessed` where the file has them.
- **Joins:** files join on `commodity` (crop_master ↔ prices, costs, nutrition) and `district_old_unit` (district files).
- **Units:** the engine converts units only in `cropwise/units.py`. Collectors convert to the column's unit and note the original in `notes`.

## 2. Files
The exact column lists live in `cropwise/checks.py` (`SCHEMAS`) and in each card of DATA_RETRIEVAL.md.

The checker also enforces:
- one row per key (`commodity` in prices, costs and nutrition; `crop_id`; `source_id`; `item`; `district_old_unit`; FAO `crop`);
- `season` is one or more of kharif, rabi, zaid, perennial, separated by `;`;
- numbers are never negative (except lat/lon), and prices are above 0;
- reclamation items and units are exact (see 3a).

| File | Purpose | Feeds (dashboard part) | Owner | Status | How to fill |
| ---- | ------- | ---------------------- | ----- | ------ | ----------- |
| `gujarat_salt_affected_by_district.csv` | District saline/sodic/total ha, old 15 districts | map, bars, KPIs | A | Done (CSSRI Table 2) | — |
| `gujarat_area_estimates.csv` | Competing state totals | KPI range | A | Done | — |
| `sources.csv` | Every source: id, title, url, type, accessed | all | D | 35 rows | [card 1](DATA_RETRIEVAL.md) |
| `crop_master.csv` | Crops: salt tolerance, yield, season, grade | gate, yield curve, crop detail | A | 14 crops: 3 scored (B), 1 estimate (E, mustard CS 52), 10 grade D with reasons in notes | [card 2](DATA_RETRIEVAL.md) |
| `crop_water.csv` | FAO season water need (mm) per commodity | rain-fed water check (dashboard) | A | 2 rows (cotton, wheat) | — |
| `kvk_gujarat.csv` | Krishi Vigyan Kendras with official contacts, mapped to old district units | farmer page: where to ask | A | 11 rows (8 of 15 districts) | — |
| `crop_practices.csv` | Sourced growing practices (seed rate, spacing, maturity…), kind = recommendation or farmer_practice | farmer page: growing tips | A | 10 rows | — |
| `fao_tolerance.csv` | FAO threshold/slope for common crops | warnings, reclaim vs switch | A | 17 rows (some rating-only) | [card 3](DATA_RETRIEVAL.md) |
| `prices_gujarat.csv` | Mandi price P10/P50/P90, MSP | economics, market panel | B/D | 3 rows: cotton, wheat (CEDA, B), mustard (MSP band, E) | [card 4](DATA_RETRIEVAL.md) |
| `costs_gujarat.csv` | Cost of cultivation Rs/ha | economics, reclaim vs switch | D | 4 rows (grade C, CPI-AL adjusted) | [card 5](DATA_RETRIEVAL.md) |
| `nutrition.csv` | kcal, protein, iron, zinc per 100 g | nutrition per ha | D | 9 rows (IFCT 2017) | [card 6](DATA_RETRIEVAL.md) |
| `reclamation.csv` | Gypsum, drainage, subsidy (long format) | reclaim vs switch, impact planner | A | 7 items: drainage cost, years, target ECe filled; gypsum items empty (no data) | [card 7](DATA_RETRIEVAL.md) |
| `district_meta.csv` | HQ lat/lon, region, coastal, mandis | map, district profile, markets | B | 15 rows: HQ coordinates, region, coastal; mandis empty | [card 8](DATA_RETRIEVAL.md) |
| `backtest_trials.csv` | Published trials with ECe + yield | back-test | A | 4 trials (1 independent of calibration) | [card 9](DATA_RETRIEVAL.md) |
| `seed_sources.csv` | Verified seed contacts | seed list (optional) | D | 5 rows (developer institutes, from official pages; not phone-verified) | [card 10](DATA_RETRIEVAL.md) |
| `climate_gujarat.json` | NASA POWER monthly normals | climate panel | B | Done (scripts/fetch_climate.py, 2001–2025) | [card 11](DATA_RETRIEVAL.md) |

## 3. Engine rules tied to the data
- **Scoring:** a crop is scored only if `crop_master` has threshold, slope and yield, **and** its `commodity` has a price row and a cost row. Otherwise it is shown as grade D, "insufficient data". The checker refuses an A–C or E crop row that is missing threshold, slope, yield or source. Grade E (estimate) rows must state every proxy rule and its source in `notes` (DECISIONS #25).
- **Saline vs sodic:** `soil_type` drives the gate. Never apply saline thresholds to sodic soil without saying so.
- **Nutrition:** only crops with `is_food = yes` and a nutrition row get a per-hectare figure. Non-food crops are labelled "non-food".

## 3a. `reclamation.csv` items (exact names and units)
| item | unit | applies_to | Used for |
|---|---|---|---|
| `gypsum_requirement` | t/ha | sodic | gypsum cost |
| `gypsum_price` | Rs/t | sodic | gypsum cost |
| `gypsum_subsidy` | % (0–100) | sodic | cost after subsidy |
| `subsurface_drainage_cost` | Rs/ha | saline | drainage cost |
| `years_to_reclaim` | years | both | when gains start |
| `target_ece_after_reclaim` | dS/m | saline | salinity after drainage |
| `sodic_relative_yield_unreclaimed` | fraction (0–1) | sodic | usual crop's yield on unreclaimed sodic soil |

## 4. `seed_sources.csv`
`source_type` is one of ICAR, NSC, state corp, KVK or SAU. Only rows with `last_verified` filled are shown. Use institution contacts only.

## 5. Boundaries
The district table uses the **old 15-district** structure. The map uses bubbles at district HQs (DECISIONS #11). Never split an old district's number across new districts without a stated rule.

## 6. Adding data
1. Follow the card for your file in [DATA_RETRIEVAL.md](DATA_RETRIEVAL.md).
2. Add any new source to `sources.csv`.
3. Run `python scripts/check_data.py` until it says "all good".
4. Note what you added in your team file, under "Data I added".

**Adding a brand-new file:** add its columns to `SCHEMAS` in `cropwise/checks.py`, to this page, and to a new card in DATA_RETRIEVAL.md, all in the same commit.
