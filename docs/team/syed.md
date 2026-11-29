# Syed Abdul Raheem (team lead): personal context

Only you (and your AI) edit this file. Teammates' AIs read it, so keep it current.

## Who
- Role (A/B/C/D):
- Owns (folders/files): decisions, integration, deploy (+ role TBD)
- Branch:
- Strong at / avoid giving me:
- AI tool I'm using:

## Now
- Working on: demo readiness (all features built and live); remaining: native-speaker text review, phone-mic test, deck screenshots, backup video
- Approach: everything on `main`; live site https://cropwise-farmer.sydraheem01.workers.dev

## Done
- 29 Nov: crop photos (Wikimedia Commons, credited) on the farmer page and classic dashboard — DECISIONS #36; real-mic fix (bare audio type) — DECISIONS #35
- 29 Nov: farmer voice hardened (auto language detection, typed Indian scripts translated, new-district mapping, bigha/guntha, per-device + per-connection limits) — DECISIONS #34; tested locally with real Sarvam APIs
- 29 Nov: Community hall nutrition board (classic tab + World landmark with notice board), shared hall.js, tests/test_hall.py — DECISIONS #33
- 29 Nov: World labels collapse to one line and open on hover (DECISIONS #30); World explainability + price block; World look in code (AgX, AO, tilt-shift, bevels, sown plants, wind, water, clouds; DECISIONS #31); team palette on the World (DECISIONS #32) — world.js, world.template.html. Shared links republished (classic and World claude.ai artifacts)
- 29 Nov: classic dashboard explainability: terms key in the banner, plain-language chart titles + one-line takeaways (yield, profit histogram with loss bars red, tornado, back-test), market price panel per crop (₹/quintal, range, MSP gap, cost to grow) — dashboard.template.html
- 28 Nov: repo structure + requirement docs — docs/, AGENTS.md, research/, data/
- 28 Nov: engine built (cropwise/, engine.js, export, 118 tests) — branch feat/engine
- 28 Nov: dashboard prototype + shared link — app/prototype/ (https://claude.ai/artifact/Uaehweu1aqxAuB2KMPSeFZ)
- 28-29 Nov: real data (CEDA prices, CPI-adjusted costs, CSSRI drainage, KVKs, practices, FAO water) — data/
- 29 Nov: classic dashboard on real data; Cropwise World 3D (Priorities 1-3) — app/prototype/
- 29 Nov: grade E estimates (mustard CS 52) — DECISIONS #25
- 29 Nov: farmer voice page on a Cloudflare Worker (Sarvam + Workers AI), crop info, seed/KVK by area, Gujarati/English/Hindi — app/farmer/
- 29 Nov: AI features (Ask Cropwise, district brief, why-this-rank) with number check + 20-question eval — app/prototype/ai.js, app/farmer/src/ai_server.js

## Blockers
-

## Needs from others
- [teammate]: [what, by when]

## Ready for others to use
- e.g. "`recommend()` works for saline Gujarat; see tests/test_gate.py"

## Data I added
- [file in data/] — [rows added] — sources checked: yes/no — check_data.py: passed/failed

## Research I added
- [file in research/] — [one-line summary]

## Handoff (if I'm asleep or away, pick up here)
- State of my branch: everything merged to `main`; deploy from `app/farmer` with `npx.cmd wrangler deploy` after `python scripts/build_dashboard.py`
- Next step: get Gujarati/Hindi text reviewed (then set `REVIEWED = true`), real phone-mic test, deck screenshots, backup video
- Gotchas: PowerShell blocks `npx` (use `npx.cmd`); `SARVAM_API_KEY` is a Worker secret and `app/farmer/.dev.vars` locally; edit templates, never built HTML
