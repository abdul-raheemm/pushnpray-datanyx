# Research index

Research is **input**, not truth. A number becomes truth only when it's copied into `data/` with a source, a date and a grade.

**Rule of thumb:** raw notes and long reading go here. A number you want on the dashboard goes through [docs/DATA_RETRIEVAL.md](../docs/DATA_RETRIEVAL.md) into `data/`.

## Where to put things
| Folder | Put here |
| ------ | -------- |
| `gujarat/` | Region facts, district data notes, maps, Gujarat crop trials |
| `crops/` | One file per crop or halophyte: tolerance, yields, prices, nutrition (create when needed) |
| `market/` | Prices, MSP, mandi notes, economics |
| `voice/` | Gujarati glossary drafts, test-sentence notes, STT/TTS trials |
| `seed/` | Seed source call logs (institution contacts only) |
| `plans/` | Planning docs |
| `teammates/` | Earlier teammate docs (kept as-is) |

File name: `topic_short_name.md`. At the top: author, date, and the sources used. Mark unverified items with **UNVERIFIED**. Add a line to the index below and to your `docs/team/<name>.md`.

## Evidence grades
A = multi-year trial, same zone · B = trial or official record, similar zone · C = review / secondary / news · D = no direct data.

## Index
| File | What | Author | Status |
| ---- | ---- | ------ | ------ |
| [gujarat/GUJARAT_DATA_BRIEF.md](gujarat/GUJARAT_DATA_BRIEF.md) | Gujarat figures, district data, crops with grades, map plan, APIs, sources | Syed | Main reference |
| [plans/final_plan_blue_green_agriculture.md](plans/final_plan_blue_green_agriculture.md) | Full proposed plan, timeline, risks, demo script | Syed | Agreed basis for docs/ |
| [teammates/SaltiGrow_Market_Analysis_Report.md](teammates/SaltiGrow_Market_Analysis_Report.md) | Market analysis (SaltiGrow) | teammate | Needs fixes ↓ |
| [teammates/salt_tolerant_agriculture_literature_review.md](teammates/salt_tolerant_agriculture_literature_review.md) | Literature review, 6 papers | teammate | Input |
| [teammates/salt_tolerant_crops_and_regions.md](teammates/salt_tolerant_crops_and_regions.md) | Crop and halophyte list, states | teammate | Input |

## Known issues in teammate docs (task #18, checked 28 Nov 2026)
| Issue | Status |
|---|---|
| 6.73 vs 6.745 Mha | **Fixed** in the SaltiGrow report: 6.73 Mha (6,727,468 ha, CSSRI manual Table 1) everywhere |
| Rs 230 million vs Rs 230 billion | **Flagged, unresolved.** The report's own numbers point to ₹230 billion (₹23,000 crore), but the policy brief PDF blocks automated reading. Someone must open it in a browser and check. Marked UNVERIFIED in the report |
| Kharif 2026-27 and Rabi 2027-28 MSP | **Verified** against PIB; both tables match exactly. Added to `data/sources.csv` |
| Salicornia "High" vs "Insufficient data" | Not in the docs in this repo (it came from a doc not added here). The project rule stands: **grade D** until sourced |
| USD 6.3 bn loss "ICAR 2025" | Not in the docs in this repo. The SaltiGrow report uses US$3 billion, attributed to Kumar et al. (2022). If 6.3 bn appears anywhere, attribute it to the CSSRI report via Krishi Jagran |
| Farmer form asks for EC/pH | Not in the docs in this repo. The voice and farmer flow (UX_FLOWS flow 2) already uses observable questions |
| Problem statement details (pond size, biomass, survival) | The SaltiGrow report already cites the ICAR-CIBA page ("above 98%" survival). Use the ICAR page figures |
