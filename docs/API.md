# API Contracts

Status: proposal. Role A owns the engine contract; once someone builds on it, change it only via DECISIONS.md.

## 1. Engine (Python, `cropwise`)

Status: planned (DECISIONS #17–20). Libraries: **numpy, scipy, pandas** (see `requirements.txt`). Each module is plain functions plus dataclasses, with no UI imports.

### 1.1 How the parts fit
```text
data/*.csv ──► data.py (pandas: load, validate via check_data, join on commodity)
                 │
                 ▼
        recommend(site, ds) ──► gate.py ──► yield_model.py ──► economics.py ──► nutrition.py
                 │                                                (numpy Monte Carlo)
                 ├──► ranking.py   (#1 weighted multi-criteria score)
                 ├──► sensitivity.py (#2 what drives the risk)
                 ├──► warnings.py  (sensitive crops already grown)
                 ├──► reclaim.py / impact.py (reclaim vs switch, district impact)
                 ▼
        Recommendation ──► scripts/export_json.py ──► app/prototype/data/*.json ──► engine.js (browser)
```

### 1.2 Modules
| Module | Main functions | What it does |
|---|---|---|
| `units.py` | `q_ha_to_t_ha`, `rs_q_to_rs_t`, `lakh_ha_to_ha`, `t_to_100g_units` | The only place units are converted. Negative input raises `ValueError` |
| `data.py` | `load_all(data_dir) -> Dataset` | pandas: runs `scripts/check_data.py` first, loads every CSV, joins crop + price + cost + nutrition on `commodity`, attaches `source_id`s |
| `distributions.py` | `lognormal_from_quantiles(p10, p90)`, `pert(low, mode, high)`, `quantile_table(dist, n=101)` | **#3.** Price is log-normal fitted from the price file's P10/P90 (μ = mean of the logs, σ = (ln P90 − ln P10) / 2.563); yield is PERT(low, mid, high); cost is uniform(low, high); ECe is uniform(site range). Uses scipy.stats |
| `yield_model.py` | `relative_yield(ece, threshold, slope)` | Threshold-slope curve, vectorised with numpy, clipped to 0–1 |
| `gate.py` | `gate(site, crops) -> (kept, dropped)` | In order: soil type (sodic never uses saline-only rows), grade D or missing price/cost → `insufficient_data`, ECe low > `ece_max_dsm` → `above_tolerance`, season, water. Every drop has a reason |
| `economics.py` | `simulate(crop, ece_lo, ece_hi, n=20000, seed=7) -> SimResult` | **#3.** numpy vectorised: draw ECe, yield × relative_yield, price, cost → net Rs/ha. Returns P10/P50/P90, `prob_loss`, `draws` (for the histogram) |
| `nutrition.py` | `per_hectare(crop, yield_t_ha) -> Nutrition` | kcal, protein kg, iron g, zinc g per ha = yield × 10,000 (100 g units per t) × edible_fraction × value per 100 g. Non-food → `non_food=True`; missing → `None`, never 0 |
| `ranking.py` | `score(results, weights) -> list[Scored]`, `PRESETS` | **#1.** Criteria: profit P50 (higher better), loss chance (lower better), nutrition index (mean of the 4 nutrients, each scaled 0–1 across crops), evidence (A 1.0, B 0.75, C 0.5). Min-max scale each criterion across the kept crops, then a weighted sum gives a 0–100 score with each criterion's contribution. Presets: Balanced, Income, Nutrition, Low risk. Non-food crops score 0 on nutrition, labelled |
| `sensitivity.py` | `tornado(crop, site, ds) -> list[Swing]` | **#2.** One at a time: hold each input (salinity, yield, price, cost) at its own P10, then P90, while the others vary. Record the change in P50 profit and in loss chance. Sorted by size of swing (for the tornado chart) |
| `warnings.py` | `sensitive(site, fao_rows) -> list[Warning]` | FAO crops losing > 10% yield at the site's ECe. Saline or unknown soil only |
| `reclaim.py` | `compare(site, usual_crop, tolerant_crop, ds) -> ReclaimResult` | Reclaim cost (gypsum for sodic, drainage for saline) vs the yearly gain → payback years, or "never pays back"; vs switch gain |
| `impact.py` | `district_impact(district, option, adoption_pct, ds) -> Impact` | Saline/sodic ha × adoption → ha benefiting, extra tonnes, extra Rs (from P50), public cost |
| `backtest.py` | `run(trials, ds) -> list[BacktestRow]` | Predicted yield range at the trial's ECe vs published → overlaps / misses / cannot test |
| `recommend.py` | `recommend(site, ds, weights=PRESETS["balanced"]) -> Recommendation` | The single entry point: gate → simulate → nutrition → ranking → warnings. Sensitivity is computed on request for one crop |

### 1.3 Data types
```python
@dataclass
class SiteInput:
    district: str                 # old 15-district name, as in the data CSVs
    soil_type: str                # "saline" | "sodic" | "unknown"
    ece_low_dsm: float
    ece_high_dsm: float
    ph: float | None = None
    esp_pct: float | None = None
    water_source: str | None = None   # "well" | "canal" | "rain"
    season: str | None = None         # "kharif" | "rabi"
    approximate: bool = False         # True when derived from farmer observations

@dataclass
class CropResult:
    crop_id: str; crop: str; variety: str; commodity: str
    p10_rs_ha: float; p50_rs_ha: float; p90_rs_ha: float
    prob_loss: float                  # 0–1
    rel_yield_low: float; rel_yield_high: float   # at ece_high / ece_low
    nutrition: Nutrition | None
    evidence_grade: str
    score: float; score_parts: dict[str, float]   # from ranking.py
    caveats: list[str]
    source_ids: list[str]

@dataclass
class Dropped:
    crop_id: str
    reason: str   # "wrong_soil_type" | "insufficient_data" | "above_tolerance" | "season" | "water"

@dataclass
class Recommendation:
    site: SiteInput
    ranked: list[CropResult]          # sorted by score, high to low
    dropped: list[Dropped]
    warnings: list[Warning]
    limitations: list[str]
```

### 1.4 Browser copy (`app/prototype/engine.js`)
- The browser runs a light version so sliders respond instantly: yield curve, simulation (5,000 draws), weighted ranking and sensitivity.
- Python does the heavy work ahead of time. `export_json.py` writes, per crop, **101-point quantile tables** for price, yield and cost. JS draws a random 0–1 number and reads the table (linear interpolation), so it needs no statistics library and still uses the same fitted distributions.
- **Parity rule:** for the same inputs, JS and Python must agree within 2% on P50 and within 2 percentage points on loss chance (`tests/test_parity.py`).

### 1.5 Export (`scripts/export_json.py`)
Writes `app/prototype/data/`:
- `crops.json`: per crop, the tolerance, quantile tables, nutrition, grade, `source_ids`
- `districts.json`: areas, meta, climate
- `sensitive.json`, `reclaim.json`, `prices.json`, `backtest.json`, `sources.json`

Every number keeps its `source_id`.

### 1.6 Voice helpers (`cropwise.voice`, later)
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
