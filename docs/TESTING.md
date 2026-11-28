# Testing

## 1. What must not break
1. The yield curve (`relative_yield`)
2. Simulation output: P10 ≤ P50 ≤ P90, loss chance between 0 and 1, same seed gives the same result
3. The saline vs sodic gate
4. Rows with missing data → grade D, not scored
5. Weighted ranking and the "what drives the risk" (sensitivity) results
6. Unit conversions
7. Python and the browser copy (`engine.js`) agree
8. The demo path on the shared link

## 2. Unit tests (pytest, `tests/`)
Engine tests use **fixture CSVs** in `tests/fixtures/`: small, obviously fake data marked "TEST ONLY". The engine can therefore be built and tested before the real data is collected. Every expected number is worked out by hand in a comment.

| File | Checks |
| ---- | ------ |
| `test_check_data.py` | (built) real `data/` passes; bad numbers, unknown sources, wrong headers and scored-crop gaps are caught |
| `test_units.py` | 14.6 q/ha → 1.46 t/ha; Rs/q × 10 = Rs/t; 1 lakh ha = 100,000 ha; round trips; negative input raises an error |
| `test_distributions.py` | Log-normal fitted from P10/P90 gives back P10 and P90 within 1%; PERT stays inside low–high with its peak at the mode; quantile table has 101 points and never decreases |
| `test_yield.py` | 1.0 at or below the threshold; exactly 1 − slope/100 one dS/m above; never below 0; works on numpy arrays; negative slope raises an error |
| `test_gate.py` | Sodic drops saline-only crops (`wrong_soil_type`); grade D or missing price/cost → `insufficient_data`; ECe low above max → `above_tolerance`; season and water rules; "not sure" soil adds a caveat; every drop has a reason |
| `test_economics.py` | Percentile order; same seed → identical, different seed → different; zero price → loss chance 1; all inputs fixed → exact hand-calculated profit; 20,000 draws in under 1 s |
| `test_nutrition.py` | 2 t/ha × 100 kcal/100 g × edible 1.0 → 2,000,000 kcal/ha; edible fraction applied; non-food → `non_food`; missing → `None`, never 0 |
| `test_ranking.py` | Each preset puts the expected fixture crop first (Income → highest P50; Nutrition → highest nutrition index; Low risk → lowest loss); score parts add up to the score; one crop only → score 100; weights normalised if they don't sum to 1 |
| `test_sensitivity.py` | A crop with fixed price shows ~0 price swing; the input with the widest range has the biggest swing; results sorted by swing |
| `test_warnings.py` | Groundnut at 6 dS/m → yield 18.8% of normal, i.e. an 81.2% loss ((6 − 3.2) × 29 = 81.2; threshold 3.2, slope 29); nothing on sodic soil |
| `test_reclaim.py` | Payback = cost ÷ yearly gain (hand case); gain ≤ 0 → "never pays back"; sodic uses gypsum, saline uses drainage |
| `test_impact.py` | Hectares × adoption × gain adds up (hand case); 0% adoption → 0 |
| `test_backtest.py` | Predicted range at the trial's ECe computed correctly; trial without ECe → "cannot test" |
| `test_recommend.py` | End to end on fixtures: sorted by score, dropped list with reasons, limitations present, deterministic |
| `test_export.py` | JSON has the expected keys; every number carries a `source_id` that exists in `sources.json`; bundle under 1 MB |
| `test_parity.py` | Runs `engine.js` with Node on 5 fixed cases: P50 within 2%, loss chance within 2 points, ranking order identical. Skips with a message if Node is missing |
| `test_voice.py` | (later) Slot extraction on the 15–20 recorded test sentences (as translated text) |

## 3. Back-test (feature F6)
- `data/backtest_trials.csv` (headers in `scripts/check_data.py`), run by `cropwise/backtest.py`.
- First case: G Cot 23 at Dhandhuka, 1.7–1.8 t/ha at 9.4–10.2 dS/m (CSSRI / ICAR news; see the data brief §4).
- Report the predicted range vs the published value, and whether it is inside or outside. Don't tune the engine to the back-test data without saying so.

## 4. Voice decision gate (about hour 11)
Record 15–20 real Gujarati sentences. If most slots aren't extracted correctly, switch to menu buttons. Write the result in DECISIONS.md.

## 5. Commands
```text
pip install -r requirements.txt
python scripts/check_data.py   # data files: headers, sources, numbers
python -m pytest -q
python scripts/export_json.py   # rebuild app/prototype/data/*.json
ruff check .
```

## 6. Pre-demo checklist
- [ ] `python scripts/check_data.py` says "all good"
- [ ] `pytest` green
- [ ] Deployed link opens on a phone and a laptop
- [ ] Mic works on HTTPS (or the fallback shows)
- [ ] Saline → sodic switch changes the list
- [ ] Every on-screen number has a source
- [ ] Backup demo video recorded
