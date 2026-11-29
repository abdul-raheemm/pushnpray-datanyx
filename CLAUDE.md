@AGENTS.md

# Handoff (keep current: update before a session ends or credits run low)

Last updated: 2026-11-29 by Syed (team lead). Deadline: Sun 29 Nov 2026, about 11:17 IST.

## Set up on a new laptop
1. `git clone https://github.com/abdul-raheemm/pushnpray-datanyx.git`, then `git checkout <branch below>` and `git pull`.
2. `pip install -r requirements.txt` (Python 3.11+). Node is only needed for the parity/build tests.
3. `git config core.hooksPath scripts/hooks` (secret-blocking pre-commit hook; never use `--no-verify`).
4. Secrets are NOT in git. Put them in a local `.env` (gitignored), copied by hand from the lead. Never paste a key into a tracked file.
5. Check everything works: `python scripts/check_data.py` and `python -m pytest -q` (140 tests should pass).
6. Open the dashboard: `python scripts/build_dashboard.py`, then open `app/prototype/index.html` in a browser, or serve it with `python -m http.server 8765 -d app/prototype`.

## Working rules the lead set
- Commits and pushes go out as the lead's own GitHub user. No "Co-Authored-By: Claude" or "Generated with Claude" lines in commits or PRs.
- Push or merge only when the lead says so ("push and merge").
- Never invent a number. Each value needs a source, a date and a grade, or it shows "insufficient data".
- Edit `app/prototype/dashboard.template.html`, never `dashboard.html` or `index.html` (the build overwrites them). Rebuild after any data, engine.js or template change.

## Where things stand
- `main`: real data merged (CEDA prices for cotton and wheat, CPI-adjusted costs, 3 scorable crops (G Cot 23, CSC-057, KRL wheat), CSSRI drainage costs, district coordinates and climate).
- Branch `feat/dashboard-wiring`: the dashboard runs entirely on `engine.js` plus the real data bundle. It adds priority presets, a climate block, a tornado chart and real back-test independence. Tests: `tests/test_real_data.py`, `tests/test_build_dashboard.py`. Also: soil type pre-set from each district's CSSRI split, a note saying what the district does and doesn't change, and a rain-fed water check (FAO need in `data/crop_water.csv` vs NASA rain). Not pushed until the lead says so.
- Branch also has **Cropwise World** (`world.template.html`, `world.js`): a separate 3D version, Priority 1 done (terrain from district data, engine-scored plots, district/season/priority switch, click-to-inspect, KPIs, fallback, phone layout). Priority 2 built (landmarks soil lab/mandi/weather/office with panels, editable soil lab, tracker, Plots/Landmarks/District tabs, Researcher/Department mode, risk drivers); checked in the browser on desktop and phone (panels, live soil-lab sliders, sodic switch, invalid pH, Department mode). Priority 3 done too: season visuals (kharif overcast + sodic waterlogging, rabi gold wheat, zaid harsh sun), Drainage works (CSSRI cost, engine-simulated gain, simple payback) and Research station (back-test) landmarks, guided Tour button. Left: Gujarati district names on stakes (needs a Gujarati-reading teammate to check spellings first). Plan: ~/.claude/plans (also summarised in DECISIONS #24).
- Estimates: grade E added (DECISIONS #25). Mustard CS 52 is now scored as an estimate (CSSRI varieties page yield + B. campestris slope + MSP band). The other 10 unscored crops were checked; the reason each cannot be estimated is in its crop_master notes. CEDA was down, so prices for castor, cumin, bajra, dill are still missing.
- **Farmer voice page** (app/farmer, DECISIONS #26): live at https://cropwise-farmer.sydraheem01.workers.dev. Gujarati audio -> Sarvam (translate + transcribe) -> Workers AI form-filling -> same engine. Tested end to end locally with Sarvam-generated Gujarati clips (district, salt crust, salty well, a correction Jamnagar->Junagadh). Gujarati UI text is DRAFT (REVIEWED=false) until a Gujarati reader checks it. Live voice needs the owner to run `npx.cmd wrangler secret put SARVAM_API_KEY` in app/farmer (PowerShell blocks plain npx; use npx.cmd). Test sentences: research/voice/gujarati_test_sentences.md. Crop cards have 'more info' (facts + sourced tips from data/crop_practices.csv) and a seed/KVK section (data/kvk_gujarat.csv: 11 KVKs from JAU/SDAU/AAU pages covering 8 districts; Kachchh, Mehsana, Bhavnagar, Bharuch, Surat, Valsad, Vadodara still missing because the NAU and ICAR KVK portals were unreachable). Menu (round button) has Home / Crop info / Seed location pages and a language switch (Gujarati+English subtitles, English, Hindi+English subtitles; Hindi also DRAFT, pending review). Voice sends the chosen language to the Worker (hi-IN/gu-IN transcribe + translate; en-IN transcribe only); tested with generated Hindi and English clips. No sourced practices yet for desi cotton beyond AAU paired-row spacing, or for mustard beyond maturity.
- **AI features** (DECISIONS #27): Ask Cropwise, district brief, why-this-rank on both dashboards at https://cropwise-farmer.sydraheem01.workers.dev/dashboard/ and /world/ (hidden on the claude.ai links). Page-side facts in app/prototype/ai.js; Worker routes + number check in app/farmer/src/ai_server.js. Eval 19-20/20 with every AI number checked.
- Shared preview links: classic = claude.ai artifact from `app/prototype/dashboard.html` (https://claude.ai/artifact/Uaehweu1aqxAuB2KMPSeFZ); World = artifact from `app/prototype/world.html` (https://claude.ai/artifact/PrZEKi1wPVBiiPu3ELTJDp). Republish both after a rebuild; the Worker copies need `npx.cmd wrangler deploy` in app/farmer.
- **Explainability + World look (29 Nov, DECISIONS #29–#32):** plain-word labels, terms key, chart question titles with live one-line takeaways and a per-crop price block on both dashboards; World tags collapse to one line and open on hover; World look built in code (AgX, AO + tilt-shift on desktop with slow-GPU fallback, bevels, sown plants, wind, water, clouds) and the team palette. Rules now live in DESIGN_SYSTEM §7–§10. Open: one accent green for all pages (World `#2F6B3A`, others `#2E7D32`). Not yet checked on a real phone.
- **Community hall nutrition board (29 Nov, DECISIONS #33):** shared `app/prototype/hall.js` (new `/*@HALL@*/` build slot) powers a "Community hall" tab on the classic dashboard and a Community hall landmark (village hall + notice board) in the World. Per area / season / land: food crops ranked by stars (iron, protein, zinc per 100 g, IFCT), money-not-food crops, good food not proven here with the reason, talking points, KVK, copyable notice. Tests: `tests/test_hall.py`. Open: real hall schedules; mustard edible share (so its food per hectare can show).
- **Farmer voice hardened (29 Nov, DECISIONS #34):** spoken language auto-detected (any page language works), typed Gujarati/Hindi translated first, new districts with one old parent mapped (Porbandar → Junagadh; Morbi etc. left for the farmer), bigha/guntha captured, limits 12/min per phone + 60/min per connection (`IP_LIMITER` in wrangler.jsonc). Checked locally with real Sarvam APIs and generated clips; real speakers, Kutchi and noisy fields still untested.
- **Real-mic fix (DECISIONS #35):** Sarvam rejected browser types like `audio/webm;codecs=opus`; the Worker now sends the bare type. Works on the lead's phone. Always test voice with real recordings, not WAV.
- **Crop photos (DECISIONS #36):** Wikimedia Commons photos in `app/prototype/img/` + `credits.csv`, on the farmer page (served from `public/img/`) and the classic dashboard (embedded, 5 photos). Not on the World by choice. Tests: `tests/test_images.py`.

## Next, in the lead's order
1. Improve the dashboard: add the reclaim vs switch, impact planner and market panels. This needs reclaim/impact ported to `engine.js` with parity tests.
2. AI features: a Cloudflare Worker with Workers AI for "Ask Cropwise" and district briefs (free tier; key in Worker secrets).
3. Voice: Sarvam speech-to-text on the farmer page (menu-first, text answer cards). Test with our own Gujarati sentences, since no speaker is available.

## Open gaps / waiting on the lead
- District mandi prices (prices are still the Gujarat state average): CEDA's API returned HTTP 500 on 29 Nov 00:45 IST. Retry with the CEDA UI (State = Gujarat, District = same-name current district, Monthly), save to `research/market/`, and extend `scripts/build_prices.py`.
- Data: gypsum requirement and price; prices for mustard, cumin, castor, bajra and dill; mandis per district; verify the ₹230 million vs billion figure (policy brief, UNVERIFIED).
- Lead decisions: roles A–D, approval of the back-translation check for Gujarati templates, the judging rubric.
