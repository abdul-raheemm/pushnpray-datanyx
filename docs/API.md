# API Contracts

Status: built (last updated 29 Nov 2026). Role A owns the engine contract; change it only via DECISIONS.md.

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
| `ranking.py` | `rank(results, weights)`, `PRESETS`, `CRITERIA` | Min-max scale profit (high), loss chance (low), nutrition index, evidence (A 1 / B 0.75 / C 0.5 / E 0.25); weighted 0–100 score with parts; grade E estimates always sort after A–C (DECISIONS #25). Presets: balanced, income, nutrition, low_risk (design choices) |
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
- `reclaim.compare` and `impact` are Python-only. The pages show drainage gains with `simulate()` at `min(target, your range)`, the same "after" as `reclaim.py`, plus a simple payback; back-test results come from the export.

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
| `seeds.json` | `seed_sources.csv` (farmer page) |
| `kvks.json` | `kvk_gujarat.csv` (farmer page, AI) |
| `practices.json` | `crop_practices.csv` (farmer page, AI) |

The JSON never contains NaN, and every `source_id` used exists in `sources.json`.

### 1.5 Browser AI helpers (`app/prototype/ai.js`, `CropwiseAI`)
`recommendFacts(E, D, site)`, `briefFacts`, `explainFacts(E, D, site, cropId)` build the FACTS sent to the Worker (district, ranked
crops with P10/P50/P90 and loss, crop facts, rain-fed check, drainage, left-out reasons, source titles). `fallback(facts)` writes the
plain summary shown when an AI reply fails the number check. `mountAsk`, `brief`, `explain` add the UI. Voice slot filling lives in the
Worker (§4), not in Python.

## 2. External services
| Service | Use | Status |
| ------- | --- | ------ |
| NASA POWER climatology | Monthly/annual rain and temperature per district HQ (`scripts/fetch_climate.py`, pre-fetched) | Used, no key |
| Ashoka CEDA Agmarknet portal | Gujarat monthly modal prices (saved tables in `research/market/` → `scripts/build_prices.py`) | Used for cotton and wheat; the portal was down on 29 Nov, so other crops have no market series |
| PIB MSP releases | MSP floor; MSP band for estimates | Used |
| Sarvam `POST https://api.sarvam.ai/speech-to-text` (`saaras:v4`, `mode=translate` / `transcribe`) | Farmer voice (Gujarati, Hindi, English) | Used; key = Worker secret; 30 s synchronous limit |
| Cloudflare Workers AI (`@cf/meta/llama-3.3-70b-instruct-fp8-fast`) | Voice form filling, Ask / brief / explain | Used; free daily allowance |
| Bhashini, data.gov.in Agmarknet API, ISRIC SoilGrids | (planned backups) | Not used |

Background on the data sources: `research/gujarat/GUJARAT_DATA_BRIEF.md` §6.

## 3. Error rules
- Engine: raise `ValueError` for invalid input (for example `ece_low > ece_high`). Never return made-up numbers.
- Worker: JSON `{"error": "..."}` with a plain message and status 400/405/413/429/5xx; the pages fall back to buttons or plain summaries.

## 4. Worker HTTP API (`app/farmer/src/worker.js`, live at https://cropwise-farmer.sydraheem01.workers.dev)
All `/api/*` POST routes share two limits: 12 requests per minute per device (`AI_LIMITER`, key = the page's random `x-cw-device` id, else the IP) and 60 per minute per connection (`IP_LIMITER`, IP). Nothing is stored.

| Route | Body | Returns |
|---|---|---|
| `GET /api/health` | – | `{ok, ai, voice}` (pages show AI features only when `ai` is true) |
| `POST /api/voice` | multipart `file` (≤ 1.5 MB audio), `lang` = gu-IN / hi-IN / en-IN (a hint only; the spoken language is detected) | `{heard, heard_en, spoken, slots}`; slots = district, place_said, soil_signs, water, water_salty, season, crop_now, crop_asked, land_size, land_unit (vigha / bigha / guntha / acre / hectare), ece, intent |
| `POST /api/understand` | `{text}` (≤ 600 chars, any language; Indian scripts are translated to English first) | `{text, text_en, slots}` (`text_en` empty when no translation was needed) |
| `POST /api/ai/intent` | `{question, choices: {districts, crops:[{id,name}]}}` | `{kind: farming/off_topic, district, soil, ece_low, ece_high, season, water, crop_ids, reply?}` |
| `POST /api/ai/answer` | `{question, facts}` (facts ≤ 24,000 chars) | `{checked: true, answer}` or `{checked: false, unknown}` |
| `POST /api/ai/explain` | `{facts}` (from `explainFacts`) | same as answer |
| `POST /api/ai/brief` | `{facts}` (from `briefFacts`) | `{checked: true, sections: {summary, best_options, risks, reclaim_or_switch, data_gaps}}` or `{checked: false}` |

Number check: every number in a reply must appear in `facts` (allowing simple rounding and 0–12 counts); otherwise one stricter retry,
then `checked: false` and the page shows `CropwiseAI.fallback(facts)`.
