# Testing

## 1. What must not break
1. `relative_yield` math
2. Monte Carlo output (P10 ≤ P50 ≤ P90, prob_loss in 0–1, reproducible with a seed)
3. The saline vs sodic gate
4. Rows with missing data → grade D, not scored
5. Unit conversions
6. The demo path in the deployed app

## 2. Unit tests (pytest, `tests/`)
| File | Checks |
| ---- | ------ |
| `test_yield.py` | RY = 1 at or below the threshold; falls by the slope; floored at 0 |
| `test_economics.py` | Percentile order, same seed → same result, zero price → prob_loss = 1 |
| `test_gate.py` | Sodic input drops saline-only crops; ECe above max is dropped with a reason |
| `test_data.py` | CSV columns match DATABASE.md; every scored row has a source_url and grade; district totals sum to the state total (2,222,000 ha) |
| `test_units.py` | Each conversion is round-trip safe (factors must cite a source) |
| `test_voice.py` | Slot extraction on the 15–20 recorded test sentences (as translated text) |

## 3. Back-test (feature F6)
- `data/backtest_trials.csv`: crop, variety, site, ece_dsm, published_yield_t_ha, source_url.
- First case: G Cot 23 at Dhandhuka, 1.7–1.8 t/ha at 9.4–10.2 dS/m (CSSRI / ICAR news; see the data brief §4).
- Report the predicted range vs the published value, and whether it is inside or outside. Don't tune the engine to the back-test data without saying so.

## 4. Voice decision gate (about hour 11)
Record 15–20 real Gujarati sentences. If most slots aren't extracted correctly, switch to menu buttons. Write the result in DECISIONS.md.

## 5. Commands
```text
pip install -r requirements.txt
python scripts/check_data.py   # data files: headers, sources, numbers
pytest -q
ruff check .
streamlit run app/Home.py
```

## 6. Pre-demo checklist
- [ ] `python scripts/check_data.py` says "all good"
- [ ] `pytest` green
- [ ] Deployed link opens on a phone and a laptop
- [ ] Mic works on HTTPS (or the fallback shows)
- [ ] Saline → sodic switch changes the list
- [ ] Every on-screen number has a source
- [ ] Backup demo video recorded
