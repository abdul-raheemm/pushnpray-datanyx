"""Turn saved CEDA monthly price tables into data/prices_gujarat.csv (P10/P50/P90 in Rs/t).

Input:  research/market/ceda_<commodity>_gujarat_monthly.csv  (month,modal_rs_q,min_rs_q,max_rs_q)
        saved from https://agmarknet.ceda.ashoka.edu.in (State = Gujarat, Calculation = Monthly).
Output: data/prices_gujarat.csv, one row per commodity, from the latest MONTHS months of modal prices.
Run from the repo root:  python scripts/build_prices.py   then  python scripts/check_data.py
"""
import csv
import sys
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cropwise.checks import SCHEMAS  # noqa: E402
from cropwise.units import rs_q_to_rs_t  # noqa: E402

MARKET = ROOT / "research" / "market"
OUT = ROOT / "data" / "prices_gujarat.csv"
MONTHS = 36  # last three years: recent enough to reflect current prices, long enough for a range
# Verified MSP (PIB releases, Rs/quintal), kept beside market prices as a reference floor.
MSP = {
    "cotton": (8267, "Kharif 2026-27, medium staple (pib_msp_kharif_2026_27)"),
    "wheat": (2610, "Rabi 2027-28 (pib_msp_rabi_2027_28)"),
}


def read_months(path):
    """[(date, modal Rs/q)] sorted oldest first. Rejects missing or non-positive prices."""
    rows = []
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            month, year = map(int, r["month"].split("/"))
            price = float(r["modal_rs_q"])
            if price <= 0:
                raise ValueError(f"{path.name}: non-positive price in {r['month']}")
            rows.append((date(year, month, 1), price))
    return sorted(rows)


def price_row(commodity, months, accessed):
    recent = months[-MONTHS:]
    if len(recent) < MONTHS:
        raise ValueError(f"{commodity}: need {MONTHS} months, have {len(recent)}")
    p10, p50, p90 = (rs_q_to_rs_t(v) for v in np.percentile([p for _, p in recent], [10, 50, 90]))
    msp_q, msp_season = MSP.get(commodity, (None, ""))
    return {
        "commodity": commodity, "price_p10_rs_t": round(p10), "price_p50_rs_t": round(p50), "price_p90_rs_t": round(p90),
        "n_obs": len(recent), "period_start": recent[0][0].isoformat(), "period_end": recent[-1][0].isoformat(),
        "markets": "Gujarat state monthly average of modal prices (all reporting APMCs)",
        "msp_rs_t": "" if msp_q is None else rs_q_to_rs_t(msp_q), "msp_season": msp_season,
        "evidence_grade": "B", "source_id": "ceda_agmarknet", "accessed": accessed,
        "notes": f"P10/P50/P90 of {len(recent)} monthly modal prices (Rs/q x 10); raw table research/market/{commodity} file; "
                 "CEDA data from DMI/Agmarknet",
    }


# Estimates (grade E, DECISIONS #25) for commodities with no CEDA series: the band between two official MSPs.
# P50 = their geometric mean, the median of the log-normal the engine fits through P10/P90. Not a market price.
MSP_BANDS = {
    "mustard": ((6200, "pib_msp_rabi_2026_27"), (6613, "pib_msp_rabi_2027_28"), "Rabi 2027-28 (pib_msp_rabi_2027_28)"),
}


def msp_band_row(commodity, accessed):
    (low, _), (high, src), season = MSP_BANDS[commodity]
    return {
        "commodity": commodity, "price_p10_rs_t": rs_q_to_rs_t(low), "price_p50_rs_t": round(rs_q_to_rs_t((low * high) ** 0.5)),
        "price_p90_rs_t": rs_q_to_rs_t(high), "n_obs": 2, "period_start": "2026-04-01", "period_end": "2027-04-01",
        "markets": "MSP band, not a market price (CEDA unavailable)", "msp_rs_t": rs_q_to_rs_t(high), "msp_season": season,
        "evidence_grade": "E", "source_id": src, "accessed": accessed,
        "notes": f"ESTIMATE: MSP RMS 2026-27 Rs {low}/q (pib_msp_rabi_2026_27) to RMS 2027-28 Rs {high}/q; P50 = geometric mean",
    }


def build(market_dir=MARKET, accessed=None):
    accessed = accessed or date.today().isoformat()
    files = sorted(Path(market_dir).glob("ceda_*_gujarat_monthly.csv"))
    if not files:
        raise ValueError(f"No ceda_*_gujarat_monthly.csv files in {market_dir}")
    rows = [price_row(f.name[len("ceda_"):-len("_gujarat_monthly.csv")], read_months(f), accessed) for f in files]
    have = {r["commodity"] for r in rows}
    return rows + [msp_band_row(c, accessed) for c in MSP_BANDS if c not in have]   # a CEDA series always wins


if __name__ == "__main__":
    rows = build()
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SCHEMAS["prices_gujarat.csv"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['commodity']:10} P10 {r['price_p10_rs_t']:>7,} P50 {r['price_p50_rs_t']:>7,} P90 {r['price_p90_rs_t']:>7,} Rs/t "
              f"({r['period_start']} to {r['period_end']}, n={r['n_obs']})")
    print(f"wrote {OUT.relative_to(ROOT)}")
