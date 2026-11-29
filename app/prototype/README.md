# Dashboards (classic and Cropwise World)

Both pages run the browser engine (`engine.js`) on the real, sourced data bundle. Nothing here is sample data.

| Page | Edit | Built files | Links |
|---|---|---|---|
| Classic dashboard | `dashboard.template.html` | `dashboard.html` (claude.ai), `index.html`, `../farmer/public/dashboard/index.html` | https://claude.ai/artifact/Uaehweu1aqxAuB2KMPSeFZ · https://cropwise-farmer.sydraheem01.workers.dev/dashboard/ |
| Cropwise World (3D) | `world.template.html`, `world.js` | `world.html` (claude.ai), `world_index.html`, `../farmer/public/world/index.html` | https://claude.ai/artifact/PrZEKi1wPVBiiPu3ELTJDp · https://cropwise-farmer.sydraheem01.workers.dev/world/ |

Shared source files: `engine.js` (browser engine), `ai.js` (AI features, page side), `data/*.json` (exported bundle).

## Rebuild
```text
python scripts/export_json.py      # after any data/ change
python scripts/build_dashboard.py  # after any template, engine.js, world.js, ai.js or data change
```
Never edit the built files; they are overwritten. Open `index.html` or `world_index.html` locally, or serve the folder
(`python -m http.server 8765 -d app/prototype`). AI features appear only on the Worker site (they need `/api/*`).

## Screens
- Classic: Overview · Crop recommender · Data quality · Back-test (`#overview`, `#recommender`, `#sources`, `#backtest`).
- World: one district per screen (`#kachchh`, `#junagadh`, …), landmarks, Soil lab, Tour.
Details: `docs/UX_FLOWS.md`.
