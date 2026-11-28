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

## Open (decide soon)
- District boundaries: old-district map vs dissolve (owner B)
- Voice go/no-go at about hour 11 (owner C)
- Salicornia: treat as grade D until sourced (CONTEXT §14)
