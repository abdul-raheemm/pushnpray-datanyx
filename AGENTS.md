# Agent and teammate rules (Cropwise)

Claude Code, Cursor, Codex, Copilot and Windsurf all read this file. `CLAUDE.md` imports it.

## 1. Read before any task
1. `docs/CONTEXT.md`: the one-screen overview.
2. `docs/team/TEAM.md`: who owns what, the task board and blockers.
3. The current user's file, `docs/team/<name>.md`. If you don't know who the user is, ask.
4. The doc for the area you're touching:

| Touching | Read |
| -------- | ---- |
| Engine (`cropwise/`) | ARCHITECTURE, API, DATABASE, TESTING |
| Data (`data/`) | DATABASE, `research/gujarat/GUJARAT_DATA_BRIEF.md` |
| Dashboard (`app/`) | UX_FLOWS, DESIGN_SYSTEM, API |
| Voice | UX_FLOWS (flow 2), API (external services), SECURITY |
| Slides / content | PRD, research/ |

## 2. Hard rules
- **Collecting or adding data:** follow `docs/DATA_RETRIEVAL.md`. Use that file's card and its GOLDEN RULES, output only the exact CSV header given there, list the source URL and page for every number, and finish by running `python scripts/check_data.py`. If you can't find a number in a source, leave the cell empty and write `insufficient data`.
- **Never invent a number.** Every value needs a source URL, a date and an evidence grade (A to D). If any of these is missing, write "insufficient data" or `UNVERIFIED`.
- **Ranges, not points.** Use explicit units (dS/m, t/ha, q/ha, Rs/ha, Mha, lakh ha). Do unit conversions in code, in one place only (`cropwise/units.py`).
- **Engine stays UI-free.** `cropwise/` must never import Streamlit. Any change to yield or economics code needs a test.
- **Saline ≠ sodic.** Don't apply saline thresholds to sodic soil without saying so.
- **No machine-translated advice.** Farmer-facing text comes only from the reviewed Gujarati templates.
- **No secrets in git.** Keys go in `.env` or the host's secrets store. The pre-commit hook (`scripts/hooks/pre-commit`, enabled with `git config core.hooksPath scripts/hooks`) blocks commits that look like they contain one. Never bypass it with `--no-verify`.
- Don't reopen decisions in `docs/DECISIONS.md` without the team lead. If a request conflicts with one, stop and ask.
- Stay inside the user's owned areas (TEAM.md → Ownership). If a task needs a change in someone else's area, write it under "Needs from others" in the user's file.

## 3. Hackathon mode
Build in the order the PRD gives (engine → dashboard → economics/nutrition → back-test → seed/info → voice). Ship the demo path first, then polish.

## 4. After every task
1. Update `docs/team/<name>.md` (Now / Done / Blockers / Handoff).
2. Update only your task's row in `docs/team/TEAM.md`.
3. If you changed a shared contract (crop table columns, engine function signature, env var names, folders), update the relevant doc and append a line to `docs/DECISIONS.md`.
4. New research goes in `research/` (see `research/README.md`). Numbers that get used go into `data/` with a source and a grade.
5. Commit docs and code together. Keep commits small and messages clear.

## 5. Git
- Branch per person or feature: `<name>/<feature>`. Pull before you start, and merge small and often.
- If `TEAM.md` has a merge conflict, keep both sides' rows.
