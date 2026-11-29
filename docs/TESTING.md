# Testing

## 1. What must not break
1. The yield curve (`relative_yield`)
2. Simulation output: P10 ≤ P50 ≤ P90, loss chance between 0 and 1, same seed gives the same result
3. The saline vs sodic gate
4. Rows with missing data → grade D, not scored
5. Weighted ranking and the "what drives the risk" (sensitivity) results
6. Unit conversions
7. Python and the browser copy (`engine.js`) agree
8. The real data keeps its source-backed relationships
9. Built pages: engine + data inlined, scripts parse, no secrets, every language has every text
10. AI guard rails: invented numbers rejected, invalid AI output dropped
11. The demo path on the live site

## 2. Unit tests (pytest, `tests/`)
Engine tests use **fixture CSVs** in `tests/fixtures/`: small, obviously fake data marked "TEST ONLY". The engine can therefore be built and tested before the real data is collected. Every expected number is worked out by hand in a comment.

| File | Checks |
| ---- | ------ |
| `test_check_data.py` | Real `data/` passes; bad numbers, unknown sources, wrong headers, duplicate keys, bad seasons, negative/zero prices, wrong reclamation units and scored-crop gaps are caught |
| `test_data.py` | Joins on `commodity`; missing values are `None`; STATE TOTAL row dropped; real `data/` loads (15 districts, 2,222,000 ha); bad data raises `DataError` |
| `test_units.py` | 14.6 q/ha → 1.46 t/ha; Rs/q × 10 = Rs/t; 1 lakh ha = 100,000 ha; round trips; negative input raises an error |
| `test_distributions.py` | Log-normal fitted from P10/P90 gives back P10 and P90 within 1%; PERT stays inside low–high with its peak at the mode; quantile table has 101 points and never decreases |
| `test_yield.py` | 1.0 at or below the threshold; exactly 1 − slope/100 one dS/m above; never below 0; works on numpy arrays; negative slope raises an error |
| `test_gate.py` | Sodic drops saline-only crops (`wrong_soil_type`); grade D or missing price/cost → `insufficient_data`; ECe low above max → `above_tolerance`; season and water rules; "not sure" soil adds a caveat; every drop has a reason |
| `test_economics.py` | Percentile order; same seed → identical, different seed → different; zero price → loss chance 1; all inputs fixed → exact hand-calculated profit; 20,000 draws in under 1 s |
| `test_nutrition.py` | 2 t/ha × 100 kcal/100 g × edible 1.0 → 2,000,000 kcal/ha; edible fraction applied; non-food → `non_food`; missing → `None`, never 0 |
| `test_ranking.py` | Hand-calculated scores: Income 75.0, Nutrition 79.64, Low risk 70.0 with the expected crop first; score parts add up to the score; one complete food crop → 100; missing nutrition scores 0; weights normalised; bad weights raise; grade E estimates rank last even with a higher score |
| `test_sensitivity.py` | A crop with fixed price shows ~0 price swing; the input with the widest range has the biggest swing; results sorted by swing |
| `test_sensitive.py` | Groundnut at 4–6 dS/m → 18.8%–76.8% of normal yield ((6 − 3.2) × 29 = 81.2% loss at 6); rating-only rows skipped; nothing on sodic soil |
| `test_reclaim.py` | Hand cases: saline drainage (gain 24,000/yr, payback 4.5–6.3 yr, switch wins) and sodic gypsum (cost 4,000–9,000 after subsidy, reclaim wins); no gain → payback `None`; missing data → `insufficient_data` with a list, not an error |
| `test_impact.py` | Hectares × adoption × gain adds up (hand case); 0% adoption → 0 |
| `test_backtest.py` | Predicted range at the trial's ECe computed correctly; trial without ECe → "cannot test" |
| `test_recommend.py` | End to end on fixtures: sorted by score, dropped list with reasons, limitations present, deterministic |
| `test_export.py` | JSON has the expected keys; every number carries a `source_id` that exists in `sources.json`; bundle under 1 MB |
| `test_parity.py` | Runs `engine.js` with Node on 5 sites covering every gate rule: drops, caveats, warnings and helper maths identical; P10/P50/P90 within 2% of the P10–P90 spread; loss and score within 2 points; same order; tornado order matches. Skips only if Node is missing |
| `test_real_data.py` | The engine on the real `data/`: scorable set (3 evidence-backed + mustard estimate), prices inside the saved CEDA range, G Cot 23 profit plausible vs ICAR, wheat hurt more by salt than desi cotton, sodic gate, groundnut FAO warning, CSSRI drainage costs, independent back-test, every district has coordinates/climate, KVKs and practices point at real districts/crops |
| `test_build_prices.py` | Last 36 months, Rs/q → Rs/t, too few months / non-positive prices raise, real CEDA files build |
| `test_fetch_climate.py` | NASA POWER parsing and the climate file shape |
| `test_build_dashboard.py` | Classic and World pages: slots replaced, real data inlined, no "sample", scripts parse (`node --check`), committed classic output equals a fresh build, AI switch declared before the first render |
| `test_images.py` | Every crop photo has an open licence, author and Commons page, stays under 150 KB and matches a crop species; farmer page links `img/…`, dashboard embeds exactly the 5 photos it can show |
| `test_hall.py` | Community hall board on real data: food crops ranked (mustard estimate flagged), cotton listed as income not food, every food number equals the IFCT row, good food not proven here listed with a reason (rabi crops out in kharif), sodic land has no cotton, KVK named, both pages embed `hall.js` |
| `test_world.py` | `world.js` scene rules on real data: Kachchh crust + sea, Junagadh sodic with wheat + mustard, wetter districts get more ponds, repeatable layout; copied helpers match the dashboard |
| `test_farmer.py` | Worker `clean()` keeps only allowed voice slots; farmer page built with engine + data, no key name, `REVIEWED = false`; Gujarati, English and Hindi text sets have identical keys |
| `test_ai.py` | `checkNumbers` accepts facts and rejects invented numbers; intent cleaning; FACTS carry the engine's numbers and fit the size limit; plain summaries always pass the number check; brief has CSSRI drainage and flags gypsum |

## 3. Back-test (feature F6)
- `data/backtest_trials.csv` (headers in `scripts/check_data.py`), run by `cropwise/backtest.py`.
- First case: G Cot 23 at Dhandhuka, 1.7–1.8 t/ha at 9.4–10.2 dS/m (CSSRI / ICAR news; see the data brief §4).
- Report the predicted range vs the published value, and whether it is inside or outside. Don't tune the engine to the back-test data without saying so.

## 4. Voice and AI checks (need the Worker running)
- Voice: `research/voice/gujarati_test_sentences.md` lists sentences with expected slots. So far tested with Sarvam-generated Gujarati, Hindi and English clips (all slots right, including the "not Jamnagar, Junagadh" correction). A real phone-mic test with a native speaker is still to do.
- AI: `node scripts/ai_eval.mjs <url>` runs 20 questions (facts, traps, off-topic) through the real routes. Last run: 19/20, the remaining one an honest "not available" now accepted; every AI number passed the check.

## 5. Commands
```text
pip install -r requirements.txt
python scripts/check_data.py        # data files: headers, sources, numbers
python -m pytest -q                 # 164 tests (Node.js needed for the JS ones)
python scripts/export_json.py       # rebuild app/prototype/data/*.json
python scripts/build_dashboard.py   # rebuild all pages
cd app/farmer; npx.cmd wrangler dev # local Worker (needs app/farmer/.dev.vars for voice)
node scripts/ai_eval.mjs http://127.0.0.1:8787
```

## 6. Pre-demo checklist
- [ ] `python scripts/check_data.py` says "all good"
- [ ] `python -m pytest -q` green (175 tests)
- [ ] `node scripts/ai_eval.mjs https://cropwise-farmer.sydraheem01.workers.dev` passes
- [ ] Live site opens on a phone and a laptop: `/`, `/dashboard/`, `/world/`
- [ ] Mic works on the phone (or the buttons show); Hindi and English switch works. Test with real recordings (browser MediaRecorder webm / iPhone mp4), never only WAV clips (DECISIONS #35)
- [ ] Voice with the page in the "wrong" language still fills the answers; typed Gujarati fills them; "Porbandar" picks Junagadh, "Morbi" leaves the district for the farmer
- [ ] Sarvam credits checked; several phones on one Wi-Fi do not hit "Too many requests" 
- [ ] Saline → sodic switch changes the list
- [ ] Every on-screen number has a source
- [ ] World on the demo laptop: `document.querySelector('#scene').dataset` shows `post: "on"` and `fps` ≥ 20 (else effects dropped by design); labels open on hover; reduced motion stops the wind
- [ ] Classic crop detail: price row and the three chart takeaways show; Department mode still shows the typical profit on each bar
- [ ] Community hall: classic tab changes with area / season / land; World hall panel opens from the building, its tag and the Landmarks list; Copy notice works
- [ ] Backup demo video recorded
