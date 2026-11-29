# Cropwise

*From white crust to green crop.*

Cropwise helps decide which salt-tolerant crop to grow on salt-affected land, whether it pays and whether it feeds. Each result shows its uncertainty and an evidence grade.
Hackathon: AgroTech track, Problem Statement 1802 ("Blue-Green Agriculture"). Team Cropwise.

**Live demo:** https://cropwise-farmer.sydraheem01.workers.dev (farmer page, Gujarati / Hindi / English) ·
[/dashboard/](https://cropwise-farmer.sydraheem01.workers.dev/dashboard/) (classic) ·
[/world/](https://cropwise-farmer.sydraheem01.workers.dev/world/) (3D). AI features (Ask Cropwise, district brief, why-this-rank) work there.

## Start here
0. **Once per clone:** `git config core.hooksPath scripts/hooks`. This turns on the check that blocks commits containing API keys, passwords or `.env` files.
1. Read [AGENTS.md](AGENTS.md). It holds the rules for people and AI tools in this repo.
2. Read [docs/CONTEXT.md](docs/CONTEXT.md) for the one-screen overview.
3. Read [docs/team/TEAM.md](docs/team/TEAM.md) to see who is doing what right now.
4. **Helping with data?** Start at [docs/DATA_RETRIEVAL.md](docs/DATA_RETRIEVAL.md). Pick a file, paste the prompt into your AI tool, check the numbers, then run `python scripts/check_data.py`.

## Folder structure
```text
.
├── AGENTS.md              # rules for every AI tool and teammate (CLAUDE.md points here)
├── README.md
├── .env.example           # env var names only, never real keys
├── docs/                  # requirement docs = source of truth
│   ├── CONTEXT.md         # one-screen summary (read first)
│   ├── PRD.md             # what we build, scope, acceptance criteria
│   ├── UX_FLOWS.md        # classic dashboard, Cropwise World and farmer page flows
│   ├── DATA_RETRIEVAL.md  # how to collect sourced data (cards + prompts)
│   ├── DESIGN_SYSTEM.md   # look and feel, uncertainty display
│   ├── ARCHITECTURE.md    # components, folder rules, data flow
│   ├── DATABASE.md        # data files, crop master table schema
│   ├── API.md             # engine contract + external APIs
│   ├── SECURITY.md        # secrets, env vars, privacy
│   ├── CODE_STYLE.md
│   ├── TESTING.md         # tests, back-test, demo checklist
│   ├── DECISIONS.md       # decision log (append only)
│   └── team/
│       ├── TEAM.md        # tracker: owners, task board, blockers
│       ├── _TEMPLATE.md
│       └── <member>.md    # one context file per teammate
├── research/              # input material, not code
│   ├── README.md          # index + how to add research
│   ├── gujarat/           # region research (data brief)
│   ├── plans/             # planning docs
│   ├── market/            # saved CEDA monthly price tables
│   ├── voice/             # Gujarati voice test sentences (draft)
│   └── teammates/         # earlier teammate docs (need fixes, see index)
├── data/                  # CSVs (+ climate JSON) the engine reads, every row sourced
├── cropwise/              # engine: Python package, no UI code (docs/API.md §1)
├── scripts/               # check_data, export_json, build_dashboard, build_prices, fetch_climate, ai_eval.mjs, hooks/pre-commit
├── app/prototype/         # classic + World dashboards (templates, engine.js, world.js, ai.js, data/*.json)
├── app/farmer/            # Cloudflare Worker: farmer page, /api/voice, /api/ai/*, hosts both dashboards
├── tests/                 # pytest; fixtures/ = TEST ONLY fake data
├── requirements.txt       # numpy, scipy, pandas, pytest
└── pyproject.toml         # pytest settings
```

## Running the engine

**Setup (once):**
```text
pip install -r requirements.txt
git config core.hooksPath scripts/hooks
```
Use Python 3.11 or newer. Node.js is needed for the JS tests, Wrangler and the AI eval (on Windows PowerShell use `npx.cmd`).

**Everyday commands (from the repo root):**

| Command | What it does | When |
|---|---|---|
| `python scripts/check_data.py` | Checks every CSV in `data/` (headers, sources, numbers, units) | After editing any data file |
| `python -m pytest -q` | Runs all engine tests on fake data, plus the Python/JS parity test | Before every commit |
| `python scripts/export_json.py` | Builds `app/prototype/data/*.json` for the dashboard from `data/` | After data changes; commit the JSON |
| `cd app/farmer; npx.cmd wrangler dev` / `npx.cmd wrangler deploy` | Runs / deploys the farmer voice page (Cloudflare Worker). Rebuild first with build_dashboard.py | After farmer page or worker changes |
| `node scripts/ai_eval.mjs <url>` | 20-question AI check (traps, off-topic, number check) against local `wrangler dev` or the live site. Run `python scripts/export_json.py` first | Before a demo / after AI prompt changes |
| `python scripts/build_dashboard.py` | Builds both dashboard versions from their templates: classic `dashboard.html` / `index.html` and 3D `world.html` / `world_index.html` (self-contained, engine + real data) | After data, engine.js or template changes; commit the output |
| `python scripts/fetch_climate.py` | Downloads NASA POWER climate for each district HQ → `data/climate_gujarat.json` | When district coordinates change (needs internet) |

**Try it in Python:**
```python
from cropwise.data import load_all
from cropwise.models import SiteInput
from cropwise.recommend import recommend

ds = load_all()                                   # fake test crops: load_all("tests/fixtures") with district "Alpha"
site = SiteInput("Ahmadabad", "saline", ece_low_dsm=6, ece_high_dsm=10, season="kharif")
rec = recommend(site, ds)
for r in rec.ranked:
    print(r.crop, r.score, r.sim.p10_rs_ha, r.sim.p50_rs_ha, r.sim.p90_rs_ha, r.sim.prob_loss)
for d in rec.dropped:
    print("left out:", d.crop_id, d.detail)
```
With the real data, four crops are scored (G Cot 23, CSC-057, KRL wheat, and mustard CS 52 as a grade E estimate); the rest are listed as "left out" with reasons.

**What to expect:**
- **Errors only for invalid input,** each with a message. Examples: an unknown district, salinity low above high, a soil type that isn't saline/sodic/unknown, or data that fails `check_data.py`.
- **Missing data is never guessed.** A crop without numbers appears under "left out" as "insufficient data", and reclaim vs switch returns `status = "insufficient_data"` with a list of what's missing.
- **Same input, same answer:** the simulation is seeded.

More detail: [docs/API.md](docs/API.md) §1 (modules), [docs/TESTING.md](docs/TESTING.md) (tests), [docs/DATABASE.md](docs/DATABASE.md) (data rules).
