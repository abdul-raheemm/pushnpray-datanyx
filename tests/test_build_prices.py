import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("build_prices", Path(__file__).parent.parent / "scripts" / "build_prices.py")
bp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bp)


def write(dir_, name, prices):
    lines = ["month,modal_rs_q,min_rs_q,max_rs_q"]
    for i, p in enumerate(prices):                       # oldest first, from 01/2020
        lines.append(f"{i % 12 + 1:02d}/{2020 + i // 12},{p},{p},{p}")
    (dir_ / f"ceda_{name}_gujarat_monthly.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_uses_latest_36_months_and_converts_to_rs_per_tonne(tmp_path):
    write(tmp_path, "wheat", [1] * 12 + list(range(100, 136)))   # 12 old months ignored
    row = bp.build(tmp_path, accessed="2026-11-28")[0]
    # numpy percentile of 100..135: P10 = 103.5, P50 = 117.5, P90 = 131.5 (Rs/q) -> x10 Rs/t
    assert (row["price_p10_rs_t"], row["price_p50_rs_t"], row["price_p90_rs_t"]) == (1035, 1175, 1315)
    assert row["n_obs"] == 36 and row["period_start"] == "2021-01-01" and row["period_end"] == "2023-12-01"
    assert row["msp_rs_t"] == 26100 and row["source_id"] == "ceda_agmarknet"


def test_too_few_months_is_an_error(tmp_path):
    write(tmp_path, "cumin", [100] * 10)
    with pytest.raises(ValueError, match="need 36 months"):
        bp.build(tmp_path)


def test_non_positive_price_is_an_error(tmp_path):
    write(tmp_path, "castor", [100] * 35 + [0])
    with pytest.raises(ValueError, match="non-positive"):
        bp.build(tmp_path)


def test_real_market_files_build():
    rows = {r["commodity"]: r for r in bp.build()}
    assert {"cotton", "wheat"} <= set(rows)
    assert all(r["price_p10_rs_t"] <= r["price_p50_rs_t"] <= r["price_p90_rs_t"] for r in rows.values())
