# Handoff

Written 1 Dec 2026 to close the project session. Longer history: `CLAUDE.md`, `docs/DECISIONS.md` (#1–#37), `docs/team/syed.md`.

## Goal
Cropwise (hackathon PS 1802): for salt-affected land in Gujarat, rank crops that fit, show whether they pay (P10/P50/P90, loss chance)
and feed, with evidence grades. Three live pages on one engine; keep it working and finish the human-only checks.

## Where things stand
- Live on Cloudflare: https://cropwise-farmer.sydraheem01.workers.dev (farmer page), `/dashboard/`, `/world/`; `/api/health` = ai + voice on (verified).
- `python scripts/check_data.py` all good; `python -m pytest -q` 175 passed; a fresh build equals the committed output (verified).
- `main` = `origin/main` at `4033d2d`, all commits by Abdul Raheem; no Claude co-author lines on `main` (verified).
- Real phone mic works on the lead's phone (assumed: from DECISIONS #35, not re-tested today).
- claude.ai backup links still show a build from before the 1 Dec cross-links (assumed, per `CLAUDE.md`).
- Not done: Gujarati/Hindi text review (`REVIEWED = false`), native-speaker and noisy-field voice tests, KVKs for 7 districts,
  market prices beyond cotton/wheat, gypsum data, deck screenshots + backup video (verified: still open in `docs/team/TEAM.md`).

## Files involved
- `cropwise/`: Python engine (source of truth). `data/*.csv`: sourced data, rules in `cropwise/checks.py`.
- `app/prototype/{dashboard,world}.template.html`, `engine.js`, `world.js`, `ai.js`, `hall.js`: dashboards (edit these, never built HTML).
- `app/farmer/farmer.template.html`, `app/farmer/src/worker.js`, `app/farmer/src/ai_server.js`, `app/farmer/wrangler.jsonc`: farmer page + Worker.
- `scripts/build_dashboard.py` (build all pages), `scripts/ai_eval.mjs` (AI eval), `docs/PITCH.md` (judge notes).

## What changed (this session)
- `handoff.md` added; `AGENTS.md`, `CLAUDE.md`, `docs/DECISIONS.md` (#37): never commit Claude as co-author or contributor.
- Since my last session (other sessions, all on `main`): DECISIONS #29–#36 (explainability, World look/palette, Community hall board,
  voice hardening, real-mic fix, crop photos), `docs/PITCH.md`, README rewrite, cross-links, `.claude/` untracked.

## What failed and why
- FAILED: do not retry. CEDA price API from a script: blocked; the CEDA site returned HTTP 500 on 29 Nov. Lead said skip it.
- FAILED: do not retry. `npx ...` in PowerShell: "running scripts is disabled on this system". Use `npx.cmd`.
- FAILED: do not retry. `wrangler secret put SARVAM_API_KEY` outside `app/farmer`: "Required Worker name missing". Add `--name cropwise-farmer`.
- FAILED: do not retry. Sending browser audio as `audio/webm;codecs=opus`: Sarvam "Invalid file type". Fixed (bare type); test with real recordings, not WAV.
- FAILED: do not retry. Fetching kvk.icar.gov.in / ATARI / desagri.gov.in (DNS fails), nau.in (403), live FAO crop pages (404): use archive copies or university pages.
- FAILED: do not retry. Estimating bajra, cumin, dill, castor, grasses, halophytes: no salt-tolerance numbers in FAO 29 / Maas & Grattan (reasons in `crop_master.csv` notes).
- FAILED: do not retry. Long shell heredocs for big files: "ENAMETOOLONG". Write the file, then run it.

## Next step
Republish the two claude.ai backups from the current build so they match the live site: run `python scripts/build_dashboard.py`,
then publish `app/prototype/dashboard.html` to https://claude.ai/artifact/Uaehweu1aqxAuB2KMPSeFZ and `app/prototype/world.html` to
https://claude.ai/artifact/PrZEKi1wPVBiiPu3ELTJDp (assumed needed). After that, the remaining work needs people: native text review, phone tests, deck.

## Decisions
- Never invent a number; grades A–E; E ranks after A–C (#25). AI only words page-computed facts; numbers checked (#27).
- Pages + one Cloudflare Worker, free tiers; no Streamlit/Render/Bhashini (#28). Farmer text only from `GU_TEXT`/`EN_TEXT`/`HI_TEXT`.
- Commits and pushes only as the user; never a Claude co-author/contributor line (#37). Push only when the lead says so.

## Check command
`python scripts/check_data.py && python -m pytest -q` then `curl https://cropwise-farmer.sydraheem01.workers.dev/api/health`
Pass = "Checked 13 files: all good.", "175 passed", and `{"ok":true,"ai":true,"voice":true}`.
