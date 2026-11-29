# Cropwise: project context

Use this file as the shared context for every agent and teammate. Working rules for agents are in `AGENTS.md` (CLAUDE.md imports it); detailed requirements are in the other files in `docs/`. Keep it short and current. Last updated: 29 Nov 2026.

## 1. What we are building

**Cropwise** helps decide which salt-tolerant crop to grow on a given plot of salt-affected land, whether it pays, and whether it feeds. Tagline: *From white crust to green crop.*

- **Hackathon:** AgroTech track, Problem Statement 1802, "Blue-Green Agriculture: Putting Salt-Tolerant Crops on India's Salty Lands".
- **Deadline:** about 11:17 IST on Sunday 29 Nov 2026 (approximate).
- **Deliverables:** a working demo prototype and a PPT (the PPT already exists: `Cropwise_Team_Deck.pptx`).
- **Live demo:** farmer page https://cropwise-farmer.sydraheem01.workers.dev · classic dashboard `/dashboard/` · 3D Cropwise World `/world/`
  (AI features work there). Backup links without AI: https://claude.ai/artifact/Uaehweu1aqxAuB2KMPSeFZ (classic), https://claude.ai/artifact/PrZEKi1wPVBiiPu3ELTJDp (World).
- **Team Cropwise (4):** Syed Abdul Raheem (team lead), Afifa Begum, Irfana Tabassum, Mohd Kareemullah.

## 2. The task, in our words

Act as an agricultural data scientist. Evaluate suitability of salt-tolerant crops and halophytes by location (soil salinity, climate, water, crop adaptability, market demand), go beyond suitability to **economic returns, market opportunity and nutritional benefit**, and **communicate uncertainty and limitations**. Audiences: coastal farmers, rural livelihood and nutrition programmes, government departments and researchers.

## 3. Our angle

1. **Pays:** net return as a range (P10, P50, P90) plus the probability of a loss, never a single number.
2. **Feeds:** nutrition per hectare, so crops compare on income and food value.
3. **Reachable:** a voice-first farmer page (Gujarati, Hindi or English) with crop info and KVK / seed contacts by area.
4. **Honest:** every result carries an evidence grade and plain-language limits.

## 4. Decisions already made (do not reopen without the team lead)

- Region for the demo and for voice: **Gujarat** (coastal and inland saline land). The engine can also cover other regions later (Sundarbans, Uttar Pradesh sodic).
- **Rules plus Monte Carlo engine, not a trained ML model.** Reason: published tolerance data is sparse and trial-based, so a trained model would overfit and could not be defended.
- **Fresh engine.** Teammates' earlier documents (SaltiCrop AI, SaltiGrow, a literature review) are research input, not code to reuse.
- **Web pages, no app install, no SMS bot.** Engine + data embedded in each page; one Cloudflare Worker serves them and adds voice and AI (DECISIONS #23, #26, #27).
- **Farmer page languages: Gujarati (first), Hindi, English.** Read-back confirmation before advice. Voice uses Sarvam (Bhashini dropped).
- Advice shown to farmers comes from **fixed text sets** (Gujarati and Hindi are drafts until a native speaker reviews them). Only the farmer's spoken input goes through speech-to-text and AI form filling. AI answers (Ask Cropwise, briefs) are English only and every number in them is checked against the data.
- **Evidence grades A–E;** E = labelled estimate from stated proxy rules, always ranked after A–C (DECISIONS #25).
- Everything runs on **free tiers** where possible.

## 5. Architecture

```text
Farmer (Gujarati voice, web mic)        Officials (dashboard)
        |                                      |
 speech-to-text (+ English)             location + soil inputs
        |                                      |
 slot extraction + read-back  ---------->  ENGINE (plain Python package)
                                              1. saline vs sodic gate
                                              2. yield response curve
                                              3. Monte Carlo net return
                                              4. nutrition per hectare
                                              5. evidence grade + limits
                                                   |
                        +--------------------------+-----------------+
                        |                                            |
          Gujarati templates (text / audio)             Dashboard charts and map
          + crop info card + seed sources
```

The engine is a plain Python package with no UI code, so it can be tested and back-tested on its own. Its exported data and a parity-tested browser copy (`app/prototype/engine.js`) power the three pages; see `docs/ARCHITECTURE.md`.

## 6. Engine rules

1. **Soil type first.** Saline and sodic soils need different crops and fixes. Use ECe (dS/m) for salinity and pH, ESP or RSC for sodicity. Do not apply saline thresholds to sodic soil without saying so.
2. **Gate:** drop crops whose tolerance, water need or season does not fit the location.
3. **Yield response (threshold-slope, Maas-Hoffman):** relative yield is 1 up to the threshold ECe, then falls by `slope` percent per dS/m, floored at 0. Calibrate from published data. If only two points exist, say so.
4. **Economics:** Monte Carlo (20,000 draws in Python, 5,000 in the browser) over salinity range, yield (PERT), price (log-normal from mandi P10/P90) and cost (uniform). Output P10, P50, P90 net return per hectare and the probability of loss.
5. **Nutrition:** edible yield times nutrient content, per hectare.
6. **Evidence grade** on every crop-location result:
   - **A** multi-year trial in the same agro-ecological zone
   - **B** trial or official record from a similar zone, or one season
   - **C** review, secondary source or journalistic report
   - **D** no direct data ("insufficient data", never guessed)
   - **E** estimate from stated proxy rules, shown with a dashed badge and ranked after A–C
7. **Reclaim vs switch:** compare the cost of reclaiming with switching to a more tolerant crop where data allows.
8. **Back-test** against published trials and report where the engine misses.

Reference snippet (placeholders come from the crop table):

```python
import numpy as np


def relative_yield(ece, threshold, slope_pct_per_dsm):
    """Threshold-slope response: fraction of normal yield (0 to 1)."""
    loss = max(0.0, ece - threshold) * slope_pct_per_dsm / 100.0
    return float(np.clip(1.0 - loss, 0.0, 1.0))
```

## 7. Data rules (strict)

- **Never invent a number.** Every value in the crop table or dashboard needs a source URL, a date and an evidence grade. If it is missing, show "insufficient data".
- **Ranges, not points,** wherever the source gives a range or the data is uncertain.
- **Keep units explicit** (dS/m, t/ha, Rs per hectare, q/ha, lakh ha vs Mha). Convert in code, in one place.
- **Show disagreement:** where sources disagree (for example Gujarat's total salt-affected area), store the range and each source.
- **Mark assumptions** and unverified items in the data files, not only in comments.
- Journalistic or magazine figures are grade C at best.

Crop master table columns: crop, variety, saline/sodic/both, ECe and pH limits, water tolerance, season and duration, region validated, normal and stressed yield ranges, price source, cost source, nutrition per hectare, evidence grade, source link, units.

## 8. Gujarat in one screen

See `research/gujarat/GUJARAT_DATA_BRIEF.md` for the full table with sources. Key facts:

- Salt-affected land in Gujarat: about 2.22 Mha (1.68 Mha saline, 0.54 Mha sodic) per ICAR-CSSRI; other sources give 2.1 to 2.23 Mha. About one-third of India's 6.73 Mha.
- Kachchh alone has about 28% of the state's salt-affected area. Banaskantha, Ahmadabad, Mehsana and Surendranagar follow.
- 1,600 km coastline, the longest in India. Coastal salinity ingress affects groundwater and farmland in Saurashtra.
- Best-evidenced crop: **desi cotton (G Cot 23, CSC-057)** on saline Vertisols (about 1.7 to 1.9 t/ha at 9.4 to 11.2 dS/m).
- Other candidates with some evidence: dill, forage grasses, Salvadora persica, halophytes (Salicornia, Suaeda). Many have **no Gujarat yield or price data**: show grade D.
- Data file: `data/gujarat_salt_affected_by_district.csv` (old 15-district boundaries).

## 9. Tech stack

- **Engine:** Python, NumPy, SciPy, pandas; browser copy `engine.js`.
- **Pages:** plain HTML/JS built from templates (`scripts/build_dashboard.py`); Plotly (classic charts, bubble map), Three.js (Cropwise World).
- **Server:** Cloudflare Worker `cropwise-farmer` (static pages + `/api/*`), Workers AI (Llama 3.3 70B), rate limited.
- **Voice:** browser microphone → Sarvam speech-to-text (`saaras:v4`, translate + transcribe) → AI form filling. Fallback: menu buttons.
- **Data:** ICAR-CSSRI pages and manuals, FAO I&D 29 / Maas & Grattan, Ashoka CEDA (Agmarknet) prices, PIB MSP, NASA POWER, IFCT 2017, CPI-AL, state agricultural university KVK pages, PSA listings.
- **Hosting:** Cloudflare Workers free plan (HTTPS, needed for the mic); code on GitHub.
- **Secrets:** `.env` locally, Worker secret when deployed. **Never commit keys.**

## 10. Voice interface rules

- About six inputs: district or taluka, land area and unit, water source, soil observations (white crust, standing water, salty taste), current crop, season.
- Farmers do not know ECe or pH. Ask observable questions, then map to ranges and say the mapping is approximate.
- Local land units (vigha, guntha) must be confirmed with the farmer and converted in code. **Verify the conversion factors with a local source before use.**
- Always read back what was understood, in Gujarati, and wait for confirmation.
- Show uncertainty in plain words ("likely", "possible", "not enough data").
- Test sentences: `research/voice/gujarati_test_sentences.md` (draft, needs a Gujarati reader). Tested so far with Sarvam-generated Gujarati, Hindi and English clips; a real phone-mic test is still to do.

## 11. Seed and info module

- Crop info cards (farmer page): season, salt tolerance, water need, yield, grade, sourced growing tips (`data/crop_practices.csv`).
- "Where to ask": district KVKs from state agricultural university pages (`data/kvk_gujarat.csv`, 8 of 15 districts so far) and the developer institute per variety (`data/seed_sources.csv`), each opening Google Maps.
- Label as "ask here, availability not guaranteed". Never show stock, prices or delivery promises.

## 12. Non-goals

SMS bot, live seed stock, a trained yield model, AI-written farmer advice in Gujarati/Hindi, field-level salinity measurement or satellite mapping (future work).

## 13. Working agreements for AI agents in this repo

1. Read this file and `research/gujarat/GUJARAT_DATA_BRIEF.md` before changing the engine or data.
2. Keep the engine independent of the UI. Add tests for any change to the yield or economics code.
3. Do not add a number, crop or contact without a source and a grade. Add `UNVERIFIED` where unsure.
4. Prefer small commits with clear messages. Do not rewrite shared files without telling the team.
5. When a source is missing or sources disagree, say so in the output and the data file. Do not smooth it over.
6. Do not machine-translate advice text. Use the reviewed Gujarati templates.
7. No secrets in the repo. No scraping that breaks a site's terms.
8. If a request conflicts with section 4 (decisions), ask the team lead before acting.

## 14. Known issues and open questions

- **Boundaries:** the district table uses old (15-unit) boundaries; KVKs in newer districts are mapped to their parent district (marked UNVERIFIED).
- **Data gaps:** market prices only for cotton and wheat (CEDA down); gypsum requirement/price; KVKs for Kachchh, Mehsana, Bhavnagar, Bharuch, Surat, Valsad, Vadodara; growing practices for desi cotton and mustard are thin.
- **Halophyte economics:** teammates' notes disagree on Salicornia ("High" vs "Insufficient data"). Treat as grade D until sourced.
- **Teammate-doc issues to fix before reuse:** 6.73 vs 6.745 Mha; a possible Rs 230 million vs Rs 230 billion unit mix-up; Rabi 2027-28 MSP unverified.
- **USD 6.3 bn loss figure:** attribute to the CSSRI report via Krishi Jagran, not to "ICAR 2025", until the original is checked.
- **Gujarati / Hindi review:** farmer-page text (`GU_TEXT`, `HI_TEXT` in `app/farmer/farmer.template.html`) and test sentences need a native reader before `REVIEWED` can be set.
- **Unverified API details:** data.gov.in resource ID and endpoint, SoilGrids REST URL. See the data brief.

## 15. Glossary

- **ECe:** electrical conductivity of the saturated soil extract (dS/m), the standard salinity measure.
- **Saline soil:** high soluble salts. **Sodic soil:** high exchangeable sodium (ESP), high pH, poor structure. Different fixes (for example gypsum for sodic).
- **Halophyte:** a plant adapted to salty conditions.
- **P10, P50, P90:** 10th, 50th, 90th percentile of simulated net return.
- **Mha:** million hectares. **Lakh:** 100,000.
