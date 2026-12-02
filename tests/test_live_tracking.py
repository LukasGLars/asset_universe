import numpy as np
import pandas as pd
import pytest

import live_tracking as lt

T = {"A": 0.5, "B": 0.4, "Cash": 0.1}


def _px(a, b, start="2026-12-01"):
    idx = pd.bdate_range(start, periods=len(a))
    return pd.DataFrame({"A": a, "B": b}, index=idx)


def test_nav_matches_hand_calculation_without_rebalance():
    nav, n = lt.model_nav(_px([10, 11, 12], [20, 20, 18]), T, band=0.10)
    # 100 * (0.5*12/10 + 0.4*18/20 + 0.1) = 60 + 36 + 10
    assert nav.iloc[0] == pytest.approx(100) and nav.iloc[-1] == pytest.approx(106) and n == 0


def test_rebalances_when_out_of_band_and_resets_weights():
    nav, n = lt.model_nav(_px([10, 20, 20], [20, 20, 10]), T, band=0.10)
    # day 2: A 100 / B 40 / cash 10 -> NAV 150, A at 67% -> rebalance
    assert nav.iloc[1] == pytest.approx(150)
    # day 3 from 75/60/15 holdings-at-target: B halves -> 75 + 30 + 15 (B now 25%: rebalances again)
    assert nav.iloc[-1] == pytest.approx(120) and n == 2


def test_cap_forces_a_rebalance_inside_the_band():
    nav, n = lt.model_nav(_px([10, 11.5], [20, 20]), T, band=0.50, caps={"A": 0.52})
    assert n == 1


def test_starts_at_the_start_date_and_ignores_earlier_bars():
    px = _px([5, 10, 12], [20, 20, 20], start="2026-11-28")   # Fri 28, Mon 1, Tue 2
    nav, _ = lt.model_nav(px, T, band=0.10, start="2026-12-01")
    assert nav.index[0] == pd.Timestamp("2026-12-01") and nav.iloc[-1] == pytest.approx(110)


def test_missing_bar_is_carried_forward_not_dropped():
    px = _px([10, np.nan, 12], [20, 21, 22])
    nav, _ = lt.model_nav(px, T, band=0.10)
    assert len(nav) == 3


def test_format_reports_difference_and_flags_stale_inputs():
    idx = pd.bdate_range("2026-12-01", periods=3)
    nav = pd.Series([100, 102, 104], index=idx)
    bench = pd.Series([200, 201, 202], index=idx)
    last = {"A": idx[-1], "LF Global Index": idx[-1], "B": pd.Timestamp("2026-11-20")}
    text = "\n".join(lt.format_lines(nav, bench, last, 0))
    assert "Structure C    : +4.0%" in text and "+1.0%" in text and "+3.0% pp" in text and "ahead" in text
    assert "STALE          : B" in text


def test_format_waits_for_a_second_close():
    idx = pd.bdate_range("2026-12-01", periods=1)
    text = "\n".join(lt.format_lines(pd.Series([100.0], index=idx), pd.Series([1.0], index=idx),
                                     {"A": idx[-1]}, 0))
    assert "WAITING" in text and "unavailable" not in text


def test_live_targets_have_prices_except_cash():
    import tomllib
    cfg = tomllib.load(open("config/portfolio.toml", "rb"))
    held = [p for p in cfg["positions"] if float(p.get("target_weight") or 0) > 0]
    unpriced = [p["name"] for p in held if not (p.get("ticker") and p.get("category"))]
    assert unpriced == ["Reactor Core Cash"]
    assert lt.BENCH in {p["name"] for p in held}


def test_all_index_model_equals_the_benchmark_with_a_lagging_nav():
    # LF NAV publishes a day late: its 2026-12-01 bar is missing. A model that
    # is 100% LF must still report exactly the benchmark's return (same base).
    idx = pd.bdate_range("2026-11-28", periods=5)
    lf = pd.Series([100.0, np.nan, 103.0, 101.0, 106.0], index=idx).dropna()
    nav, _ = lt.model_nav(pd.DataFrame({"LF Global Index": lf}), {"LF Global Index": 1.0}, band=0.10)
    text = "\n".join(lt.format_lines(nav, lf, {"LF Global Index": lf.index[-1]}, 0))
    assert "Structure C    : +6.0%" in text and "LF Global Index: +6.0%" in text and "+0.0% pp" in text
