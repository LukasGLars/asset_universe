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


def test_relative_band_triggers_inside_an_absolute_band():
    px = _px([10, 11.2], [20, 20])           # A drifts to 52.8% vs 50%: 2.8pp
    assert lt.model_nav(px, T, band=0.10)[1] == 0
    assert lt.model_nav(px, T, band=0.10, rel_band=0.05)[1] == 1    # 5% of 50% = 2.5pp
    assert lt.model_nav(px, T, band=0.10, rel_band=0.30)[1] == 0    # 30% of 50% = 15pp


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
    last = {"A": idx[-1], lt.BENCH: idx[-1], "B": pd.Timestamp("2026-11-20")}
    text = "\n".join(lt.format_lines(nav, bench, last, 0))
    assert "Reactor Core C : +4.0%" in text and "+1.0%" in text and "+3.0% pp" in text and "ahead" in text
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
    # No LF + Saab (2026-12-21): Saab is in the live structure, LF is sold (target 0).
    assert "Saab" in {p["name"] for p in held} and lt.PROXIED_LEG not in {p["name"] for p in held}


def test_all_index_model_equals_the_benchmark_with_a_lagging_nav():
    # LF NAV publishes a day late: its 2026-12-01 bar is missing. A model that
    # is 100% LF must still report exactly the benchmark's return (same base).
    idx = pd.bdate_range("2026-11-28", periods=5)
    lf = pd.Series([100.0, np.nan, 103.0, 101.0, 106.0], index=idx).dropna()
    nav, _ = lt.model_nav(pd.DataFrame({"LF Global Index": lf}), {"LF Global Index": 1.0}, band=0.10)
    text = "\n".join(lt.format_lines(nav, lf, {"LF Global Index": lf.index[-1]}, 0))
    assert "Reactor Core C : +6.0%" in text and f"{lt.BENCH}: +6.0%" in text and "+0.0% pp" in text


# ── actual account return ────────────────────────────────────────────────────
def _hist(*days):
    rows = []
    for d, pos in days:
        for n, (sh, px, val) in pos.items():
            rows.append({"date": d, "name": n, "shares": sh, "price_sek": px, "value_sek": val})
    return pd.DataFrame(rows)


def test_trade_nets_to_zero_and_deposit_is_removed():
    h = _hist(("2026-12-01", {"A": (10, 100, 1000), "Cash": (0, None, 1000)}),
              ("2026-12-02", {"A": (15, 110, 1650), "Cash": (0, None, 500)}),    # bought 5 A with 500 cash, +10%
              ("2026-12-03", {"A": (15, 110, 1650), "Cash": (0, None, 1500)}))   # deposit 1000
    r = lt.account_returns(h)
    assert r.loc["2026-12-02", "flow"] == pytest.approx(50)      # 5 shares at 110 - 500 cash: buy filled below the close
    assert r.loc["2026-12-03", "flow"] == pytest.approx(1000)
    assert r.loc["2026-12-03", "ret"] == pytest.approx(0)
    assert r.loc["2026-12-02", "ret"] == pytest.approx((2150 - 50) / 2000 - 1)


def test_trade_recorded_across_two_days_does_not_distort_the_return():
    one = _hist(("2026-12-01", {"A": (10, 100, 1000), "Cash": (0, None, 1000)}),
                ("2026-12-02", {"A": (10, 100, 1000), "Cash": (0, None, 500)}),        # cash left, shares not yet recorded
                ("2026-12-03", {"A": (15, 100, 1500), "Cash": (0, None, 500)}))
    r = lt.account_returns(one)
    assert (1 + r["ret"]).prod() - 1 == pytest.approx(0) and r["flow"].sum() == pytest.approx(0)


def test_new_and_removed_positions_count_as_flows_at_their_price():
    h = _hist(("2026-12-01", {"A": (10, 100, 1000)}), ("2026-12-02", {"A": (10, 100, 1000), "B": (2, 50, 100)}))
    assert lt.account_returns(h).iloc[0]["flow"] == pytest.approx(100)


def test_record_snapshot_upserts_by_date(tmp_path):
    p = tmp_path / "h.csv"
    lt.record_snapshot([{"name": "A", "shares": 1, "price_sek": 10, "value_sek": 10}], "2026-12-01", p)
    lt.record_snapshot([{"name": "A", "shares": 2, "price_sek": 10, "value_sek": 20}], "2026-12-01", p)
    lt.record_snapshot([{"name": "A", "shares": 2, "price_sek": 11, "value_sek": 22}], "2026-12-02", p)
    h = pd.read_csv(p)
    assert list(h["value_sek"]) == [20, 22]


def test_account_line_waits_then_reports():
    h = _hist(("2026-12-01", {"A": (10, 100, 1000)}))
    assert "WAITING" in lt.account_line(h)
    h = _hist(("2026-12-01", {"A": (10, 100, 1000)}), ("2026-12-02", {"A": (10, 105, 1050)}))
    assert "Your account   : +5.0%" in lt.account_line(h)


def test_live_history_is_seeded_and_reconciles():
    h = pd.read_csv(lt.HISTORY)
    assert h["date"].min() == "2026-10-22"
    r = lt.account_returns(h)
    # the 2026-11-20 LF deposit and the Visa trade split over 11-24/25
    assert r.loc["2026-11-20", "flow"] == pytest.approx(12472, abs=5)
    assert abs(r.loc["2026-11-24", "flow"] + r.loc["2026-11-25", "flow"]) < 500


def test_save_series_rebases_and_aligns(tmp_path):
    idx = pd.to_datetime(["2026-12-01", "2026-12-02", "2026-12-03"])
    nav = pd.Series([100.0, 101.0, 102.0], index=idx)
    bench = pd.Series([50.0, 49.0], index=idx[:2])          # one bar behind: carried forward
    acct = pd.DataFrame({"ret": [0.01, 0.02]}, index=idx[1:])
    out = lt.save_series(nav, bench, acct, path=str(tmp_path / "s.csv"))
    assert list(out.columns) == ["model", "bench", "account"]
    assert out["model"].iloc[0] == 100 and out["bench"].iloc[0] == 100
    assert round(out["bench"].iloc[-1], 2) == 98.0
    assert round(out["account"].iloc[-1], 2) == 103.02


def test_asset_series_current_holdings_only(tmp_path):
    h = pd.DataFrame({
        "date": ["2026-12-01"] * 3 + ["2026-12-02"] * 3,
        "name": ["A", "B", "Cash"] * 2,
        "shares": [1, 0, 0] * 2,
        "price_sek": [100.0, 50.0, float("nan")] * 2,
        "value_sek": [100.0, 0, 10.0] * 2,
    })
    h.loc[3, "price_sek"] = 110.0
    a = lt.asset_series(h)
    assert list(a.columns) == ["A"]               # sold B and unpriced Cash are left out
    assert round(a["A"].iloc[-1], 2) == 110.0
    idx = pd.to_datetime(["2026-12-01", "2026-12-02"])
    out = lt.save_series(pd.Series([100.0, 101.0], index=idx), pd.Series([10.0, 10.0], index=idx),
                         None, path=str(tmp_path / "s.csv"), assets=a)
    assert "A" in out.columns


def test_exclude_leg_pro_rata_and_cap():
    import live_tracking as lt
    t = {"A": .2, "B": .25, "C": .2, "LF": .25, "Cash": .1}
    r = lt.exclude_leg(t, "LF", {"A", "B", "C"}, {"A": .25})
    assert abs(sum(r.values()) - 1) < 1e-9 and r["Cash"] == .1 and "LF" not in r
    assert abs(r["A"] - .25) < 1e-9 and abs(r["B"] / r["C"] - 1.25) < 1e-9
    r2 = lt.exclude_leg(t, "LF", {"A", "B", "C"})
    assert abs(r2["A"] / r2["B"] - .8) < 1e-9


def test_m2_slot_targets_replace_saab_only():
    import live_tracking as lt
    assert lt.m2_slot_targets("Saab") == lt.M2_TARGETS
    t = lt.m2_slot_targets("AppLovin")
    assert "Saab" not in t and t["AppLovin"] == lt.M2_TARGETS["Saab"]
    assert abs(sum(t.values()) - 1) < 1e-9
    assert {k: w for k, w in t.items() if k != "AppLovin"} == {k: w for k, w in lt.M2_TARGETS.items() if k != "Saab"}


def test_exlf_slot_models_are_saab_and_applovin():
    import live_tracking as lt
    assert {leg for leg, _ in lt.EXLF_SLOT_MODELS.values()} == {"Saab", "AppLovin"}
    assert dict(lt.EXLF_SLOT_MODELS.values())["Saab"] == lt.SAAB_POS


def test_slot_exlf_targets_spread_lf_pro_rata():
    import live_tracking as lt
    for col, (leg, _) in lt.EXLF_SLOT_MODELS.items():
        t = lt.m2_slot_exlf_targets(leg, {"Broadcom": .28, "Eli Lilly": .45})
        assert lt.PROXIED_LEG not in t and abs(sum(t.values()) - 1) < 1e-9
        assert t[lt.CASH_LEG] == lt.M2_TARGETS[lt.CASH_LEG]
        # Broadcom is held at its 25% spread cap (not the 28% trim cap); the rest scale pro rata
        assert t["Broadcom"] == .25
        src_t = lt.m2_slot_targets(leg)
        ratios = {round(t[n] / src_t[n], 9) for n in t if n not in (lt.CASH_LEG, "Broadcom")}
        assert len(ratios) == 1 and ratios.pop() > 1


def test_spread_caps_tighten_but_never_loosen():
    import live_tracking as lt
    assert lt.spread_caps({"Broadcom": .28})["Broadcom"] == .25
    assert lt.spread_caps({"Broadcom": .20})["Broadcom"] == .20
    assert lt.spread_caps(None) == lt.SPREAD_CAPS
    assert lt.spread_caps({"Eli Lilly": .45})["Eli Lilly"] == .45


def test_no_lf_model_keeps_broadcom_off_its_trim_cap():
    import tomllib, live_tracking as lt
    cfg = tomllib.load(open("config/portfolio.toml", "rb"))["positions"]
    base = dict(lt.STRUCTURE_C)       # the config now holds No LF + Saab; the No LF model is defined on Structure C
    caps = {p["name"]: float(p["max_weight"]) for p in cfg if p.get("max_weight")}
    t = lt.exclude_leg(base, lt.PROXIED_LEG, set(base) - {lt.CASH_LEG}, lt.spread_caps(caps))
    assert t["Broadcom"] == .25 < caps["Broadcom"] and abs(sum(t.values()) - 1) < 1e-9


def test_m2_targets_sum_to_one_and_respect_avgo_cap():
    import live_tracking as lt
    assert abs(sum(lt.M2_TARGETS.values()) - 1) < 1e-9
    assert lt.M2_TARGETS["Broadcom"] <= .25


def test_structure_c_is_frozen_and_sums_to_one():
    # The LF 25 / No LF comparison models read this, not the config (which holds the live structure).
    import live_tracking as lt
    assert abs(sum(lt.STRUCTURE_C.values()) - 1) < 1e-9
    assert lt.STRUCTURE_C["LF Global Index"] == .25 and lt.STRUCTURE_C["Broadcom"] == .20


def test_account_line_leaves_out_the_rainy_day_reserve():
    # Spiltan / War Chest are outside the structure: a flat reserve must not dilute the return.
    h = _hist(("2026-12-01", {"A": (10, 100, 1000), "Spiltan Räntefond": (5, 200, 1000), "War Chest": (0, None, 19)}),
              ("2026-12-02", {"A": (10, 110, 1100), "Spiltan Räntefond": (5, 200, 1000), "War Chest": (0, None, 19)}))
    r = lt.account_returns(h)
    assert r.iloc[0]["ret"] == pytest.approx(0.10) and r.iloc[0]["tpv"] == pytest.approx(1100)
