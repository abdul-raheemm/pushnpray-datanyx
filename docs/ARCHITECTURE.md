# Architecture

Last updated: 29 Nov 2026. This file describes what is built. Decisions behind it: `docs/DECISIONS.md`.

## 1. Overview
One Python engine (`cropwise/`) is the source of truth. Its data and rules are exported to JSON and mirrored by a small
browser engine (`app/prototype/engine.js`, checked against Python by `tests/test_parity.py`). Three static pages run that
browser engine on embedded data; one Cloudflare Worker serves the pages and adds voice and AI.

```text
data/*.csv ──► cropwise/ (checks, load, gate, simulate, rank, reclaim, impact, back-test)   ◄── tests/ (pytest)
     │                       │
     │            scripts/export_json.py ──► bundle (crops, districts, sources, meta, seeds, KVKs, practices…)
     │                       │
     └──────────► scripts/build_dashboard.py: template + engine.js (+ world.js, ai.js, hall.js) + bundle → one HTML file each
                             │
     ┌───────────────────────┼──────────────────────────────┐
     ▼                       ▼                              ▼
 Classic dashboard      Cropwise World (3D)            Farmer page (Gujarati / English / Hindi)
 app/prototype/         app/prototype/world.*          app/farmer/farmer.template.html
 dashboard.template     Three.js survey block           menu-first + mic, crop info, seed/KVK by area
     │                       │                              │
     └──── served by the Cloudflare Worker `cropwise-farmer` (app/farmer/) ────┘
            /            farmer page          /dashboard/   classic      /world/   3D
            /api/voice   Sarvam speech-to-text → Workers AI form filling
            /api/ai/*    Ask Cropwise · district brief · why-this-rank (AI words page-computed facts; numbers checked)
```

**Why rules + Monte Carlo, not ML:** tolerance data is sparse and trial-based, so a trained model would overfit and couldn't be defended (DECISIONS #2).
**Why one HTML file per page:** claude.ai links block outside fetches and `file://` blocks local ones, so data and engine are embedded (DECISIONS #23).

## 2. Stack
| Layer | Tech |
| ----- | ---- |
| Engine | Python 3.11+, NumPy, SciPy, pandas (`requirements.txt`); browser copy `app/prototype/engine.js` |
| Pages | Plain HTML/JS built from templates; Plotly 2.35 (classic charts), Three.js 0.160 (World) + optional add-ons from the same pinned CDN path (RoundedBoxGeometry, EffectComposer, RenderPass, SSAOPass, OutputPass, ShaderPass, tilt-shift shaders), Google Fonts |
| Server | Cloudflare Worker `cropwise-farmer` (`app/farmer/wrangler.jsonc`): static assets + `/api/*`, rate limiters `AI_LIMITER` (per device) and `IP_LIMITER` (per connection) |
| Voice | Browser MediaRecorder → Sarvam `saaras:v4` speech-to-text (translate + transcribe) → Workers AI form filling |
| AI | Workers AI `@cf/meta/llama-3.3-70b-instruct-fp8-fast` (JSON mode for forms and briefs) |
| Data | CSV in `data/` (checked by `cropwise/checks.py`), NASA POWER climate JSON |
| Hosting | Cloudflare Workers free plan: https://cropwise-farmer.sydraheem01.workers.dev ; claude.ai links for the two dashboards (no AI there) |

## 3. Project structure
```text
cropwise/                 # engine, no UI code (docs/API.md §1)
data/                     # sourced CSVs + climate JSON (docs/DATABASE.md)
scripts/
├── check_data.py         # data rules (wraps cropwise/checks.py)
├── export_json.py        # data/ → app/prototype/data/*.json
├── build_dashboard.py    # templates → all built pages (classic, World, farmer, Worker copies)
├── build_prices.py       # CEDA monthly tables → data/prices_gujarat.csv (+ MSP-band estimates)
├── fetch_climate.py      # NASA POWER → data/climate_gujarat.json
├── ai_eval.mjs           # 20-question AI evaluation against a running Worker
└── hooks/pre-commit      # blocks commits that look like secrets
app/prototype/            # dashboards (edit *.template.html, engine.js, world.js, ai.js; the rest is built)
├── dashboard.template.html → dashboard.html (claude.ai link) + index.html
├── world.template.html     → world.html (claude.ai link) + world_index.html
├── engine.js · world.js · ai.js · hall.js   (hall.js = community hall nutrition board, both dashboards)
├── img/                    # crop photos (Wikimedia Commons) + credits.csv; build embeds them in the dashboard, copies them to farmer/public/img
└── data/*.json           # exported bundle (for tests and the AI eval)
app/farmer/               # Cloudflare Worker
├── wrangler.jsonc        # name, assets, AI binding, rate limit
├── farmer.template.html  # farmer page source → public/index.html
├── src/worker.js         # routes: /api/health, /api/voice, /api/understand, /api/ai/*
├── src/ai_server.js      # AI prompts, intent cleaning, number check
└── public/               # built: index.html, dashboard/index.html, world/index.html
research/                 # input material (not code); research/voice/ = Gujarati test sentences
tests/                    # pytest; fixtures/ = TEST ONLY fake data
```

## 4. Dependency rules
- `cropwise/` never imports UI code. Unit conversions only in `cropwise/units.py`.
- Pages never invent numbers: every figure comes from the embedded bundle through `engine.js`.
- The Worker never sees a key in a page: `SARVAM_API_KEY` is a Worker secret (`.dev.vars` locally).
- The AI only words facts the page computed; `checkNumbers` (`app/farmer/src/ai_server.js`) rejects any reply with a number not in those facts.
- Farmer-facing text comes only from the text sets in `farmer.template.html` (`GU_TEXT`, `EN_TEXT`, `HI_TEXT`); Gujarati and Hindi are drafts until reviewed (`REVIEWED = false`).
- Edit templates and source files only; built files are overwritten by `scripts/build_dashboard.py`.

## 5. Data flow (dashboards)
1. The user sets district, soil, salinity range, pH/ESP, water, season, priority.
2. `CropwiseEngine.recommend(site, data, weights)` gates crops, simulates 5,000 seasons each (seeded), ranks them.
3. The page renders ranked crops, dropped crops with reasons, warnings, charts. Grade E estimates always rank after A–C.

## 6. Data flow (farmer voice)
Audio (≤ 25 s) → `POST /api/voice` → Sarvam translate (English) + transcribe with language "unknown" (detected; any Sarvam language)
→ Workers AI fills a fixed form → `clean()` keeps only allowed values → the page fills its menu answers → read-back → engine → advice cards.
Typed text uses `POST /api/understand` (Indian scripts translated to English by Sarvam first, then the same form filling).
New district names with one old parent are mapped in code (`NEW_DISTRICTS` in worker.js, DECISIONS #34).

## 7. Data flow (AI features)
Ask: `POST /api/ai/intent` (question → district, soil, salinity, season, water, crops) → the page builds FACTS with its engine
(`app/prototype/ai.js`) → `POST /api/ai/answer` → AI reply → number check (one stricter retry) → reply, or the page's plain summary.
Brief and why-this-rank skip the intent step (`/api/ai/brief`, `/api/ai/explain`). Facts are computed in the page because the free
Worker plan allows only ~10 ms CPU per request, and so the AI's numbers match the screen exactly.

## 8. Failure behaviour
| Failure | Behaviour |
| ------- | --------- |
| Sarvam down / credits out (402) | Clear message; the menu buttons still work |
| Workers AI cannot fill the form | Empty form; the page's own context is used |
| AI reply has a number not in the facts | One stricter retry, then a plain summary built from the facts |
| Too many requests | 429 "wait a minute" (12 per minute per device, 60 per connection) |
| Three.js / WebGL unavailable (World) | Message + the plots list still works |
| World look add-ons fail to load, phone, or slow GPU (< ~18 fps) | Scene draws without bevels / AO / tilt-shift (`#scene[data-post]` says which) |
| Page opened from a claude.ai link | AI buttons hidden (`/api/health` not reachable) |
| Crop row missing a field | Grade D, not scored, shown as "insufficient data" |
| Mic blocked | Menu buttons |
| Deployed site down at demo | claude.ai dashboard links + backup recording |
