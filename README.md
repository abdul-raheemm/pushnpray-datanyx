# Cropwise

*From white crust to green crop.*

Cropwise helps decide which salt-tolerant crop to grow on salt-affected land, whether it pays and whether it feeds. Each result shows its uncertainty and an evidence grade.
Hackathon: AgroTech track, Problem Statement 1802 ("Blue-Green Agriculture"). Team Cropwise.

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
│   ├── UX_FLOWS.md        # dashboard + Gujarati voice flows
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
│   └── teammates/         # earlier teammate docs (need fixes, see index)
├── data/                  # CSVs the engine reads (every row sourced)
├── cropwise/              # engine: plain Python package, no UI code
├── app/                   # Streamlit dashboard + voice page
└── tests/
```
