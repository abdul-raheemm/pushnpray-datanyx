# Code Style

- Python 3.11+. Format with `ruff format`; lint with `ruff check`. Type hints on public functions.
- Names: `snake_case` for functions, variables and files; `PascalCase` for dataclasses; `UPPER_CASE` for constants.
- Units go in the names: `ece_dsm`, `yield_t_ha`, `price_rs_t`, `area_ha`.
- Keep the engine vectorised with NumPy (no per-draw Python loops in the final version).
- Pure functions in `cropwise/`. No file or network I/O except in `data.py`.
- Seeded RNG: `np.random.default_rng(seed)`. Never use global `np.random`.
- Errors: raise `ValueError` with a clear message, and never swallow exceptions silently. In the pages, catch errors and show a plain message with a fallback.
- Comments explain *why*, and cite the source for any constant: `# FAO I&D 29 Table A1.1`.
- No new dependency without a DECISIONS.md line. Keep `requirements.txt` short.
- Pages: edit `*.template.html` and the shared JS (`engine.js`, `world.js`, `ai.js`); rebuild with `scripts/build_dashboard.py`. Escape every value before it joins HTML.
- Worker (`app/farmer/src/`): validate every input, keep keys in secrets, return `{error}` with a plain message.
- Don't touch files outside your owned area without asking (see TEAM.md).
