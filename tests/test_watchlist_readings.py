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
