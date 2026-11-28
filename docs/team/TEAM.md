# Team Tracker: Cropwise

Edit only your own rows; one row per line keeps git merges clean. Times are IST. Hour 0 = 28 Nov, 15:30.

## Timeline
| Hour | Clock (approx.) | Goal |
| ---- | --------------- | ---- |
| 0–1 | Sat 15:30–16:30 | Scope, crop table schema, Bhashini + Sarvam signup, start Gujarati recordings |
| 1–7 | –22:30 | Engine end to end (Gujarat), dashboard skeleton, crop table filled |
| 7–11 | –02:30 | Nutrition, back-test, other regimes, **voice go/no-go** |
| 11–16 | –07:30 | Voice flow, templates, info cards, seed table verified |
| 16–18 | –09:30 | Integration, bugs, limitations copy |
| 18–19.5 | –11:00 | Rehearse, record backup, **submit by about 11:17 Sun** |

## Members and ownership
Roles: **A** Data & engine · **B** Dashboard · **C** Voice & farmer UI · **D** Content & verification. Assign by skills.

| Name | Role | Owns | Context file |
| ---- | ---- | ---- | ------------ |
| Syed Abdul Raheem (lead) | TBD | decisions, integration, deploy | [syed.md](syed.md) |
| Afifa Begum | TBD | | [afifa.md](afifa.md) |
| Irfana Tabassum | TBD | | [irfana.md](irfana.md) |
| Mohd Kareemullah | TBD | | [kareemullah.md](kareemullah.md) |

Area → role: `cropwise/`, `data/crop_master.csv`, `tests/` → A · `app/` (except Farmer page) → B · `app/pages/1_Farmer.py`, `cropwise/voice/`, `app/services/sarvam*` → C · `app/templates/gu/`, `data/seed_sources.csv`, `research/`, deck → D.

## Task board
Status: `todo` · `doing` · `review` · `done` · `blocked`

| # | Task | Role | Owner | Status | Depends on | Notes |
| - | ---- | ---- | ----- | ------ | ---------- | ----- |
| 1 | Repo structure + requirement docs | lead | Syed | review | | this branch |
| 2 | Sign up for Bhashini + Sarvam; check credits | C | | todo | | apply early |
| 3 | Fill `crop_master.csv` for Gujarat (6–10 crops) from data brief §4 | A | | todo | | no source = no row |
| 4 | `relative_yield` + `simulate_net_return` + tests | A | | todo | | API.md |
| 5 | Gate (saline/sodic, water, season) + `recommend()` | A | | todo | 3, 4 | |
| 6 | Dashboard prototype (HTML/JS): KPIs, map, regions, recommender, sources, back-test | B | Syed | done | | app/prototype/; now runs on real data (task 30) |
| 7 | Ranked crop table + detail view | B | | todo | 5 | DESIGN_SYSTEM §4 |
| 8 | Nutrition values per crop (sourced) | D | | todo | 3 | |
| 9 | Back-test CSV + tab | A | | todo | 5 | TESTING §3 |
| 10 | Record 15–20 Gujarati test sentences | C/D | | todo | | needs Gujarati speaker |
| 11 | Voice go/no-go (hour 11) | C | | todo | 10 | log in DECISIONS |
| 12 | Slot extraction + read-back + Farmer page | C | | todo | 5, 11 | |
| 13 | Gujarati templates + glossary (reviewed) | D | | todo | | |
| 14 | Seed sources: phone 3–5, fill CSV | D | | todo | | verified rows only |
| 15 | Data quality + limitations panel | B | | todo | 5 | PRD §10 |
| 16 | Deploy (HTTPS) + secrets | lead | Syed | todo | 6 | |
| 17 | Update deck with screenshots + backup video | D | | todo | 7 | |
| 18 | Fix teammate-doc issues (research/README) | D | Syed | review | | 3 fixed/verified, 1 needs a browser check of the policy brief PDF |
| 19 | Data retrieval kit (playbook, templates, checker) | lead | Syed | review | | docs/DATA_RETRIEVAL.md |
| 20 | Fill `crop_master.csv` | A | Kareemullah + Syed | done (partial data) | 19 | 14 crops; 3 scorable (G Cot 23, CSC-057, KRL wheat); 11 grade D, gaps in notes |
| 21 | Fill `fao_tolerance.csv` | A | Kareemullah + Syed | done | 19 | 17 rows; FAO has no numbers for castor, chickpea, sesame, banana, mango, kallar grass; bajra/cumin/mustard not listed |
| 22 | Fill `prices_gujarat.csv` (CEDA download → P10/P50/P90) | B/D | Syed | partial | 19 | cotton + wheat via scripts/build_prices.py; others pending (CEDA unstable; not needed until those crops have tolerance data) |
| 23 | Fill `costs_gujarat.csv` | D | Syed | done (grade C) | 19 | desi cotton from ICAR G Cot 23 economics; wheat/castor/mustard from 2012-13 survey; CPI-AL adjusted. Replace with current CACP/DES when found |
| 24 | Fill `nutrition.csv` (IFCT 2017) | D | Kareemullah + Syed | done | 19 | 7 foods; edible fraction set for wheat, bajra; dill/Salicornia not in IFCT |
| 25 | Fill `reclamation.csv` | A | Syed | partial | 19 | drainage done (CSSRI 2024/2016); gypsum items unavailable (CSSRI manual host down) |
| 26 | Fill `district_meta.csv` | B | Kareemullah | partial | 19 | coordinates, region, coastal done; mandis empty |
| 27 | Add Gujarat trials to `backtest_trials.csv` | A | Kareemullah | done | 19 | 4 trials; only coastal G Cot 23 is independent of calibration |
| 28 | Climate fetch script (NASA POWER) | B | | todo | | how: card 11 |
| 29 | Python engine `cropwise/` + JSON export + tests (numpy/scipy/pandas, ranking, sensitivity, reclaim, impact, back-test) + `engine.js` | A | Syed | review | real data 20–25 | built on branch feat/engine; docs/API.md §1 |
| 30 | Dashboard: load real JSON; add reclaim, impact, markets, climate | B | Syed | doing | 29 | real data + engine.js + climate + presets done (build_dashboard.py); reclaim, impact, markets next |

## Blockers (anyone adds, owner clears)
- [ ] Gujarati speaker needed for templates, glossary and recordings. Who?
- [ ] Judging rubric? Share it if one exists.

## Daily standup line (paste on each check-in)
`[time] [name]: did X, doing Y, blocked on Z`

## Submission checklist
- [ ] Demo path works on the deployed link
- [ ] README with setup + screenshots
- [ ] Deck final (`Cropwise_Team_Deck.pptx`)
- [ ] Backup demo video
- [ ] Submitted before about 11:17 IST Sun 29 Nov
