# UX Flows

Last updated: 29 Nov 2026. Live: https://cropwise-farmer.sydraheem01.workers.dev (farmer page), `/dashboard/` (classic), `/world/` (3D).

## Flow 1: Researcher / department dashboard (classic, `app/prototype/dashboard.template.html`)
1. **Overview** (`#overview`): KPI tiles (area range with sources, saline/sodic split, share of India, coastline), bubble map of the
   15 old districts (total / saline / sodic toggle, coastal outline), district panel with NASA climate, region cards, district bar chart.
2. Pick a district → **Find crops for X** opens the recommender with the soil type pre-set from the district's split (≥ 60% rule).
3. **Crop recommender** (`#recommender`): district, soil type, ECe range, pH/ESP, water, season, priority preset
   (Balanced · Income · Nutrition · Low risk). Ranked rows: score, P10–P50–P90 bar, loss chance in words, nutrition (researcher view), grade badge.
   A note says what the district does and doesn't change (prices and costs are Gujarat-wide).
4. Click a crop → profit tiles in plain words (typical / bad / good year, chance of a loss), a market price row (₹/quintal, range,
   MSP gap, cost to grow), then three charts, each with a question title and a one-line takeaway from the live numbers:
   "How much harvest survives the salt?" (threshold line, your range shaded), "Profit across 5,000 simulated seasons"
   (loss seasons red), "What moves the profit most?" (tornado). Then sources and the rain-fed water check.
5. Dropped crops are listed with reasons; salt-sensitive crops you may already grow get warnings (FAO).
6. **Data quality** (`#sources`): estimates, crop table with grades (A–E), all sources, limitations.
7. **Back-test** (`#backtest`): predicted vs published trial yields, independence flag.
8. **Researcher / Department** toggle swaps technical lines for plain sentences. **Report** copies a text summary.
   A one-line terms key under the banner explains ECe, sodic, P10/P50/P90, MSP, grades and units (DECISIONS #29).
8a. **Community hall** (`#hall`): a nutrition awareness board for livelihood and nutrition programmes. Pick the area
   (or click a district on the left), season and land type. The board shows "What to tell people", food crops ranked for
   nutrition (stars; iron, protein, zinc, energy per 100 g; food per hectare where known), crops grown for money not food,
   good food not proven on this land (with the reason), why each nutrient matters, the district's KVK, and **Copy notice**
   (plain text for a printed notice). Date, place and organiser are left for the hall to fill (DECISIONS #33).
9. **AI (on the Worker site only):** Ask Cropwise (button bottom-right), "Write district brief (AI)" in the district panel,
   "Why this rank? (AI)" in the crop detail. Each reply says whether its numbers were checked.

## Flow 2: Cropwise World (3D, `app/prototype/world.template.html`)
1. A district appears as a soil-survey block: salt crust and sodic ground follow the CSSRI split, sea edge for coastal districts,
   greenery and ponds follow NASA rain, a seasonal sky; the block stands on a landscape in the district's own mix.
2. Top bar: district (grouped by region), season, priority, soil ECe readout, Researcher/Department, Tour, Ask Cropwise (Worker site), classic link.
3. Crop plots (up to 4; estimates last, dashed) grow to their simulated share of normal yield; a red flag marks ≥ 10% loss chance;
   the fallow plot lists crops not scored and why. Survey tags show a one-line name; hover the tag or the object to see its
   second line; click either to open the panel (the selected tag stays open).
   A crop panel uses the same plain words as the classic dashboard, adds the market price block and a one-line
   "what moves the profit most" takeaway; the Research station opens with how many trials overlap the model.
4. Landmarks open panels: Soil lab (edit soil type, ECe range, pH, ESP, water: everything updates live), Mandi (prices per quintal, MSP, costs),
   Weather station (NASA monthly rain), Drainage works (CSSRI cost, engine-simulated gain, payback), Research station (back-test),
   District office (area, rank, split, best option; AI district brief on the Worker site).
   Community hall (a small village hall with a notice board): the same nutrition board as the classic tab, following the
   district and season in the top bar and the land in the Soil lab, with its own season buttons and a copyable notice. The Tour visits it.
5. Decision tracker (Soil test → Suitability → Simulate → Rank → Market → Plan) and survey tabs (Plots / Landmarks / District).

## Flow 3: Farmer page (`app/farmer/farmer.template.html`)
1. Menu (round button by the logo): Home · Crop info · Seed location by area · Language (ગુજરાતી / English / हिन्दी).
2. **Home:** big mic. The farmer speaks (≤ 25 s, any Indian language Sarvam knows; the page language does not have to match) or types (Gujarati, Hindi or English; Indian scripts are translated first); the AI fills district, soil signs, water, season; the four answer groups
   (district, soil look, water, season) light up; anything not heard is answered with the buttons.
3. Read-back ("તમે કહ્યું: … બરાબર છે?") → **Show advice** → up to 3 crop cards: typical and bad-year earnings per hectare,
   chance of loss, estimate tag, rain-only warning, "more info" (facts + sourced tips). Salinity is assumed from the soil sign
   (saline 6–10, sodic 2–4, not sure 4–10 dS/m) and the page says so.
4. **Crop info:** illustrated card per crop with chips (season, salt tolerance, water, yield), facts and tips with sources; crops not yet scored listed.
5. **Seed location:** pick an area → your district's KVK (address, tap-to-call / copy, email), other KVKs in the region,
   seed by variety (developing institute). Every name opens Google Maps. "Phone before you go; availability not guaranteed."

States: mic denied → buttons; speech not understood → "speak again or use the buttons"; voice not set up → buttons; district without a listed KVK → says so and shows the region's KVKs.

## Demo script (about 5 min)
1. Problem and angle (1 min).
2. Classic dashboard: Bhavnagar / Bharuch saline → ranked crops; switch to sodic → the list changes (the gate).
3. Ask Cropwise "Can desi cotton grow on rain alone in Kachchh?" → checked answer; write a district brief.
4. Cropwise World: Kachchh → Junagadh → Valsad (the land changes for data reasons); Soil lab slider; Tour.
5. Farmer page on a phone: speak Gujarati → read-back → advice → seed location → switch to Hindi.
6. Limitations and future work.
