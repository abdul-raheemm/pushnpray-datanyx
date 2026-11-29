# Decisions (append only; reopen only with the team lead)

| # | Date | Decision | Why | By |
| - | ---- | -------- | --- | -- |
| 1 | 2026-11-28 | Demo region and voice language: **Gujarat**, Gujarati only | Largest salt-affected state share; one language is feasible | Team |
| 2 | 2026-11-28 | **Rules + Monte Carlo engine**, not a trained ML model | Sparse trial data; ML would overfit and couldn't be defended | Team |
| 3 | 2026-11-28 | **Fresh engine**; teammate docs (SaltiCrop AI, SaltiGrow, lit review) are research input only | Clean, testable code | Team |
| 4 | 2026-11-28 | **Web app with mic** on the dashboard; no SMS; Telegram only as an optional fallback | DLT rules and cost; HTTPS mic is enough | Team |
| 5 | 2026-11-28 | About 6 voice inputs + **read-back** before running | STT + translation errors compound | Team |
| 6 | 2026-11-28 | Advice uses **pre-written, reviewed Gujarati templates**; only farmer input is machine-translated | Avoid wrong advice | Team |
| 7 | 2026-11-28 | **Free tiers** where possible | Hackathon budget | Team |
| 8 | 2026-11-28 | Submission = **PPT + working demo** | Brief | Team |
| 9 | 2026-11-28 | Data lives in CSVs under `data/`; no DB server | Speed, transparency | Proposed (Syed to confirm) |
| 10 | 2026-11-28 | Repo layout and engine contract as in ARCHITECTURE.md / API.md | Parallel work without clashes | Proposed (Syed to confirm) |
| 11 | 2026-11-28 | Dashboard demo = **HTML/JS prototype** (`app/prototype/`) in a light-green glass style, real data + tagged SAMPLE crop parameters; bubble map on a schematic outline | Closer to the reference design, fastest for the demo; Streamlit stays an option for the engine-backed app | Syed
| 12 | 2026-11-28 | Dashboard covers **Gujarat only** | Data depth over breadth; matches the voice page | Syed |
| 13 | 2026-11-28 | Engine = **Python `cropwise/` + JSON export**; page keeps a small JS copy of `ry()`/`simulate()` checked against Python | Testable engine, keeps the static glass dashboard | Syed |
| 14 | 2026-11-28 | Nutrition per ha = **energy, protein, iron, zinc** (IFCT 2017) | Covers what nutrition programmes track | Syed |
| 15 | 2026-11-28 | In scope: **reclaim vs switch, government impact planner, market panel, climate panel** | Officials' decisions need them | Syed |
| 16 | 2026-11-28 | Data is collected via `docs/DATA_RETRIEVAL.md` and validated by `scripts/check_data.py`; schemas live in `SCHEMAS` | Anyone can collect with their AI tool without breaking files | Syed |
| 17 | 2026-11-28 | Engine uses **numpy, scipy, pandas** (not plain Python) | Faster simulation, fitted distributions, easier data joins | Syed |
| 18 | 2026-11-28 | Crops ranked by a **weighted multi-criteria score** (profit, loss risk, nutrition, evidence) with presets and user weights | Officials weigh income vs nutrition vs risk differently | Syed |
| 19 | 2026-11-28 | **Sensitivity (tornado)** per crop: which input drives profit and risk | Shows officials what to fix (price support vs reclamation) | Syed |
| 20 | 2026-11-28 | Price = log-normal fitted from P10/P90; yield = PERT; browser reads 101-point quantile tables; Python/JS parity within 2% | Realistic bad years without a stats library in the browser | Syed |
| 21 | 2026-11-28 | Data rules moved to `cropwise/checks.py` (shared by checker and engine); `scripts/check_data.py` is a wrapper. Added: one row per key, season values, no negatives, prices > 0, exact reclamation items/units | One rulebook; data errors caught before the engine runs | Syed |
| 22 | 2026-11-28 | Python and JS both sample from the exported 101-point tables; parity = exact for rules and messages, within 2% of the P10–P90 spread for simulated values. The warnings module is `sensitive.py` (name clash with Python) | Keeps the browser and the engine in step | Syed |
| 23 | 2026-11-29 | Dashboard is one self-contained HTML built by `scripts/build_dashboard.py` (template + engine.js + JSON bundle inlined). Edit `dashboard.template.html` only | The shared link blocks outside fetches and file:// blocks local ones; one file works everywhere | Syed |
| 24 | 2026-11-29 | Second dashboard version "Cropwise World" (3D salt-land survey, `world.template.html` + `world.js`, Three.js 0.160 from jsDelivr) beside the classic one; same engine.js and data bundle; classic dashboard unchanged. Scene is illustration: shares follow CSSRI/NASA data, every number comes from the engine | A memorable demo without inventing data or risking the working dashboard | Syed |

| 25 | 2026-11-29 | New evidence grade **E (estimate)**: a crop may be scored from stated proxy rules (e.g. a close relative's FAO/Maas & Grattan slope, the stated tolerance limit as threshold, an MSP band when no market series exists). Every rule and input is written in the crop's notes with sources; E crops always rank after A–C crops and show a dashed badge. First use: mustard CS 52. The other 10 unscored crops were checked and could not be estimated honestly (reasons in crop_master notes) | Fills gaps without inventing numbers or letting guesses outrank evidence | Syed |
| 26 | 2026-11-29 | Farmer voice page = Cloudflare Worker `cropwise-farmer` (app/farmer): serves the page built from `farmer.template.html` (same engine.js + data) and `/api/voice` (Sarvam saaras:v4 translate + transcribe) and `/api/understand` (Workers AI llama-3.3-70b, JSON schema). AI only fills a fixed form, checked again by `clean()`; advice text comes from one Gujarati template block flagged REVIEWED=false until a Gujarati speaker signs off. Key only as Worker secret / .dev.vars | Mic and outside APIs are blocked in claude.ai pages; key must stay server-side; free tier | Syed |
| 27 | 2026-11-29 | AI features A-C (Ask Cropwise, district brief, why-this-rank) on Workers AI llama-3.3-70b. The page computes FACTS with its own engine (same numbers as on screen; also keeps the Worker under the free-plan CPU limit); the Worker's AI only words them; `checkNumbers` rejects any reply containing a number not in FACTS (one stricter retry, then a plain summary built from FACTS). English only (no machine-written advice for farmers). Dashboards also served by the Worker at /dashboard/ and /world/ where AI works; claude.ai links hide AI. Per-visitor limit 12 requests/min; no question logging. Eval: scripts/ai_eval.mjs, 20 questions incl. traps and off-topic | Useful AI without invented numbers; free tier | Syed |
| 28 | 2026-11-29 | Docs brought in line with what is built: the early Streamlit / Render / pages-and-services folder / Bhashini plan is superseded by the static pages + Cloudflare Worker (#11, #23, #24, #26, #27). #1 "Gujarati only" is widened: farmer page languages Gujarati + Hindi + English (Hindi and Gujarati text are drafts until reviewed). `tests/test_docs.py` fails if a doc points at a repo path that does not exist | One true picture for teammates and AI tools | Syed |
## Open (decide soon)
- District boundaries: old-district map vs dissolve (owner B)
- Voice go/no-go at about hour 11 (owner C)
- Salicornia: treat as grade D until sourced (CONTEXT §14)
