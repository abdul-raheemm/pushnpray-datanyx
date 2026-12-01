# Cropwise

*From white crust to green crop.*

Cropwise helps farmers, nutrition programmes and agriculture departments decide **which salt-tolerant crop to grow on salt-affected land**, **whether it pays**, **whether it feeds people**, and **how sure we are**. Every number shows its range, its source and an evidence grade.

Hackathon: AgroTech track, Problem Statement **1802, "Blue-Green Agriculture: Putting Salt-Tolerant Crops on India's Salty Lands"**. Team Cropwise. First region: **Gujarat** (2.22 Mha salt-affected, about a third of India's 6.73 Mha; ICAR-CSSRI 2017).

---

## Live links

| # | Page | Link | For |
|---|------|------|-----|
| 1 | **Farmer page** (voice: Gujarati / Hindi / English) | https://cropwise-farmer.sydraheem01.workers.dev/ | Coastal farmers, on a phone |
| 2 | **Classic dashboard** | https://cropwise-farmer.sydraheem01.workers.dev/dashboard/ | Departments, researchers, nutrition programmes |
| 3 | **Cropwise World** (3D salt-land survey) | https://cropwise-farmer.sydraheem01.workers.dev/world/ | Demos, planners, a district at a glance |

Health check: https://cropwise-farmer.sydraheem01.workers.dev/api/health returns `{"ok":true,"ai":true,"voice":true}` when the AI and voice keys are set.

**Backup copies (no AI, no voice):** classic https://claude.ai/artifact/Uaehweu1aqxAuB2KMPSeFZ · World https://claude.ai/artifact/PrZEKi1wPVBiiPu3ELTJDp. Use these only if the Worker is down.

### How the three links connect

```text
                 data/*.csv  (every number sourced, dated, graded A–E; checked by scripts/check_data.py)
                      │
                      ▼
        Cropwise engine: Python cropwise/  ⇄  app/prototype/engine.js  (same maths, parity-tested)
                      │
          scripts/build_dashboard.py bakes engine.js + one JSON data bundle into each page
                      │
     ┌────────────────┼──────────────────────────┐
     ▼                ▼                          ▼
 Farmer page      Classic dashboard          Cropwise World
   /               /dashboard/                 /world/
     │                │                          │
     └────────────────┴──────────┬───────────────┘
                                 ▼
          ONE Cloudflare Worker: cropwise-farmer (app/farmer)
            • serves all three pages from app/farmer/public/
            • POST /api/voice, /api/understand   → Sarvam speech + translate → Workers AI fills the form (farmer page)
            • POST /api/ai/answer|explain|brief  → Workers AI, every number checked against the facts (both dashboards)
            • rate limits: 12/min per phone, 60/min per connection; stores nothing
```

- **One engine, one data bundle, three views.** All three pages run the same engine on the same data in the browser, so a crop's profit for Kachchh at 6–10 dS/m is the same number on all three.
- **One host.** All three are on the same Worker and domain, so one `wrangler deploy` updates all of them.
- **What differs is the audience:** the farmer page gives the top crops in plain words and speech. The classic dashboard shows the charts, sources, back-test and Community hall nutrition board. The World shows the same district as a 3D model with landmarks (soil lab, mandi, weather, drainage, research station, community hall).
- **Cross-links:** each page links to the other two. Classic dashboard: "3D World ↗ · Farmer page ↗" under the Cropwise name. World: "Dashboard ↗ · Farmer ↗" in the top-right bar (hidden on screens narrower than 1340 px to keep the bar on one row). Farmer page: "Dashboard (officials) · 3D World" in the menu (English only: page names, not advice). Links from the dashboards always open the live Worker pages, also from the claude.ai backups.
- **AI only on the Worker links:** Ask Cropwise, the district brief and why-this-rank need the Worker's `/api/ai/*` routes, so they are hidden on the claude.ai backups.

---

## What it does

| Problem statement asks for | Where Cropwise answers it |
|---|---|
| Soil salinity | Yield curve per crop (FAO threshold + slope), saline and sodic handled separately |
| Climate and water | NASA POWER rainfall per district; rain-fed water check (FAO crop water need vs rain) |
| Crop adaptability | Crops ranked per district, soil and season; each with an evidence grade A–E |
| Economic returns | 5,000 Monte Carlo seasons: bad / typical / good-year profit (P10 / P50 / P90) and chance of a loss |
| Market opportunities | Gujarat market prices (CEDA / Agmarknet, 2022–25) and MSP; tornado chart of what moves profit |
| Nutritional benefits | Community hall board: food crops ranked by iron, protein and zinc (IFCT 2017) |
| Uncertainty and limitations | Ranges, not single numbers; "insufficient data" instead of guesses; limitations section; back-test against published field trials |
| Coastal farmers | Voice page in Gujarati and Hindi; crop cards, growing tips, nearest KVK and seed source |
| Government departments | District map of salt-affected land, reclaim-vs-switch (drainage cost and payback), report |

**Scored crops today:** G Cot 23 and CSC-057 (desi cotton), KRL wheat (grade B), mustard CS 52 (grade E estimate). Ten other crops, including the halophytes Salicornia and Suaeda, are listed with the reason they can't be scored yet.

## Tech stack

| Part | Technology |
|---|---|
| Data | CSV files in `data/` (no database), one `sources.csv` for every citation |
| Engine | Python 3.11 (`cropwise/`: numpy, scipy) and a JavaScript port (`engine.js`) kept equal by `tests/test_parity.py` |
| Pages | Plain HTML/JS built from templates; Plotly charts; three.js for the World |
| Hosting | Cloudflare Workers (free tier): static assets + API routes |
| Voice | Sarvam (speech-to-text and translation, Gujarati/Hindi/English) |
| AI | Cloudflare Workers AI, English only, with a number check on every reply |

---

## Get started

**Requirements:** Python 3.11+, Git. Node.js only for the parity/build tests, Wrangler deploys and the AI eval (on Windows PowerShell use `npx.cmd`).

```text
git clone https://github.com/abdul-raheemm/pushnpray-datanyx.git
cd pushnpray-datanyx
pip install -r requirements.txt
git config core.hooksPath scripts/hooks      # blocks commits that contain keys, passwords or .env
python scripts/check_data.py                 # every data file valid
python -m pytest -q                          # all tests pass (175 at last count)
```

**Open the dashboards locally:**
```text
python scripts/build_dashboard.py
python -m http.server 8765 -d app/prototype
```
Then open http://localhost:8765/ (classic) or http://localhost:8765/world_index.html (World). AI and voice are off locally unless you run the Worker.

**Run the Worker locally (farmer page + AI + voice):**
```text
cd app/farmer
npx.cmd wrangler dev
```
Voice needs `SARVAM_API_KEY` in `app/farmer/.dev.vars` (gitignored). Never put a key in a tracked file.

**Deploy (lead only):**
```text
python scripts/build_dashboard.py
cd app/farmer
npx.cmd wrangler secret put SARVAM_API_KEY   # once
npx.cmd wrangler deploy
```
After a rebuild, also republish the two claude.ai backups from `app/prototype/dashboard.html` and `app/prototype/world.html`.

### Everyday commands

| Command | What it does | When |
|---|---|---|
| `python scripts/check_data.py` | Checks every CSV in `data/` (headers, sources, numbers, units) | After editing any data file |
| `python -m pytest -q` | All engine tests on fake data, plus the Python/JS parity test | Before every commit |
| `python scripts/build_dashboard.py` | Builds all pages from their templates: classic, World and farmer page, into `app/prototype/` and `app/farmer/public/` | After data, engine.js or template changes; commit the output |
| `python scripts/export_json.py` | Builds `app/prototype/data/*.json` from `data/` | After data changes |
| `python scripts/fetch_climate.py` | Downloads NASA POWER climate per district HQ → `data/climate_gujarat.json` | When district coordinates change |
| `node scripts/ai_eval.mjs <url>` | 20-question AI check (traps, off-topic, number check) against `wrangler dev` or the live site | Before a demo, after AI prompt changes |

Edit `*.template.html`, `engine.js`, `world.js`, `ai.js`, `hall.js` and `app/farmer/src/*`. **Never edit the built files** (`dashboard.html`, `index.html`, `world.html`, `world_index.html`, `app/farmer/public/**/index.html`); the build overwrites them.

### Try the engine in Python
```python
from cropwise.data import load_all
from cropwise.models import SiteInput
from cropwise.recommend import recommend

ds = load_all()                                   # fake test crops: load_all("tests/fixtures") with district "Alpha"
site = SiteInput("Kachchh", "saline", ece_low_dsm=6, ece_high_dsm=10, season="kharif")
rec = recommend(site, ds)
for r in rec.ranked:
    print(r.crop, r.score, r.sim.p10_rs_ha, r.sim.p50_rs_ha, r.sim.p90_rs_ha, r.sim.prob_loss)
for d in rec.dropped:
    print("left out:", d.crop_id, d.detail)
```
- **Errors only for invalid input,** each with a message (unknown district, salinity low above high, unknown soil type, data that fails `check_data.py`).
- **Missing data is never guessed.** A crop without numbers is "left out" as "insufficient data"; reclaim vs switch returns `status = "insufficient_data"` with what's missing.
- **Same input, same answer:** the simulation is seeded.

---

## Folder structure
```text
.
├── README.md
├── AGENTS.md              # rules for every AI tool and teammate (CLAUDE.md imports it)
├── CLAUDE.md              # handoff: where things stand, next steps
├── .env.example           # env var names only, never real keys
├── docs/                  # source of truth
│   ├── CONTEXT.md         # one-screen summary (read first)
│   ├── PITCH.md           # judges' notes: problem, market, demo script, proof points, limits
│   ├── PRD.md             # scope and acceptance criteria
│   ├── UX_FLOWS.md        # classic dashboard, World and farmer page flows
│   ├── ARCHITECTURE.md    # components, folder rules, data flow
│   ├── API.md             # engine contract, Worker routes, external APIs
│   ├── DATABASE.md        # data files and their rules (no DB server)
│   ├── DATA_RETRIEVAL.md  # how to collect sourced data (cards + prompts)
│   ├── DESIGN_SYSTEM.md   # look and feel, uncertainty display
│   ├── SECURITY.md        # secrets, env vars, privacy
│   ├── TESTING.md         # tests, back-test, demo checklist
│   ├── CODE_STYLE.md
│   ├── DECISIONS.md       # decision log (append only)
│   └── team/              # TEAM.md tracker + one context file per teammate
├── data/                  # CSVs (+ climate JSON) the engine reads, every row sourced
├── cropwise/              # engine: Python package, no UI code
├── app/prototype/         # classic + World dashboards: templates, engine.js, world.js, ai.js, hall.js, img/
├── app/farmer/            # Cloudflare Worker: farmer page template, src/ (worker.js, ai_server.js), public/ (built pages)
├── scripts/               # check_data, build_dashboard, export_json, build_prices, fetch_climate, ai_eval.mjs, hooks/
├── tests/                 # pytest; fixtures/ = TEST ONLY fake data
├── research/              # input material, not truth (see research/README.md)
├── requirements.txt
└── pyproject.toml
```

## Data and honesty rules
- **No database.** Data is CSV in `data/`, versioned in git and baked into the pages at build time. Nothing a user enters is stored on our side.
- **Never invent a number.** Each value has a source URL, an access date and an evidence grade (A–E; E = labelled estimate). Otherwise it shows "insufficient data".
- **Ranges, not points,** with units in column names (`_dsm`, `_t_ha`, `_rs_ha`).
- **Saline ≠ sodic.** Saline thresholds are never applied to sodic soil without saying so.
- **No machine-translated advice.** Farmer-facing Gujarati and Hindi text is pre-written (still marked DRAFT until a native reader reviews it). AI replies are English only and must pass the number check.

## Known limitations
- Gujarat only, using the 15 **old** districts of the 2017 CSSRI table; new districts are mapped to their parent.
- Prices are **Gujarat state averages**, not district mandi prices. Costs are 2011–13 surveys adjusted by CPI (grade C).
- Four crops scored; halophytes (Salicornia, Suaeda) lack yield and price data.
- The back-test has 4 published trials, **1 independent** of the data the model was built from (it overlaps).
- No field- or village-level salinity map exists publicly; the tool asks for the farmer's soil reading or observations.
- Gujarati and Hindi page text is a draft until reviewed; voice is tested with generated clips and the lead's phone, not yet with field speakers.

## Read next
1. [AGENTS.md](AGENTS.md): rules for people and AI tools in this repo.
2. [docs/CONTEXT.md](docs/CONTEXT.md): the one-screen overview.
3. [docs/PITCH.md](docs/PITCH.md): what to say to judges, with sources.
4. [docs/team/TEAM.md](docs/team/TEAM.md): who owns what.
5. Helping with data? [docs/DATA_RETRIEVAL.md](docs/DATA_RETRIEVAL.md), then `python scripts/check_data.py`.
