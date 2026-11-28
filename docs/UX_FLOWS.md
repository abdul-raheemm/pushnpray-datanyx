# UX Flows

## Flow 1: Official / researcher dashboard (main demo)
1. Open the app → the **Overview** tab shows KPI tiles (Gujarat salt-affected area as a range with sources, saline vs sodic split, share of India, coastline).
2. The **map** shows a district choropleth with a saline / sodic / total toggle and coastal districts highlighted. A label says "old 15-district boundaries (2017)".
3. Click a district (or pick one from the sidebar) → the sidebar pre-fills the district's soil type mix.
4. Adjust inputs: soil type, ECe range (slider, dS/m), pH / ESP (optional), water source, season.
5. Results update live → a **ranked crop table**: crop, variety, score (0–100), P10/P50/P90 net return (Rs/ha), probability of loss, nutrition/ha (kcal, protein, iron, zinc), grade, source link.
   - **Priority presets** above the table: Balanced · Income · Nutrition · Low risk. A "Custom" option opens four weight sliders (profit, loss risk, nutrition, evidence). The order re-ranks instantly, and each row shows how much each criterion contributed to its score.
6. Click a crop → detail: the yield response curve with the user's ECe range shaded, the return distribution histogram, a **"What drives the risk?" tornado chart** (how much salinity, yield, price and cost each swing the middle profit and the loss chance), the nearest published trial, and the caveats.
7. Crops that were dropped are listed with the reason ("above tolerance", "sodic soil: no data", "insufficient data, grade D").
8. The **Data quality** tab lists sources, dates, grades, and the gaps.
9. The **Back-test** tab compares predicted with published values.

States:
- **Loading:** a spinner on Run (the Monte Carlo run should take under 2 s).
- **Empty:** "No crop fits these conditions with enough evidence." The reclaim-vs-switch note is shown where data allows.
- **Error:** an API failure (climate, prices) falls back to cached CSV, with a banner showing the cache date.

## Flow 2: Farmer Gujarati voice page
1. Open the **ખેડૂત (Farmer)** page → a big mic button and menu buttons (fallback).
2. The farmer speaks. Speech-to-text runs in English translate mode, then slots are extracted:
   - district or taluka
   - land area + unit (vigha / guntha / acre; confirm the unit)
   - water source (well / canal / rain)
   - soil observations (white crust, standing water, salty water taste)
   - current crop
   - season
3. For a missing slot, ask **one** guided question with options (buttons).
4. **Read-back** in Gujarati (template): "You said: … Is this right?" → Yes / Change.
5. On Yes → observations are mapped to approximate ECe / soil-type ranges (with the label "approximate") → the engine runs.
6. The reply comes from a **pre-written Gujarati template**: top 1 to 3 crops, as a "likely / possible / not enough data" range in words, then the info card and "where to ask for seed".
7. Optional audio playback (text-to-speech).

States:
- **Mic denied / no HTTPS:** show the menu buttons.
- **STT fails or low confidence:** "Sorry, please try again" (template) → after 2 failures, switch to the menu buttons.
- **Unknown district:** show a district picker.

## Flow 3: Seed source lookup
Crop card → "Where to ask for seed" → rows filtered by district (name, type, contact, last verified, Google Maps link) → label "ask here, availability not guaranteed". With no verified row: "No verified source yet. Ask your nearest KVK."

## Demo script (about 5 min)
1. Problem and angle (1 min).
2. Flow 1 on Gujarat coastal land (Bhavnagar or Bharuch).
3. Switch to sodic soil → the list changes (proves the gate).
4. Back-test tab.
5. Flow 2 voice demo with read-back.
6. Info card + seed list.
7. Limitations and future work.
