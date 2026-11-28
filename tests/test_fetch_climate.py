"""Climate script logic, tested offline with a canned NASA POWER reply (no network)."""
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("fetch_climate", Path(__file__).parent.parent / "scripts" / "fetch_climate.py")
fc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fc)

MONTHS = fc.MONTHS


def reply(rain_per_day=1.0, t=25.0, fill=-999.0, period="25-year ... (January 2001 - December 2025)"):
    month = {m: t for m in MONTHS} | {"ANN": t}
    return {"header": {"fill_value": fill, "range": period},
            "properties": {"parameter": {"T2M": month, "T2M_MAX": dict(month), "T2M_MIN": dict(month),
                                         "PRECTOTCORR": {m: rain_per_day for m in MONTHS} | {"ANN": rain_per_day}}}}


def test_rain_converted_to_mm_per_month():
    c = fc.parse(reply(rain_per_day=2.0))
    assert c["months"]["JAN"]["rain_mm"] == 62.0          # 2 mm/day x 31 days
    assert c["months"]["FEB"]["rain_mm"] == 56.5          # 2 x 28.25
    assert c["annual"]["rain_mm"] == pytest.approx(730.5)  # 2 x 365.25
    assert c["months"]["JUL"]["t2m_c"] == 25.0


def test_fill_value_is_an_error_not_a_number():
    bad = reply()
    bad["properties"]["parameter"]["T2M"]["MAR"] = -999.0
    with pytest.raises(ValueError, match="no T2M"):
        fc.parse(bad)


def test_build_needs_every_coordinate():
    with pytest.raises(ValueError, match="Beta"):
        fc.build({"Alpha": {"lat": 22, "lon": 70, "hq_town": "A"}, "Beta": {"lat": None, "lon": None, "hq_town": None}},
                 fetcher=lambda lat, lon: reply(), pause=0)


def test_build_output_shape():
    calls = []
    out = fc.build({"Alpha": {"lat": 22.5, "lon": 70.5, "hq_town": "A"}},
                   fetcher=lambda lat, lon: calls.append((lat, lon)) or reply(), pause=0)
    assert calls == [(22.5, 70.5)]
    assert out["source_id"] == "nasa_power" and out["period"].endswith("December 2025)")
    assert set(out["districts"]["Alpha"]["months"]) == set(MONTHS)


def test_request_url():
    url = fc.request_url(23.02, 72.58)
    assert url.startswith(fc.API) and "PRECTOTCORR" in url and "latitude=23.02" in url and "community=AG" in url
