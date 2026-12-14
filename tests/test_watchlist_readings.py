import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))
import run_watchlist_readings as w


def _s(vals):
    return pd.Series(vals, index=pd.bdate_range("2026-01-01", periods=len(vals)))


def test_readings_basic():
    px = _s([100.0] * 60 + [110.0] * 5)
    spy = _s([100.0] * 65)
    r = w.readings(px, spy)
    assert r["price"] == 110.0
    assert r["vs_ma50"] > 0
    assert round(r["r5"], 4) == 0.10
    assert r["rs20"] > 0
    assert not r["crash5d"]


def test_crash_flag_and_short_history():
    px = _s([100.0] * 60 + [88.0] * 5)
    assert w.readings(px, _s([100.0] * 65))["crash5d"]
    assert w.readings(_s([100.0] * 30), _s([100.0] * 65)) is None


def _rows(vals, start=2024):
    return [{"quarter": f"{start + i // 4}Q{i % 4 + 1}", "value": v} for i, v in enumerate(vals)]


def test_rolling_growth_level_and_growth_kind():
    assert round(w.rolling_growth(_rows([100] * 4 + [110] * 4)), 6) == 10.0
    assert w.rolling_growth(_rows([100] * 7)) is None
    assert w.rolling_growth(_rows([10, 20, 30, 40]), "growth") == 25.0


def test_sightline_line_floor_cut_on_rolling():
    e = {"readings": _rows([100] * 4 + [110] * 4), "floor_growth_pct": 20}
    assert w.sightline_line(e) == "HOLD  (2025Q4: 110 (+10% YoY)); rolling 4q +10.0% vs floor 20%: CUT"
    e["floor_growth_pct"] = 5
    assert w.sightline_line(e).endswith("floor 5%: above")


def test_rolling_smooths_one_weak_quarter():
    # one soft quarter (+2%) inside a +20% year does not breach a 10% floor
    e = {"readings": _rows([100] * 4 + [120, 120, 120, 102]), "floor_growth_pct": 10}
    assert w.sightline_line(e).endswith("above")


def test_sightline_line_growth_kind_and_cut():
    e = {"readings": _rows([5, -1]), "kind_readings": "growth", "floor_growth_pct": 3}
    assert w.sightline_line(e).startswith("CUT  (2024Q2: -1% YoY)")


def test_sightline_line_without_history():
    assert w.sightline_line({"readings": "not recorded yet"}) is None
    assert w.sightline_line({}) is None


def test_watchlist_toml_readings_parse():
    import tomllib
    cfg = tomllib.loads((Path(__file__).parent.parent / "config" / "watchlist.toml").read_text(encoding="utf-8"))
    for t in ("PLTR", "NOW", "APP", "ISRG", "TER", "ETN"):
        assert w.sightline_line(cfg[t]) is not None
