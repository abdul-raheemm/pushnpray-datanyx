"""Fetch monthly climate normals for each district HQ from NASA POWER -> data/climate_gujarat.json.

Run from the repo root:  python scripts/fetch_climate.py
Needs internet, no API key. Coordinates come from data/district_meta.csv (lat, lon).
Re-run when district coordinates change, then run scripts/export_json.py and commit both outputs.
"""
import calendar
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cropwise.checks import DATA  # noqa: E402
from cropwise.data import load_all  # noqa: E402

API = "https://power.larc.nasa.gov/api/temporal/climatology/point"
# NASA defines T2M_MAX/T2M_MIN as the hottest/coldest HOUR in the period (extremes, not average daily highs/lows).
PARAMS = {"T2M": "t2m_c", "T2M_MAX": "t2m_highest_c", "T2M_MIN": "t2m_lowest_c", "PRECTOTCORR": "rain_mm_day"}
MONTHS = [m.upper() for m in calendar.month_abbr[1:]]
# Average days per month over a 4-year cycle (Feb 28.25), to turn mm/day normals into mm/month.
DAYS = {m: (28.25 if i == 2 else calendar.monthrange(2001, i)[1]) for i, m in enumerate(MONTHS, start=1)}
OUT = DATA / "climate_gujarat.json"
NOTES = ("NASA POWER MERRA-2 grid (about 0.5 x 0.625 degrees), so HQs close together can share one grid cell "
         "(Kheda/Nadiad and Vadodara do). Rainfall is indicative only: for Bharuch NASA gives about 1,383 mm/yr "
         "(2001-2025) while Chinchmalatpure (chinchmalatpure_iscar) reports 753 mm average for 1975-2011. "
         "Check against IMD before using rainfall in decisions.")


def request_url(lat, lon):
    query = {"parameters": ",".join(PARAMS), "community": "AG", "latitude": lat, "longitude": lon, "format": "JSON"}
    return f"{API}?{urllib.parse.urlencode(query)}"


def fetch(lat, lon, attempts=3):
    """GET one point. Retries network hiccups; any other problem stops with a clear error."""
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request_url(lat, lon), timeout=60) as resp:
                return json.load(resp)
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt == attempts:
                raise RuntimeError(f"NASA POWER did not answer for ({lat}, {lon}) after {attempts} tries: {err}") from err
            time.sleep(5 * attempt)


def parse(payload):
    """NASA POWER JSON -> {months: {JAN: {...}}, annual: {...}, period}. Missing values raise, never get filled in."""
    values, fill = payload["properties"]["parameter"], payload["header"]["fill_value"]
    for name in PARAMS:
        bad = [k for k, v in values[name].items() if v == fill or v is None]
        if bad:
            raise ValueError(f"NASA POWER has no {name} for {bad}.")
    months = {}
    for m in MONTHS:
        row = {PARAMS[p]: values[p][m] for p in ("T2M", "T2M_MAX", "T2M_MIN")}
        row["rain_mm"] = round(values["PRECTOTCORR"][m] * DAYS[m], 1)
        months[m] = row
    annual = {PARAMS[p]: values[p]["ANN"] for p in ("T2M", "T2M_MAX", "T2M_MIN")}
    annual["rain_mm"] = round(sum(r["rain_mm"] for r in months.values()), 1)
    return {"months": months, "annual": annual, "period": payload["header"]["range"]}


def build(districts, fetcher=fetch, pause=1.0):
    missing = sorted(name for name, d in districts.items() if d["lat"] is None or d["lon"] is None)
    if missing:
        raise ValueError(f"These districts have no lat/lon in data/district_meta.csv: {', '.join(missing)}")
    out = {}
    for i, (name, d) in enumerate(sorted(districts.items())):
        if i:
            time.sleep(pause)  # be polite to the free API
        out[name] = {"hq_town": d["hq_town"], "lat": d["lat"], "lon": d["lon"], **parse(fetcher(d["lat"], d["lon"]))}
    periods = {v.pop("period") for v in out.values()}
    if len(periods) != 1:
        raise ValueError(f"NASA returned different averaging periods: {periods}")
    return {
        "source_id": "nasa_power", "accessed": time.strftime("%Y-%m-%d"), "api": API, "period": periods.pop(),
        "units": {
            "t2m_c": "average air temperature at 2 m, deg C",
            "t2m_highest_c": "hottest hour in the period (NASA T2M_MAX), deg C; not the average daily high",
            "t2m_lowest_c": "coldest hour in the period (NASA T2M_MIN), deg C; not the average daily low",
            "rain_mm": "mm per month (PRECTOTCORR mm/day x days in month); annual = sum of months",
        },
        "notes": NOTES,
        "districts": out,
    }


if __name__ == "__main__":
    climate = build(load_all().districts)
    OUT.write_text(json.dumps(climate, ensure_ascii=False, indent=1), encoding="utf-8")
    for name, c in climate["districts"].items():
        print(f"{name:14} {c['annual']['t2m_c']:5.1f} C  {c['annual']['rain_mm']:7.1f} mm/yr")
    print(f"\nwrote {OUT.relative_to(ROOT)}  ({climate['period']})")
