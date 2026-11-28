# Final Proposed Plan: Blue-Green Agriculture (Problem Statement 1802)

**Team:** 4 people, MJCET Hyderabad
**Track:** AgroTech
**Planned on:** Sat 28 Nov 2026, 15:30 IST
**Deadline (approx.):** Sun 29 Nov, 11:17 IST, which is about 19.5 hours from planning time

> Status: proposal only. Nothing is built yet. All time estimates are my own rough guesses and should be adjusted to your team's skills.

---

## 1. Problem and goal

**Task:** act as an agricultural data scientist and build a data-driven solution that evaluates how suitable salt-tolerant crops and halophytes are for a location, using soil salinity, climate, water availability, crop adaptability and market demand.

**It must go beyond suitability** to economic returns, market opportunity and nutritional benefit, and it must **communicate uncertainty and limitations**.

**Audiences:** coastal farmers, rural livelihood and nutrition programmes, government departments.

## 2. Our angle (what makes this different)

Existing tools tend to answer "can this crop survive here?". We answer three further questions:

1. **Does it pay?** Net return as a range (P10 / P50 / P90) and the probability of making a loss, not a single number.
2. **Does it feed?** Nutrition per hectare, because nutrition is the largest requirement that all four teammate documents leave unaddressed.
3. **Can the farmer get it?** A seed-access layer: where to ask for the seed of the recommended crop.

Plus: **be honest about what we don't know** (evidence grades A to D, ranges instead of false precision).

## 3. Scope

**In scope**
- Rule-based suitability engine (saline vs sodic aware)
- Monte Carlo economics with uncertainty
- Nutrition per hectare
- Dashboard for officials and programme staff
- Gujarati voice-first farmer interface (one language, about 6 inputs)
- Crop info cards and a "where to ask for seed" list
- Back-testing against published trial results

**Out of scope (say so in the submission)**
- SMS bot (India's DLT rules and cost make it a poor fit)
- Live seed stock or prices
- A trained ML yield model (not defensible with the data available)
- Languages other than Gujarati (design leaves room, nothing built)
- Field-level salinity measurement or satellite mapping (mention as future work)

## 4. System overview

```text
Farmer (Gujarati voice)            Officials / programmes (dashboard)
        │                                      │
        ▼                                      ▼
 Speech-to-text (+ English)             Location / soil inputs
        │                                      │
        ▼                                      ▼
 Slot extraction + read-back ───────►  ENGINE (plain Python package)
                                         1. Gate: saline vs sodic, ECe, pH, water
                                         2. Yield response (threshold-slope)
                                         3. Monte Carlo net return
                                         4. Nutrition per hectare
                                         5. Evidence grade + limitations
                                                  │
                          ┌───────────────────────┴──────────────────────┐
                          ▼                                              ▼
             Pre-written Gujarati templates                  Dashboard charts and report
             + crop info card + seed sources
             (text and optional audio)
```

The engine is a plain Python package imported by the Streamlit app. A thin API wrapper is optional, only if the voice interface needs it.

## 5. The engine

### 5.1 Why rules plus simulation instead of ML
- Published salt-tolerance data is sparse and mostly trial-based, so a trained model would overfit and could not be defended to judges.
- A transparent response curve plus uncertainty ranges can be explained, checked against sources and corrected.

### 5.2 Steps
1. **Soil type gate.** Treat saline and sodic soils differently. They need different crops and different fixes (for example gypsum for sodic soils). Use ECe for salinity, and pH, ESP or RSC for sodicity.
2. **Suitability gate.** Remove crops whose tolerance, water requirement or season do not fit.
3. **Yield response.** Threshold-slope (Maas-Hoffman) curve: yield stays normal up to a threshold ECe, then falls by a fixed percentage per dS/m. Calibrate from published variety data (two-point calibration where only two figures exist).
4. **Economics.** Monte Carlo over salinity range, yield and price. Report P10 / P50 / P90 net return per hectare and probability of loss.
5. **Nutrition.** Edible yield times nutrient content, per hectare, so crops can be compared on "pays" and "feeds".
6. **Evidence grade and limits.** Each crop-region result carries a grade (A to D) and a plain-language caveat.
7. **Reclaim vs switch.** Compare the cost of reclaiming the land with switching to a more tolerant crop.

### 5.3 Core code sketch (placeholders to fill from sources)

```python
import numpy as np


def relative_yield(ece, threshold, slope_pct_per_dsm):
    """Threshold-slope response: fraction of normal yield (0 to 1)."""
    loss = max(0.0, ece - threshold) * slope_pct_per_dsm / 100.0
    return float(np.clip(1.0 - loss, 0.0, 1.0))


def simulate_net_return(crop, ece_low, ece_high, n=5000, seed=0):
    """Return P10 / P50 / P90 net return per hectare and probability of loss."""
    rng = np.random.default_rng(seed)
    results = []
    for _ in range(n):
        ece = rng.uniform(ece_low, ece_high)
        yield_t = crop["normal_yield_t_ha"] * relative_yield(
            ece, crop["threshold"], crop["slope"]
        )
        price = rng.triangular(
            crop["price_low"], crop["price_mode"], crop["price_high"]
        )  # price per tonne
        results.append(yield_t * price - crop["cost_per_ha"])

    p10, p50, p90 = np.percentile(results, [10, 50, 90])
    prob_loss = float(np.mean(np.array(results) < 0))
    return {"p10": p10, "p50": p50, "p90": p90, "prob_loss": prob_loss}
```

### 5.4 Validation
- **Back-test** the engine against published trial results (for example ICAR-CSSRI variety trials). Report where it matches and where it does not.
- **Nearest-trial lookup:** show the closest real trial next to each recommendation.
- Do not claim accuracy beyond what the back-test shows.

## 6. Data

### 6.1 Sources to use
- ICAR-CSSRI variety pages and annual reports
- ICAR-NIAP policy briefs (mustard, wheat)
- PSA livelihood portal listings
- Agmarknet / data.gov.in for prices
- NASA POWER for climate, SoilGrids for soil
- FAO salt-tolerance tables
- Optional: Google Earth Engine / Sentinel-2 salinity mapping (future work)

### 6.2 Unified crop master table (one source of truth)
Columns: crop, variety, saline / sodic / both, ECe and pH limits, water tolerance, season and duration, region where validated, normal and stressed yield ranges, price source, cost source, nutrition per hectare, evidence grade, source link, units and measure type.

Every row needs a source link. No source, no row.

### 6.3 Key varieties already identified
- Rice: CSR 30, 36, 101, 104
- Wheat: KRL 19, 210, 213
- Mustard: CS 52 to 60
- Lentil: PDL-1, PSL-9
- Desi cotton (Gujarat): G Cot 23
- Sundarbans rice: Canning 7, Amal-Mana
- Andhra Pradesh: MCM 100 Panduranga, MCM 103

## 7. Demo regimes
1. **Gujarat coastal saline** (primary, matches the Gujarati interface)
2. **Sundarbans rice**
3. **Uttar Pradesh sodic**
4. Optional: Andhra Pradesh

Sources disagree on national totals (for example roughly 2.96 Mha saline and 3.77 Mha sodic in some sources). State the range and cite the source rather than picking one silently.

## 8. Farmer interface: Gujarati voice

### 8.1 Pipeline
```text
Speech → STT (+ English) → slot extraction → Gujarati read-back → confirm
       → engine → pre-written Gujarati template → text / audio
```

### 8.2 Design rules
- **One language (Gujarati), about 6 inputs:** district or taluka, land area and unit, water source, soil observations (white crust, standing water, taste), current crop, season.
- **Closed-set extraction.** Rules and keywords into fixed fields. If a field is missing, ask one guided question with simple options.
- **Read-back confirmation** in Gujarati before running the engine, because speech and translation errors compound.
- **Never machine-translate the advice.** Use pre-written Gujarati templates checked by a Gujarati speaker. Only the farmer's input goes through translation.
- **Local land units** (vigha, guntha) must be confirmed with the farmer and converted in code. Verify conversion factors with a local source.
- **Glossary** from Gujarati terms to engine terms, checked by a Gujarati speaker.
- **Show uncertainty simply:** "likely", "possible", "not enough data".

### 8.2a Channel (decided)
- **Web app with a microphone on the dashboard.** The farmer records in the browser, the audio goes to the speech API, and the reply appears as text and optional audio on the same page.
- In Streamlit, check whether your version has a built-in audio recorder (`st.audio_input`) or use a small recorder component. Confirm this early.
- Browsers require HTTPS (or localhost) for microphone access, so test on the deployed link, not only on your laptop.
- Telegram and SMS are out of scope. The menu-button fallback lives on the same web page.

### 8.3 Tools and cost
- **Sarvam:** speech-to-text for Gujarati with an English translate mode, plus Gujarati text-to-speech. New accounts get ₹100 in free credits. Listed rates: speech-to-text ₹30 per hour, translation ₹20 per 10,000 characters. Confirm the current terms and whether translate mode is billed the same.
- **Bhashini:** free government speech, translation and text-to-speech. Needs registration, so apply early.
- **Fallbacks:** Vosk or Whisper-style self-hosting (weaker Gujarati, untested), browser Web Speech API (Gujarati support varies).

### 8.4 Decision gate
Early on, record **15 to 20 Gujarati test sentences from real speakers**. If extraction is poor, fall back to **menu buttons with optional voice** (for example in a Telegram bot, or buttons in the web page).

### 8.5 Time-box
About 4 to 5 hours total, started only after the engine produces credible output (estimate).

## 9. Info module and seed access

- **Crop info cards:** season, duration, soil needs, what to expect, evidence grade. Pre-written Gujarati text, optional audio.
- **"Where to ask for seed":** a verified table of crop or variety → source name, district, type, contact, last-verified date.
- **Possible source types (verify each):** ICAR-CSSRI Karnal, National Seeds Corporation, Gujarat state seed corporation, Krishi Vigyan Kendras (KVK) by district, state agricultural universities.
- **Matching:** by district, with a free Google Maps link. No paid map API.
- **Labelling:** "Ask here, availability not guaranteed", with the verified date.
- **Do not show** live stock, prices or delivery promises.
- **Verification:** phone 3 to 5 sources to confirm they exist and handle the variety.
- **Effort:** about 1.5 to 2 hours for Gujarat, 6 to 10 crops (estimate).
- **Minimum version if short of time:** static table plus crop info cards.

## 10. Uncertainty and limitations (must appear in the product and the submission)
- Salinity varies within a field and across seasons. We use ranges, not points.
- Most tolerance data comes from trials at specific sites, not every region.
- Prices are volatile. We show ranges and the source and date.
- Evidence grade A to D is shown next to every recommendation.
- The tool supports decisions. It does not replace a soil test or local extension advice.
- Voice input can be misheard. Read-back confirmation reduces but does not remove this.
- Seed source list may be out of date. Always show the verified date.

## 11. Fixes needed in the teammates' documents
- Reconcile the **6.73 vs 6.745 Mha** figure.
- Check a possible **₹230 million vs ₹230 billion** unit mix-up (unverified).
- **Rabi 2027-28 MSP** figure is unverified. Confirm or remove.
- **Salicornia** is rated "High" in one place and "Insufficient data" in another. Pick one and justify.
- The farmer form assumes farmers know **EC and pH**. Replace with observable questions (crust, well water taste, crop failure history).
- Problem statement notes: the source article is dated 23 June 2025, and some details in the statement (pond size, "tripled biomass", "above 95%" survival vs 98% on the ICAR page) do not match the ICAR page. Cite the ICAR page figures.

## 12. Proposed work split and timeline
Roles are placeholders. Assign by actual skills.

| Role | Main responsibility |
|---|---|
| A: Data and engine | Crop master table, response curves, Monte Carlo, back-testing |
| B: Dashboard | Streamlit app, charts, report view, uncertainty display |
| C: Voice and farmer interface | Speech pipeline, slot extraction, read-back, templates |
| D: Content and verification | Nutrition figures, Gujarati templates and glossary, seed source table, phone checks, slides and demo |

| Phase (rough hours, estimates) | Goal |
|---|---|
| 0 to 1 | Agree scope, fix the crop table schema, register for Bhashini, Sarvam account, start Gujarati recordings |
| 1 to 7 | Engine working end to end for one region, dashboard skeleton, crop table filled for Gujarat |
| 7 to 11 | Add other demo regimes, nutrition, back-testing, voice decision gate (recordings test) |
| 11 to 16 | Voice flow, templates, info cards, seed table verified |
| 16 to 18 | Integration, bug fixing, uncertainty and limitations copy |
| 18 to 19.5 | Demo rehearsal, submission, buffer (sleep before this if possible) |

Hold a **go/no-go check at about hour 11** on the voice interface. If it is not working, switch to the fallback and keep the rest.

## 13. Build order (priority)
1. Crop master table and engine for one region
2. Dashboard with uncertainty and evidence grades
3. Economics and nutrition
4. Back-testing summary
5. Info cards and seed table
6. Voice interface (time-boxed, with fallback)
7. Extra regions and polish

## 14. Risks and fallbacks

| Risk | Fallback |
|---|---|
| Gujarati speech recognition is poor | Menu buttons with optional voice |
| No Gujarati speaker available | Narrow voice to a short scripted demo, or drop it and keep menus |
| Data gaps for a crop | Mark evidence grade D, show "insufficient data" instead of guessing |
| API limits or credits run out | Switch to Bhashini or cached demo recordings |
| Seed contacts unverified | Show only verified rows, or institution-level contacts |
| Running out of time | Cut extra regions and voice, keep the engine, dashboard and limitations |

## 15. Demo script (about 5 minutes, proposal)
1. Problem and angle in one minute (pays, feeds, can get seed, honest about uncertainty).
2. Dashboard: pick Gujarat coastal land, show ranked crops with net return range, loss probability, nutrition per hectare and evidence grade.
3. Show sodic vs saline difference (UP) to prove the gating.
4. Show the back-test chart: where the model matches published trials.
5. Farmer voice demo in Gujarati, with read-back, then a spoken or written answer.
6. Info card and "where to ask for seed".
7. Close on limitations and what we would do with more time.

## 16. Decisions made
- Farmer interface is a **web app with microphone on the dashboard**.
- The engine is built **fresh** (a plain Python package). Teammates' documents are used as research input, not as code.
- **Submission:** a **PPT** plus a **working demo prototype**.

## 17. Deliverables
1. **Demo prototype:** deployed web app (dashboard and Gujarati voice page). Keep a pre-recorded backup of the demo in case of network or API failure.
2. **PPT:** problem, our angle, method (rules plus simulation, evidence grades), results for the three demo regimes, back-test chart, farmer interface, seed and info module, limitations, future work.
3. **Shared crop master table** with source links, so judges can check any number.

Slide outline (suggested, about 10 slides): problem, gap, approach, engine, data and sources, dashboard results, nutrition and economics, farmer voice interface, seed access, limitations and next steps.

## 18. Still open
1. **Team skills and roles:** who takes A, B, C, D from section 12?
2. **Gujarati speaker:** is one reachable today? If not, voice is narrowed to a scripted demo or replaced by menu buttons.
3. **Gujarat only for voice:** confirm (the engine still covers the other demo regimes).
4. Does the judging brief state a scoring rubric? If so, share it and I will reorder priorities and slides around it.
