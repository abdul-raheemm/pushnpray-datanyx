# Data Retrieval Playbook

**For anyone collecting data for Cropwise.** Pick a file below, give this doc to your AI tool, paste the prompt, check the result, commit. You don't need to know the code.

---

## How to use this (5 steps)

1. **Claim it.** Put your name on that file's row in `docs/team/TEAM.md`.
2. **Upload two files to your AI tool** (Claude, ChatGPT, Gemini, Copilot): this file (`docs/DATA_RETRIEVAL.md`) and `research/gujarat/GUJARAT_DATA_BRIEF.md`.
3. **Paste the prompt block** for your file (each card below has one) and send it.
4. **Check every number yourself.** Open each link the AI gives you and find the number on the page. AI tools sometimes make up numbers or links. If you can't find it, delete it (leave the cell empty, write `insufficient data` in `notes`).
5. **Save and check.**
   - Paste the CSV into `data/<file>.csv`, keeping the header line exactly as it is.
   - Add any new source to `data/sources.csv`.
   - Run `python scripts/check_data.py` and fix anything it lists.
   - Commit, and add a line under "Data I added" in your `docs/team/<name>.md`.

---

## Golden rules (paste these into every AI chat)

```text
GOLDEN RULES — follow exactly:
1. Never invent, estimate or "typical-value" a number. If you cannot find it in a source, leave the cell empty and write "insufficient data" in notes.
2. Every row needs: source_id (from sources.csv, or a new one you also give me as a sources.csv row), the page/table where the number appears (source_page), and the date accessed (YYYY-MM-DD).
3. Units must match the column name: _t_ha = tonnes per hectare, _rs_t = rupees per tonne, _rs_ha = rupees per hectare, _dsm = dS/m, _100g = per 100 g edible portion. Convert in your answer (q/ha ÷ 10 = t/ha; Rs/quintal × 10 = Rs/tonne) and write the original value and unit in notes.
4. Number columns contain only numbers. No units, no "~", no ranges like "1.7-1.8" in one cell (use the _low/_high columns).
5. Give evidence_grade A–D using the grade table in DATA_RETRIEVAL.md. News/magazine sources are C at best.
6. Output only CSV with exactly the header I give you. Do not add, remove, rename or reorder columns. Quote any text that contains a comma.
7. After the CSV, list every source URL and the exact table/page used so I can verify it.
```

---

## Evidence grades

| Grade | Meaning |
|---|---|
| A | Multi-year trial in the same agro-ecological zone (for example Bhal, Kachchh) |
| B | Trial or official record from a similar zone, or one season only |
| C | Review, secondary source, news or magazine |
| D | No direct data. The crop is shown as "insufficient data" and never scored |
| E | Estimate from stated proxy rules (a close relative's salt slope, the stated tolerance limit as threshold, an MSP band when no market prices exist). Every rule and input goes in `notes` with its source. Scored, but always ranked after A–C (DECISIONS #25). Never use E to fill a number that has no source at all |

## Units cheat sheet

- 1 quintal (q) = 100 kg; 1 t/ha = 10 q/ha
- Rs/quintal × 10 = Rs/tonne
- 1 lakh ha = 100,000 ha = 0.1 Mha
- ECe in dS/m = mmhos/cm (the same number)
- Dates: `YYYY-MM-DD`
- Empty cell = unknown. Never write 0 to mean unknown.

---

## Data cards

Status: ✅ done · 🟡 started · ⬜ empty. Owner roles (A/B/C/D) are in TEAM.md.

### 1. `sources.csv`: the source list (🟡, role D)
- **For:** every number on the dashboard points to a row here.
- **Header:** `source_id,title,url,publisher,year,source_type,accessed,notes`
- **Rules:**
  - `source_id` is short, lowercase and unique (for example `ifct_2017`).
  - `source_type` is one of: official, peer-reviewed, portal, news, dataset, other.
- **Already has:** 14 sources from the data brief.
- **Add a row** every time you use a new source in another file.

### 2. `crop_master.csv`: crops and their salt tolerance (⬜, role A)
- **For:** which crops fit, the yield curve and the crop detail view.
- **Header:**
  `crop_id,commodity,crop,variety,scientific_name,soil_type,ece_threshold_dsm,ece_slope_pct_per_dsm,ece_max_dsm,ph_max,esp_max,water_need,season,duration_days,region_validated,yield_low_t_ha,yield_high_t_ha,is_food,evidence_grade,source_id,source_page,accessed,verified,notes`
- **Where:**
  - CSSRI manual (`cssri_manual_2017`): the crop sections and the zone table.
  - ICAR news (`icar_gcot23`) and the PSA portal (`psa_csc057`, `psa_csc025`).
  - FAO Table A1.1 (`fao_id29`), for threshold and slope when no Gujarat variety value exists. Say so in `notes`.
- **Crops to do:** G Cot 23, CSC-057, CSC-025, dill, Dichanthium annulatum, Leptochloa fusca, Salvadora persica, wheat (KRL series), mustard (CS 52–58), cumin, castor, pearl millet, Salicornia, Suaeda. Keep the ones with no data as grade D rows.
- **Column rules:**
  - `commodity` is the market name used in prices, costs and nutrition (for example `cotton`, `wheat`, `dill_seed`).
  - `season` is one or more of `kharif`, `rabi`, `zaid`, `perennial`, separated by `;` (for example `kharif;rabi`).
  - `soil_type` is saline, sodic or both. `water_need` is low, medium or high.
  - `is_food` is yes or no. `verified` is yes (you checked the page) or UNVERIFIED.
  - A row graded A, B or C **must** have threshold, slope, yield low/high and source. Otherwise grade it D.
- **Example (from the data brief; re-check before use):** G Cot 23 seed cotton yielded 1.7–1.8 t/ha at 9.4–10.2 dS/m in Dhandhuka. Use it for `region_validated` and the yields. The threshold and slope are not in that source, so take them from FAO cotton and say so in `notes`.
- **Prompt:**
  > Read the attached DATA_RETRIEVAL.md and GUJARAT_DATA_BRIEF.md and follow the GOLDEN RULES. Fill `crop_master.csv` for these crops: [paste the list above]. Use the ICAR-CSSRI Bharuch manual, ICAR/PSA pages, and FAO I&D 29 Table A1.1 for salt threshold/slope. Return only CSV with this header: [paste header]. Grade D any crop missing threshold, slope or yield. Then list each URL and table/page used.

### 3. `fao_tolerance.csv`: salt tolerance of common Gujarat crops (🟡, role A)
- **For:** warnings for crops farmers already grow, and the usual crop in reclaim vs switch.
- **Header:** `crop,scientific_name,ece_threshold_dsm,ece_slope_pct_per_dsm,rating,source_id,source_page,accessed,notes`
- **Where:** FAO I&D 29, Table A1.1 (`fao_id29`). The "threshold" column is ECe in dS/m, and the "slope" column is % yield loss per dS/m. Rating codes: S, MS, MT, T.
- **Crops:** groundnut (done), cotton, wheat, bajra (pearl millet), sorghum, castor, cumin, mustard, rice, maize, chickpea, sesame, tomato, onion, banana, mango (wherever FAO lists them).
- **Prompt:**
  > Follow the GOLDEN RULES in the attached DATA_RETRIEVAL.md. From FAO Irrigation and Drainage Paper 29, Table A1.1 (https://www.fao.org/3/Y4263E/y4263e0e.htm), give threshold ECe (dS/m), slope (% per dS/m) and rating for: [crop list]. If a crop has a rating but no threshold/slope, leave those empty and say so in notes. Return only CSV with header: [paste header].

### 4. `prices_gujarat.csv`: crop prices (⬜, role B or D)
- **For:** the money part of net return, and the market panel.
- **Header:** `commodity,price_p10_rs_t,price_p50_rs_t,price_p90_rs_t,n_obs,period_start,period_end,markets,msp_rs_t,msp_season,evidence_grade,source_id,accessed,notes`
- **Where:**
  - **Best:** the Ashoka CEDA Agmarknet portal (`ceda_agmarknet`).
    - Choose state Gujarat, the commodity, and the last 3–5 years.
    - Download the daily modal prices (Rs/quintal).
  - **Alternative:** data.gov.in Agmarknet (`agmarknet_datagov`). The API resource ID is unverified, so the website download is fine.
  - **MSP:** the PIB press release for that season. Add it to sources.csv first. The MSP figures in the teammate market report are unverified: check them on PIB.
- **How to get P10/P50/P90:**
  - Put all the modal prices in one column (a spreadsheet works).
  - Take the 10th, 50th and 90th percentiles (`=PERCENTILE(range,0.1)` etc.).
  - Multiply by 10 to get Rs/tonne.
  - Put the number of prices in `n_obs` and the mandis used in `markets`.
  - Later, a script (`scripts/build_prices.py`) will do this automatically from the same download.
- **Commodities:** cotton (kapas), wheat, bajra, groundnut, castor, cumin, mustard, dill seed (suva) if listed. For halophytes (Salicornia, Suaeda), leave the prices empty with `insufficient data`.
- **Prompt (use with your downloaded file):**
  > Follow the GOLDEN RULES in DATA_RETRIEVAL.md. Attached is a CSV of Gujarat Agmarknet modal prices (Rs/quintal) for [commodity], [dates]. Compute P10, P50, P90 of modal price, convert to Rs/tonne (×10), count observations, list markets. Do not use any number not in the file. Return one CSV row with header: [paste header].

### 5. `costs_gujarat.csv`: cost of growing (⬜, role D)
- **For:** profit = earnings − cost, and reclaim vs switch.
- **Header:** `commodity,cost_low_rs_ha,cost_high_rs_ha,cost_basis,year,evidence_grade,source_id,source_page,accessed,notes`
- **Where:**
  - Government cost of cultivation data: the CACP price policy reports (Kharif and Rabi) and the DES "Cost of Cultivation/Production" estimates. Use the **Gujarat** rows where they exist.
  - `cost_basis` says which cost (for example `A2+FL`, or `C2`). Use one basis for all crops if you can.
  - Dill and Salvadora: the CSSRI manual economics section.
- **Low/high:** use different years (for example the latest 3 years) or the A2+FL vs C2 basis. Explain which in `notes`.
- **Prompt:**
  > Follow the GOLDEN RULES in DATA_RETRIEVAL.md. Find cost of cultivation per hectare in Gujarat for: [commodities], from CACP price policy reports or DES cost of cultivation estimates (official sources only). Give low and high (explain basis/years in notes), convert to Rs/ha. Return only CSV with header: [paste header], then the sources (report name, year, table/page).

### 6. `nutrition.csv`: does it feed? (⬜, role D)
- **For:** kcal, protein, iron and zinc per hectare.
- **Header:** `commodity,food_part,edible_fraction,energy_kcal_100g,protein_g_100g,iron_mg_100g,zinc_mg_100g,ifct_code,source_id,source_page,accessed,notes`
- **Where:**
  - Indian Food Composition Tables 2017 (IFCT 2017, NIN Hyderabad). Add it as `ifct_2017` in sources.csv.
  - Energy and protein are in the proximate principles table. Iron and zinc are in the minerals and trace elements table.
  - Record the IFCT food code.
- **Rules:**
  - `food_part` is what people eat (grain, seed, leaves).
  - `edible_fraction` is the share of the harvested yield that is eaten. Leave it empty if no source.
  - Non-food crops (cotton fibre, fodder, trees): one row with `food_part` = `non-food` and the nutrient cells empty.
- **Commodities:** wheat, bajra, mustard (seed/oil), dill seed, cumin, groundnut, chickpea, rice, Salicornia (if listed).
- **Prompt:**
  > Follow the GOLDEN RULES in DATA_RETRIEVAL.md. From IFCT 2017 (NIN), give energy (kcal), protein (g), iron (mg), zinc (mg) per 100 g edible portion and the IFCT food code for: [list]. Return only CSV with header: [paste header]. Leave values not in IFCT empty with notes "insufficient data". Then list the table numbers used.

### 7. `reclamation.csv`: reclaim vs switch inputs (⬜, role A)
- **For:** reclaim vs switch, and the government impact planner.
- **Header:** `item,value_low,value_high,unit,applies_to,evidence_grade,source_id,source_page,accessed,notes`
- **This file is long format** (one item per row). Use **exactly** these item names and units; the checker refuses anything else, so convert first:

  | item | unit | applies_to |
  |---|---|---|
  | `gypsum_requirement` | `t/ha` (for a typical sodic field; put the CSSRI formula in `notes`) | sodic |
  | `gypsum_price` | `Rs/t` | sodic |
  | `gypsum_subsidy` | `%` (0–100) | sodic |
  | `subsurface_drainage_cost` | `Rs/ha` | saline |
  | `years_to_reclaim` | `years` | both |
  | `target_ece_after_reclaim` | `dS/m` | saline |
  | `sodic_relative_yield_unreclaimed` | `fraction` (0–1): a usual crop's yield on unreclaimed sodic soil vs normal | sodic |
- **Where:** the CSSRI manual and cssri.res.in pages; the Gujarat agriculture department or Soil Health scheme pages for subsidy.
- **Prompt:**
  > Follow the GOLDEN RULES in DATA_RETRIEVAL.md. From ICAR-CSSRI sources (and official Gujarat scheme pages for subsidy), give one row for each of these items with exactly these units: gypsum_requirement (t/ha), gypsum_price (Rs/t), gypsum_subsidy (%), subsurface_drainage_cost (Rs/ha), years_to_reclaim (years), target_ece_after_reclaim (dS/m), sodic_relative_yield_unreclaimed (fraction 0-1). Return only CSV with header: [paste header], and quote the sentence each number comes from. Leave any item you cannot source empty with notes 'insufficient data'.

### 8. `district_meta.csv`: district details (⬜, role B)
- **For:** the map, the district profile and the market panel.
- **Header:** `district_old_unit,hq_town,lat,lon,region_id,coastal,main_mandis,source_id,accessed,verified,notes`
- **Rules:**
  - One row per district in `gujarat_salt_affected_by_district.csv`, with names spelled the same.
  - `region_id` is one of kachchh, saurashtra, bhal, south, north, or empty.
  - `coastal` is yes, no or verify.
  - Separate mandis in `main_mandis` with `;`.
- **Where:**
  - HQ coordinates: Wikipedia/Wikidata district HQ page or the district's official site.
  - Mandis: the Agmarknet market list for Gujarat.
  - Coastal: whether the old district touches the sea, from an official map or the district site.
- **Prompt:**
  > Follow the GOLDEN RULES in DATA_RETRIEVAL.md. For these 15 old Gujarat districts: [list], give HQ town, HQ latitude/longitude (decimal degrees), whether the district has a sea coast, and the main APMC/Agmarknet mandis. Return only CSV with header: [paste header] and the source for each row.

### 9. `backtest_trials.csv`: real trial results (🟡, role A)
- **For:** the back-test (does the model match real trials?).
- **Header:** `crop_id,variety,site,district_old_unit,ece_low_dsm,ece_high_dsm,yield_low_t_ha,yield_high_t_ha,years,source_id,source_page,accessed,notes`
- **Already has:** G Cot 23 (Dhandhuka) and CSC-057. Re-check both pages.
- **Add:** any Gujarat trial that gives **both** a salinity (ECe) and a yield. A trial without ECe can't be used.
- **Prompt:**
  > Follow the GOLDEN RULES in DATA_RETRIEVAL.md. Find published field trials in Gujarat (ICAR-CSSRI, SAUs, ICAR news) that report both soil/water salinity (ECe in dS/m) and crop yield for salt-tolerant varieties. Return only CSV with header: [paste header] and the exact sentence/table for each row.

### 10. `seed_sources.csv`: where to ask for seed (⬜, role D, optional)
- **Header:** `crop,variety,source_name,source_type,district,contact,maps_url,last_verified,verified_by,notes`
- **Rule:** only add a row after a **phone call or official page** confirms it. Use institution contacts only, never personal numbers.

### 11. Climate: `data/climate_gujarat.json` (script, role B)
- No manual collection. It will be fetched by `scripts/fetch_climate.py` from NASA POWER. Run `python scripts/fetch_climate.py` and commit the JSON.

---

## Before you commit (checklist)

- [ ] I opened every link and found every number.
- [ ] Units match the column names; no text in number columns.
- [ ] Every row has a `source_id` that exists in `sources.csv`.
- [ ] `python scripts/check_data.py` says "all good".
- [ ] I added a line under "Data I added" in my team file.

## Stuck?

- **Source page won't open:** try the PDF link in the data brief, or the Wayback Machine.
- **Numbers disagree between sources:** keep both. Put the official/ICAR one in the row and the other in `notes`. Don't average them.
- **Not sure about the grade:** pick the lower one.
- **Checker error you don't understand:** paste it into your AI chat with this doc attached, or ask the file's owner (TEAM.md).
