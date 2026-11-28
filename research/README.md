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

## Known issues in teammate docs (fix before reuse; task #18)
- 6.73 vs 6.745 Mha: reconcile.
- Possible Rs 230 million vs Rs 230 billion unit mix-up.
- Rabi 2027-28 MSP: unverified.
- Salicornia rated "High" in one doc and "Insufficient data" in another → grade D until sourced.
- USD 6.3 bn loss: attribute it to the CSSRI report via Krishi Jagran, not "ICAR 2025".
- Farmer form assumes farmers know EC/pH → replace with observable questions.
- Problem statement details (pond size, "tripled biomass", 95% vs 98% survival) don't match the ICAR page → cite the ICAR page.
