# Dashboard prototype (HTML/JS)

Clickable demo of the researcher / department dashboard. No build step.

- **Open:** double-click `index.html` (needs internet for Plotly + fonts).
- **Shared link:** https://claude.ai/artifact/Uaehweu1aqxAuB2KMPSeFZ (private; share it from the page's Share menu)
- **Edit:** change `dashboard.html` (the published file), then rebuild `index.html`:
  ```bash
  (printf '<!doctype html>\n<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'; cat dashboard.html) > index.html
  ```

## Screens
Overview (KPIs, bubble map, region cards, district bar) · Crop recommender · Data quality · Back-test. Hash links work: `#overview`, `#recommender`, `#sources`, `#backtest`.

## What is real vs sample
- **Real, sourced:** district areas (`data/gujarat_salt_affected_by_district.csv`), state totals, area estimates, trial facts and grades (data brief §4), groundnut FAO threshold.
- **SAMPLE:** each crop's `s:{thr, slope, y, price, cost}` and `max` in `CROPS`. Replace them with `data/crop_master.csv` values once filled. The UI tags these as "Sample data".
- District bubbles sit at approximate HQ coordinates on a hand-drawn schematic outline (the hosted page can't load map tiles).

## Next
Swap the in-page JS engine for the real `cropwise` engine output (export JSON from Python, load it here), or port the views to Streamlit.
