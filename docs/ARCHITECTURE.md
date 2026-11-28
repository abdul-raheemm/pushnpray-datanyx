# Architecture

## 1. Overview
Modular monolith: one Streamlit app imports one plain Python engine package. Everything reads local CSVs, plus optional external APIs with cached fallbacks.

```text
Farmer (Gujarati voice, web mic)        Officials (dashboard)
        |                                      |
 STT (+ English translate)               location + soil inputs
        |                                      |
 slot extraction + read-back  ---------->  cropwise/ ENGINE
                                              1. saline vs sodic gate
                                              2. suitability gate
                                              3. yield response (threshold-slope)
                                              4. Monte Carlo net return
                                              5. nutrition per ha
                                              6. evidence grade + limits
                                                   |
                        +--------------------------+-----------------+
                        |                                            |
          Gujarati templates (text / audio)             Dashboard charts and map
          + crop info card + seed sources
```

**Why rules + Monte Carlo, not ML:** tolerance data is sparse and trial-based, so a trained model would overfit and couldn't be defended. (DECISIONS #2)

## 2. Stack
| Layer | Tech |
| ----- | ---- |
| Engine | Python 3.11+, NumPy, SciPy, pandas (`requirements.txt`); browser copy in `app/prototype/engine.js` |
| UI | Streamlit (multipage), Plotly |
| Voice | Browser mic (`st.audio_input` if available, else a recorder component; verify early), Sarvam STT/TTS, Bhashini as backup |
| Data | CSV in `data/` |
| External | NASA POWER (climate), Agmarknet via data.gov.in / Ashoka CEDA (prices) |
| Hosting | Streamlit Community Cloud or Render (HTTPS), GitHub |

## 3. Project structure
```text
cropwise/              # engine, no UI imports (details: docs/API.md §1)
├── __init__.py
├── checks.py          # data rules (SCHEMAS); scripts/check_data.py wraps it
├── models.py          # dataclasses passed between modules
├── units.py           # ALL unit conversions (q/ha, Rs/q, lakh ha...)
├── data.py            # pandas: load + validate CSVs, join on commodity
├── distributions.py   # log-normal / PERT fits, quantile tables (scipy)
├── yield_model.py     # relative_yield() (numpy)
├── gate.py            # saline/sodic + suitability gates
├── economics.py       # vectorised Monte Carlo net return
├── nutrition.py       # kcal, protein, iron, zinc per ha
├── ranking.py         # weighted multi-criteria score + presets
├── sensitivity.py     # what drives the risk (tornado)
├── sensitive.py       # sensitive crops already grown (not warnings.py: clashes with Python's module)
├── reclaim.py         # reclaim vs switch, payback
├── impact.py          # district impact planner
├── backtest.py        # model vs published trials
├── recommend.py       # recommend(): the public entry point
└── voice/             # slot extraction, observation→ECe mapping (later)
app/
├── Home.py            # dashboard (flow 1)
├── pages/
│   ├── 1_Farmer.py    # Gujarati voice page (flow 2)
│   ├── 2_Data_quality.py
│   └── 3_Backtest.py
├── templates/gu/      # reviewed Gujarati text templates
└── services/          # external API clients + cache (sarvam, nasa_power, agmarknet)
data/                  # see DATABASE.md
tests/
```
This is the target layout. Create files when you need them.

## 4. Dependency rules
- `cropwise/` never imports `streamlit` or `app/`.
- `app/` calls the engine only through `cropwise.recommend()` and the loaders (see API.md).
- Network calls live only in `app/services/` and always have a cached-CSV fallback.
- Unit conversions happen only in `cropwise/units.py`.
- Gujarati farmer-facing text comes only from `app/templates/gu/`.

## 5. Data flow (dashboard)
1. The user sets inputs → 2. the app builds a `SiteInput` → 3. `recommend(site)` → 4. the engine loads the crop table, gates, simulates → 5. it returns ranked `CropResult`s plus dropped crops with reasons → 6. the app renders the table and charts.

Prototype page (`app/prototype/`): the same steps run in the browser through `engine.js`. `scripts/build_dashboard.py` inlines `engine.js` and the exported JSON bundle into `dashboard.template.html`, giving one self-contained `index.html` (no fetches, so it works from a file, a static host or the shared link).

## 6. Data flow (voice)
Audio → Sarvam STT (translate to English) → `cropwise.voice.extract_slots(text)` → missing-slot questions → Gujarati read-back → confirm → `observations_to_site()` → `recommend()` → template fill → text (+ TTS).

## 7. Performance
5,000 draws × about 15 crops should be vectorised in NumPy (target under 2 s). Cache data loading with `st.cache_data`.

## 8. Failure scenarios
| Failure | Behaviour |
| ------- | --------- |
| Sarvam down / credits out | Switch to Bhashini, else menu buttons |
| NASA POWER / Agmarknet down | Cached CSV + banner with the cache date |
| Crop row missing a field | Grade D, not scored, shown as "insufficient data" |
| Mic blocked | Menu buttons |
| Deployed app down at demo | Pre-recorded backup video |
