# Product Requirements: Cropwise

Status: built for the demo, last updated 29 Nov 2026 (status per feature below). Sources: `docs/CONTEXT.md` and `research/plans/final_plan_blue_green_agriculture.md`.

## 1. Overview
- **Product:** Cropwise. *From white crust to green crop.*
- **One line:** for a plot of salt-affected land, rank the salt-tolerant crops and halophytes that fit, show whether each pays (as a range), whether it feeds (nutrition per ha), and where to ask for seed, all with honest evidence grades.
- **Type:** decision-support web app: classic dashboard, 3D Cropwise World, and a farmer voice page (Gujarati / Hindi / English).
- **Live:** https://cropwise-farmer.sydraheem01.workers.dev (`/dashboard/`, `/world/`).
- **Hackathon:** AgroTech track, PS 1802, "Blue-Green Agriculture: Putting Salt-Tolerant Crops on India's Salty Lands".
- **Deadline:** about 11:17 IST, Sun 29 Nov 2026 (approximate).
- **Deliverables:** a deployed working demo, `Cropwise_Team_Deck.pptx` (already exists), and the sourced crop master table.

## 2. Problem
- Gujarat has about 2.22 Mha of salt-affected land (ICAR-CSSRI; other sources give 2.1 to 2.23 Mha). That is about one-third of India's 6.73 Mha.
- Existing tools answer "can this crop survive here?" They don't answer whether it pays, whether it feeds, or where to get seed. They also hide how thin the evidence is.
- Farmers don't know their ECe or pH, so forms that ask for these numbers fail them.

## 3. Goals
- **Primary:** a credible, explainable crop recommendation for a Gujarat location, with net return P10/P50/P90, probability of loss, nutrition per ha and an evidence grade.
- **Secondary:** a Gujarati voice entry for farmers, a seed-access list, and a back-test against published trials.

## 4. Users
| User | Needs | Pain points |
| ---- | ----- | ----------- |
| Coastal / inland farmer (Gujarat) | What to grow, whether it pays, where to get seed, in Gujarati, without lab numbers | Low literacy in technical terms; failed crops on salty land |
| Livelihood and nutrition programmes | Compare crops on income and food value | Tools ignore nutrition |
| Government departments | District-level picture, priorities | Scattered data, old boundaries |
| Researchers | Sources, grades, limitations | False precision in other tools |

## 5. User stories
- As a farmer, I want to describe my land by speaking Gujarati, so that I get advice without knowing ECe.
- As a farmer, I want the app to read back what it understood, so that a mishearing doesn't give me wrong advice.
- As an official, I want to pick a district and soil inputs and see ranked crops with return ranges, so that I can plan support.
- As a programme officer, I want nutrition per ha next to income, so that I can choose crops that feed families.
- As a community hall organiser, I want a plain nutrition board for my area and season, so that I can run an awareness programme (built: DECISIONS #33).
- As a researcher, I want every number linked to a source and grade, so that I can check it.
- As any user, I want to see where data is missing, so that I don't trust a guess.

## 6. Core features
### F1. Suitability engine (must)
**Status:** Built.
- Inputs: location (district), soil type (saline / sodic / unknown), ECe range (dS/m), pH / ESP if known, water source, season.
- Steps: saline-vs-sodic gate → suitability gate (tolerance, water, season) → threshold-slope yield response.
- **Acceptance:** sodic and saline inputs give different crop lists; a crop above its tolerance is dropped and the reason is shown; a crop with missing data is shown as grade D "insufficient data", never scored.

### F2. Economics (must)
**Status:** Built.
- Monte Carlo over salinity range, yield (PERT), price (log-normal fitted from mandi P10/P90) and cost: 20,000 draws in Python, 5,000 in the browser.
- **Acceptance:** output gives P10, P50 and P90 net return in Rs/ha plus the probability of loss; a fixed seed gives reproducible output; price and cost show their source and date.

### F2a. Weighted ranking (must)
**Status:** Built (presets; custom weights in the engine, not in the UI).
- Score each crop 0–100 on profit, loss risk, nutrition and evidence; presets (Balanced, Income, Nutrition, Low risk) plus custom weights.
- **Acceptance:** changing the preset re-ranks instantly; each score shows its parts; non-food crops score 0 on nutrition, with a label.

### F2b. What drives the risk (should)
**Status:** Built.
- Per crop, a tornado chart of how salinity, yield, price and cost each swing P50 profit and loss chance.
- **Acceptance:** sorted by swing size; a fixed input shows no swing.

### F3. Nutrition per hectare (must)
**Status:** Built (food crops with IFCT rows).
- Edible yield × nutrient content (energy, protein, iron, zinc; IFCT 2017). Nutrient content is sourced per row.
- **Acceptance:** shown next to economics; missing content shows "insufficient data".

### F4. Dashboard (must)
**Status:** Built: classic dashboard (bubble map instead of a choropleth) + Cropwise World.
- KPI tiles, district choropleth (saline / sodic toggle), top-districts bar, ranked crop table, data-quality panel. See UX_FLOWS flow 1.
- **Acceptance:** each number on screen has a source tooltip or link; old-district boundaries are labelled.

### F5. Evidence and limitations (must)
**Status:** Built (grades A–E).
- Grade A to D on every crop-location result, plus a plain-language caveat.
- **Acceptance:** the limitations panel lists the items in section 10.

### F6. Back-test (should)
**Status:** Built (4 trials, 1 independent).
- Compare engine output with published trials (for example G Cot 23 at Dhandhuka) and report the misses.
- **Acceptance:** a chart or table of predicted vs published values.

### F7. Info cards + "where to ask for seed" (should)
**Status:** Built on the farmer page (crop info, KVKs for 8 districts, developer institutes, Google Maps).
- Gujarati crop cards; a verified seed-source table with a last-verified date; labelled "ask here, availability not guaranteed".
- **Acceptance:** only verified rows are shown; no stock, prices or delivery promises.

### F8. Gujarati voice page (could, time-boxed, has a fallback)
**Status:** Built (Sarvam + Workers AI; Gujarati, Hindi, English; tested with generated clips).
- About 6 inputs → read-back → confirm → engine → reviewed Gujarati template. See UX_FLOWS flow 2.
- **Go/no-go at about hour 11.** Fallback: menu buttons with optional voice.

### F9. Reclaim vs switch (should)
**Status:** Python `reclaim.compare` built; pages show drainage cost, engine-simulated gain and simple payback (World Drainage works, AI brief). Gypsum (sodic) has no data.

### F10. Climate and rain-fed water check (should)
**Status:** Built: NASA POWER monthly normals per district HQ; FAO crop water need vs rain available in the crop's season.

### F11. Estimates, grade E (should)
**Status:** Built (DECISIONS #25): mustard CS 52 scored as an estimate; 10 other crops recorded as not estimable with reasons.

### F12. AI features (should)
**Status:** Built (DECISIONS #27): Ask Cropwise, district brief, why-this-rank on both dashboards (Worker site), every number checked; 20-question eval.

### F13. Market panel and impact planner (could)
**Status:** Market prices shown in World's Mandi panel (Gujarat averages); district mandi series and the impact planner UI not built.

## 7. Non-goals
SMS bot, Telegram, live seed stock or prices, a trained ML yield model, AI-written farmer advice in Gujarati/Hindi, field-level salinity measurement, satellite mapping (future work).

## 8. MVP scope
- **Must:** F1–F5 for Gujarat.
- **Should:** F6, F7.
- **Could:** F8; extra regimes (Sundarbans rice, UP sodic, Andhra Pradesh).

## 9. Success metrics (demo)
- The demo path runs end to end on the deployed link in under 5 minutes.
- Every displayed number traces to a source.
- The back-test shows where the engine matches and where it misses.
- The voice flow (if shipped) correctly reads back the test sentences.

## 10. Limitations (must appear in the product and the deck)
- Salinity varies within a field and across seasons, so we use ranges.
- Tolerance data comes from trials at specific sites.
- Prices are volatile; we show ranges with source and date.
- The tool supports decisions; it does not replace a soil test or extension advice.
- Voice input can be misheard; read-back reduces this but doesn't remove it.
- Seed list may be outdated; the verified date is always shown.
- District data uses the old 15-district boundaries (2017 manual).
- Prices are Gujarat state averages (no district mandi series yet); costs are surveys adjusted by CPI-AL (grade C).
- Grade E results are estimates from proxy rules, not trials of that crop here.
- AI answers only word Cropwise data; replies with unchecked numbers are replaced by a plain summary.

## 11. Constraints
- Free tiers only where possible. HTTPS is needed for the microphone.
- Time is about 19.5 hours from planning.
- A Gujarati speaker is needed to review templates.

## 12. Open questions
- Who takes roles A/B/C/D? (see `docs/team/TEAM.md`)
- Gujarati and Hindi reviewers for the farmer-page text?
- Is there a judging rubric?
- Old vs new district boundaries: KVKs are mapped to parent districts for now (UNVERIFIED).

## 13. Definition of done
- [x] F1–F5 work for Gujarat on the deployed link
- [x] Engine tests pass (`python -m pytest -q`)
- [x] No unsourced numbers on screen
- [x] Limitations visible
- [ ] Deck updated with real screenshots
- [ ] Backup demo recording exists
