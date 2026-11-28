# API Contracts

Status: proposal. Role A owns the engine contract; once someone builds on it, change it only via DECISIONS.md.

## 1. Engine (Python, `cropwise`)

Status: **built** (DECISIONS #17–22). Libraries: numpy, scipy, pandas (`requirements.txt`). Plain functions + frozen dataclasses, no UI imports. Tests: `python -m pytest -q` (TESTING.md §2).

### 1.1 How the parts fit
```text
data/*.csv ──► checks.py (rules) ──► data.py load_all() ──► Dataset
                                                    │
     recommend(site, ds, weights) ── gate ── simulate ── per_hectare ── rank ── sensitive
                                                    │
     tornado(crop, site) · compare(...) reclaim · district_impact(...) · backtest.run(...)
                                                    │
     scripts/export_json.py ──► app/prototype/data/*.json ──► app/prototype/engine.js (browser)
```

### 1.2 Modules
| Module | Public functions / constants | What it does |
|---|---|---|
| `checks.py` | `SCHEMAS`, `problems(dir)`, `main(dir)` | All data rules: exact headers, numbers, enums, `source_id` exists, one row per key, seasons, no negatives (prices > 0), reclamation item names + units, ranges low ≤ high. `scripts/check_data.py` is a thin wrapper |
| `models.py` | `SiteInput` (validates itself), `Dropped`, `SimResult`, `Nutrition`, `CropResult`, `Swing`, `SensitiveWarning`, `ReclaimResult`, `Impact`, `BacktestRow`, `Recommendation` | Data types passed between modules |
| `data.py` | `load_all(dir) -> Dataset`, `DataError` | Refuses data that fails `checks.py`; joins crop + price + cost + nutrition on `commodity`; districts = areas + `district_meta`. Missing values are `None`, never NaN |
| `units.py` | `q_ha_to_t_ha`, `rs_q_to_rs_t`, `lakh_ha_to_ha`, `t_to_100g_units` | Only place units are converted; negatives raise |
| `distributions.py` | `lognormal_from_quantiles`, `pert`, `uniform`, `quantile_table`, `sample` | Price log-normal from P10/P90, yield PERT(low, mid, high), cost uniform. 101-point tables at probabilities (i + 0.5)/101; `sample` maps uniform draws onto a table |
| `yield_model.py` | `relative_yield(ece, threshold, slope)` | Threshold-slope curve, 0–1, numbers or arrays |
| `gate.py` | `gate(site, crops) -> (kept, dropped)`, `SCORING_FIELDS` | Rules in order: soil type → insufficient data (grade D or any scoring field missing) → salinity/pH/ESP above limit → season (perennial fits all) → water (rain-only drops `water_need = high`). Plus caveats |
| `economics.py` | `simulate(crop, ece_low, ece_high, n=20000, seed=7, fixed_u=None, yield_factor=1)`, `crop_tables`, `INPUTS` | Vectorised Monte Carlo → P10/P50/P90 Rs/ha, loss chance, median harvest, all draws |
| `nutrition.py` | `per_hectare(crop, yield_t_ha)` | kcal, protein kg, iron g, zinc g per ha; `non_food` for non-food crops; missing → `None` |
| `ranking.py` | `rank(results, weights)`, `PRESETS`, `CRITERIA` | Min-max scale profit (high), loss chance (low), nutrition index, evidence (A 1 / B 0.75 / C 0.5); weighted 0–100 score with parts. Presets: balanced, income, nutrition, low_risk (design choices) |
| `sensitivity.py` | `tornado(crop, site, n, seed) -> tuple[Swing]` | Hold each input at its P10 then P90 (same seed for the rest); biggest P50 swing first |
| `sensitive.py` | `sensitive(site, fao_rows)` | FAO crops keeping < 90% yield at the site's highest ECe; never on sodic soil |
| `recommend.py` | `recommend(site, ds, weights=PRESETS["balanced"], n=20000, seed=7) -> Recommendation`, `LIMITATIONS` | The entry point. Unknown district raises; nothing scorable returns an empty `ranked` (not an error) |
| `reclaim.py` | `compare(site, usual, tolerant, reclamation, horizon_years=10, n, seed) -> ReclaimResult` | Saline: drainage to `target_ece_after_reclaim`. Sodic: gypsum; before it the usual crop gets `sodic_relative_yield_unreclaimed`. Returns cost after subsidy, gains, payback years (`None` = never pays back), totals over the horizon and `better` = reclaim / switch / unclear / neither. Missing data → `status = "insufficient_data"` with a `missing` list |
| `impact.py` | `district_impact(district, soil_type, adoption_pct, gain_rs_ha_yr, extra_t_ha=None, public_cost_rs_ha=0)` | District hectares of that soil × adoption → extra income, tonnes, public cost |
| `backtest.py` | `run(trials, crops)` | Predicted yield range at each trial's ECe vs published → overlaps / misses / cannot test (reason) |

### 1.3 Browser copy (`app/prototype/engine.js`)
- Exposes `CropwiseEngine` in the browser (or `require` in Node): `recommend`, `tornado`, `simulate`, `gate`, `rank`, `sensitive`, `perHectare`, `relativeYield`, `sampleTable`, `percentile`, `validateSite`.
- Reads `crops.json`, `sensitive.json` and `meta.json`. Presets, criteria, grade scores and limitations come from `meta.json`, so they are never written twice.
- Same rules, order and messages as Python. Random numbers: mulberry32, seeded.
- **Parity (`tests/test_parity.py`):**
  - Gate, warnings, caveats, yield curve, table sampling and percentiles match **exactly**.
  - Simulated values: P10/P50/P90 within **2% of the P10–P90 spread**, loss chance within **2 points**, score within **2 points**, the same ranking order.
- Reclaim, impact and back-test are not in JS yet. Port them when the dashboard needs them interactively (task #30).

### 1.4 Export (`python scripts/export_json.py`)
Writes `app/prototype/data/`:

| File | Contents |
|---|---|
| `crops.json` | Each crop with `seasons` and `tables` ({yield, price, cost}, 101 points), or `null` when a scoring field is missing |
| `districts.json` | District areas and meta |
| `sensitive.json` | FAO tolerance rows |
| `reclaim.json` | Reclamation items |
| `backtest.json` | Back-test results |
| `sources.json` | All sources |
| `meta.json` | Engine settings |

The JSON never contains NaN, and every `source_id` used exists in `sources.json`.

### 1.5 Voice helpers (`cropwise.voice`, not built)
```python
extract_slots(english_text: str) -> dict          # missing slots = None
observations_to_site(slots: dict) -> SiteInput    # sets approximate=True
```

## 2. External services
All clients live in `app/services/`, read keys from env, and fall back to a cache.

| Service | Use | Status |
| ------- | --- | ------ |
| NASA POWER `https://power.larc.nasa.gov/api/temporal/daily/point` | Climate per district (T2M, PRECTOTCORR...) | Pattern **verified**. Whether a key is needed is unclear: check the docs |
| Agmarknet via `https://api.data.gov.in/resource/{RESOURCE_ID}` | Mandi prices | **UNVERIFIED** resource ID. Fallback: Ashoka CEDA download → CSV cache |
| Sarvam | Gujarati STT (translate mode), TTS | Check current free credits and rates before relying on it |
| Bhashini | Free STT/translation/TTS backup | Needs registration: apply early |
| ISRIC SoilGrids | Texture, pH, OC | **UNVERIFIED** REST URL; no salinity data |

Full details and code samples: `research/gujarat/GUJARAT_DATA_BRIEF.md` §6.

## 3. Error rules
- Engine: raise `ValueError` for invalid input (for example `ece_low > ece_high`). Never return made-up numbers.
- Services: on failure, return the cached data plus `{"stale": True, "cached_at": date}`. The UI shows a banner.
