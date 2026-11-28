# Mohd Kareemullah: personal context

Only you (and your AI) edit this file. Teammates' AIs read it, so keep it current.

## Who
- Role (A/B/C/D): A
- Owns (folders/files): cropwise/, data/crop_master.csv, tests/
- Branch:
- Strong at / avoid giving me:
- AI tool I'm using:

## Now
- Working on: Retrieval blocked on two raw-source inputs
- Approach: Keep source-backed rows only; do not estimate mandi prices or cultivation costs.

## Done
- 28 Nov 20:30: Started crop master with G Cot 23, CSC-057 and KRL wheat candidates; reran check_data.py successfully — data/crop_master.csv
- 28 Nov 20:31: Added CSC-025, dill, Dichanthium, Leptochloa and Salvadora source-linked candidates — data/crop_master.csv
- 28 Nov 20:38: Completed remaining grade-D candidate rows for mustard, cumin, castor, bajra, Salicornia and Suaeda — data/crop_master.csv
- 28 Nov 21:10: Added crop-specific FAO tolerance values and explicit missing-data notes — data/fao_tolerance.csv
- 28 Nov 21:22: Reconciled crop_master.csv against the full handbook crop list; check_data.py passed — data/crop_master.csv
- 28 Nov 21:28: Reconciled the requested FAO crop list and corrected Castor to the qualitative MS rating — data/fao_tolerance.csv
- 28 Nov 22:22: Added IFCT 2017 nutrition for wheat, bajra, mustard, cumin, groundnut, chickpea and rice; dill and Salicornia marked insufficient data — data/nutrition.csv
- 28 Nov 22:34: Added 15 district HQ rows and three Gujarat crop-trial records — data/district_meta.csv, data/backtest_trials.csv
- 28 Nov 23:10: Checked for additional Gujarat trials with both ECe and yield; no additional verifiable source was found, so existing trials remain complete.
- 28 Nov 23:22: Attempted Agmarknet and CACP retrieval; public market reports and cost tables remained unavailable without raw source observations.
- 28 Nov 22:31: Added all requested reclamation items with blank values and insufficient-data notes — data/reclamation.csv
- 28 Nov 22:34: Added 15 old-district headquarters records and 2 additional Gujarat trial entries — data/district_meta.csv, data/backtest_trials.csv

## Blockers
- Need to verify source-specific threshold/slope, season and yield details for each remaining crop.
- The CSSRI PDF could not be opened directly; manual-derived rows remain UNVERIFIED pending PDF verification.
- FAO has no separate quantitative entry for several requested crops; those gaps are documented rather than estimated.
- Dill and Salicornia have no IFCT 2017 rows; nutrition values remain insufficient data.
- CEDA API returns 500 and no raw Gujarat modal-price CSV is available.
- CACP reports are scanned-image PDFs; no exact Gujarati cost-of-cultivation table could be OCR-verified.
- Raw Gujarat Agmarknet modal-price CSV is still required for P10/P50/P90.
- A searchable Gujarat CACP/DES cost-of-cultivation table is still required for low/high Rs/ha.

## Needs from others
- [teammate]: [what, by when]

## Ready for others to use
- e.g. "`recommend()` works for saline Gujarat; see tests/test_gate.py"

## Data I added
- data/crop_master.csv — 14 rows added — sources checked: partially — check_data.py: passed
- data/fao_tolerance.csv — requested 16-crop list reconciled against FAO Tables A1.1/A1.2 — check_data.py: passed
- data/fao_tolerance.csv — 16 rows/notes added — FAO Table A1.1/A1.2 checked: yes — check_data.py: passed
- data/nutrition.csv — 7 crops populated plus dill and Salicornia gaps — IFCT 2017 Table 1/Table 5 checked — check_data.py: passed

## Research I added
- [file in research/] — [one-line summary]

## Handoff (if I'm asleep or away, pick up here)
- State of my branch:
- Next step:
- Gotchas:
