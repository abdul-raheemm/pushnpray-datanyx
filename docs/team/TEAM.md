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

Area → role: `cropwise/`, `data/`, `tests/` → A · `app/prototype/` (dashboards) → B · `app/farmer/` (farmer page, voice, AI Worker), `app/prototype/ai.js` → C · farmer-page text review, `data/seed_sources.csv`, `data/kvk_gujarat.csv`, `research/`, deck → D.

## Task board
Status: `todo` · `doing` · `review` · `done` · `blocked`

| # | Task | Role | Owner | Status | Depends on | Notes |
| - | ---- | ---- | ----- | ------ | ---------- | ----- |
| 1 | Repo structure + requirement docs | lead | Syed | review | | this branch |
| 2 | Sign up for Sarvam; check credits | C | Syed | done | | Bhashini dropped; key is a Worker secret |
| 3 | Fill `crop_master.csv` for Gujarat (6–10 crops) from data brief §4 | A | Kareemullah + Syed | done | | see #20 |
| 4 | `relative_yield` + `simulate_net_return` + tests | A | Syed | done | | API.md §1 |
| 5 | Gate (saline/sodic, water, season) + `recommend()` | A | Syed | done | 3, 4 | |
| 6 | Dashboard prototype (HTML/JS): KPIs, map, regions, recommender, sources, back-test | B | Syed | done | | app/prototype/; now runs on real data (task 30) |
| 7 | Ranked crop table + detail view | B | Syed | done | 5 | classic + World |
| 8 | Nutrition values per crop (sourced) | D | Kareemullah + Syed | done | 3 | see #24 |
| 9 | Back-test CSV + tab | A | Kareemullah + Syed | done | 5 | 4 trials |
| 10 | Record 15–20 Gujarati test sentences | C/D | Syed | partial | | 18 draft sentences (research/voice/); tested with Sarvam-generated clips; native recordings still needed |
| 11 | Voice go/no-go (hour 11) | C | Syed | done | 10 | go (DECISIONS #26) |
| 12 | Slot extraction + read-back + Farmer page | C | Syed | done | 5, 11 | app/farmer/ (Worker), live |
| 13 | Gujarati templates + glossary (reviewed) | D | | review | | drafts in GU_TEXT / HI_TEXT (app/farmer/farmer.template.html); need native reviewers, then set REVIEWED |
| 14 | Seed sources: phone 3–5, fill CSV | D | Syed | partial | | 5 developer rows + 11 KVKs from official pages; none phone-verified; 7 districts lack a KVK |
| 15 | Data quality + limitations panel | B | Syed | done | 5 | |
| 16 | Deploy (HTTPS) + secrets | lead | Syed | done | 6 | https://cropwise-farmer.sydraheem01.workers.dev |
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
| 28 | Climate fetch script (NASA POWER) | B | Syed | done | | scripts/fetch_climate.py |
| 29 | Python engine `cropwise/` + JSON export + tests (numpy/scipy/pandas, ranking, sensitivity, reclaim, impact, back-test) + `engine.js` | A | Syed | done | real data 20–25 | docs/API.md §1 |
| 30 | Dashboard: load real JSON; add reclaim, impact, markets, climate | B | Syed | partial | 29 | real data, climate, presets, drainage (World), Mandi panel done; impact planner UI not built |
| 31 | Cropwise World (3D) version of the dashboard | B | Syed | done | 30 | app/prototype/world.*; DECISIONS #24 |
| 32 | Estimates (grade E) for unscored crops | A | Syed | done | | mustard CS 52 scored; 10 crops not estimable (reasons in crop_master notes); DECISIONS #25 |
| 33 | Farmer page: crop info, seed/KVK by area, Google Maps, menu, Gujarati/English/Hindi | C | Syed | done | 12 | live |
| 34 | AI: Ask Cropwise, district brief, why-this-rank + eval | C | Syed | done | 29 | DECISIONS #27; scripts/ai_eval.mjs |
| 36 | Explainability (both dashboards), World hover labels, World look + palette | B | Syed | done | 31 | DECISIONS #29–#32; open: one accent green across pages |
| 37 | Community hall nutrition board (livelihood + nutrition programmes), classic + World | B/D | Syed | done | 36 | app/prototype/hall.js; DECISIONS #33; open: real hall schedules, mustard edible share |
| 35 | Real phone-mic test with a native Gujarati speaker | C/D | | todo | 13 | |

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
