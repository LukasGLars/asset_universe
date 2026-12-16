"""
run_scenario_compare.py

Read-only comparison of two portfolios, in SEK, band-rebalanced:
  1. Reactor Core C target: AVGO 20, LLY 25, Gold 10, Visa 10, global index 25, cash 10
  2. Same, with the global index sold and its 25 spread pro rata over the four
     risk assets (cash stays 10): AVGO 30.8, LLY 38.5, Gold 15.4, Visa 15.4, cash 10

Global index leg = URTH (dividend-adjusted, USD translated to SEK), the same
proxy live_tracking.py uses. LF Global Index has no price feed.
Cash = flat 2.5%/yr, the placeholder used by run_outlook_montecarlo.py.
Terminal wealth = paired block bootstrap (21-day blocks, same blocks for both
portfolios) of each portfolio's own daily returns over 12 years, starting from
today's account value with monthly contributions. Facts only: in-sample, and
the 2012-2026 window is one bull regime, so levels are optimistic; the gap
between the two is the useful part.
"""
from __future__ import annotations

import io
import sys
import warnings
from pathlib import Path

if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from asset_universe import config
from run_target_performance import band_equity, perf, fmt, HDR
from vol_target import REBAL_BAND

DATA = config.raw_data_dir()
START_WEALTH = 1_144_906     # account total 2026-12-15, SEK
MONTHLY = 6_500              # operator's stated 6-7k/month
YEARS, N_SIM, BLOCK = 12, 10_000, 21
CASH_ANN = 0.0   # RC cash earns nothing (matches live tracking, where cash is unpriced)

W1 = {"GC_F": .10, "AVGO": .20, "LLY": .25, "V": .10, "URTH": .25, "CASH": .10}
risk = {k: v for k, v in W1.items() if k not in ("URTH", "CASH")}
rt = sum(risk.values())
W2 = {k: v / rt * (1 - W1["CASH"]) for k, v in risk.items()}
W2["CASH"] = W1["CASH"]


def load(cat: str, stem: str) -> pd.Series:
    df = pd.read_parquet(DATA / cat / f"{stem}.parquet")
    df["date"] = pd.to_datetime(df["date"])
    col = "adj_close" if "adj_close" in df.columns and stem == "URTH" else "close"
    return df.set_index("date")[col].sort_index().dropna()


def main() -> None:
    fx = load("fx", "USDSEK_X")
    px = pd.DataFrame({
        "GC_F": load("commodities", "GC_F"), "AVGO": load("equities", "AVGO"),
        "LLY": load("equities", "LLY"), "V": load("equities", "V"),
        "URTH": load("benchmark", "URTH"),
    }).dropna()
    px = px.mul(fx.reindex(px.index).ffill(), axis=0).dropna()
    days = (px.index[1:] - px.index[:-1]).days
    px["CASH"] = np.concatenate([[1.0], np.cumprod((1 + CASH_ANN) ** (days / 365.25))])
    print("=" * 100)
    print(f"SCENARIOS, SEK, band {REBAL_BAND:.0%}, price/adjusted, {px.index[0].date()} -> {px.index[-1].date()}")
    for n, w in (("1) Reactor Core C target", W1), ("2) excl. LF, pro rata", W2)):
        print(f"  {n}: " + ", ".join(f"{k} {v:.1%}" for k, v in w.items()))
    print("URTH stands in for LF Global Index; cash 2.5%/yr; in-sample; one bull regime.")
    print("=" * 100)

    eq, rets = {}, {}
    for key, w in (("1", W1), ("2", W2)):
        e, n = band_equity(px[list(w)], w)
        eq[key] = e; rets[key] = e.pct_change().dropna()
        print(f"scenario {key}: {n} rebalances")
    print("\n1. BACKTEST (full window)\n" + HDR)
    print("-" * 100)
    for key, label in (("1", "1) target"), ("2", "2) excl. LF pro rata")):
        print(fmt(label, perf(eq[key])))
    for a, b, lab in (("2012-01-01", "2022-12-31", "2012-2022"), ("2023-01-01", "2026-12-31", "2023-2026")):
        print(f"  {lab}")
        for key, label in (("1", "1) target"), ("2", "2) excl. LF")):
            e = eq[key].loc[a:b]
            print(fmt("   " + label, perf(e / e.iloc[0])))
    print("\n2. CALENDAR YEARS (%)")
    yr = pd.DataFrame({k: eq[k].resample("YE").last().pct_change() * 100 for k in eq}).round(1)
    yr.columns = ["1) target", "2) excl. LF"]; yr.index = yr.index.year
    print(yr.to_string())

    print("\n2b. STRESS WINDOWS (URTH drawdowns, SEK, total return of each portfolio)")
    wins = [("2015-16 correction", "2015-08-10", "2016-02-11"), ("2018 Q4", "2018-09-20", "2018-12-24"),
            ("Covid crash", "2020-02-19", "2020-03-23"), ("2022 bear", "2022-01-03", "2022-10-12"),
            ("2025 spring", "2025-02-19", "2025-04-08")]
    print(f"{'':22}{'URTH':>9}{'1) target':>11}{'2) excl. LF':>13}")
    for name, a, b in wins:
        try:
            u = px["URTH"].loc[a:b]; r = [u.iloc[-1] / u.iloc[0] - 1]
            for k in ("1", "2"):
                e = eq[k].loc[a:b]; r.append(e.iloc[-1] / e.iloc[0] - 1)
            print(f"{name:22}{r[0]*100:8.1f}%{r[1]*100:10.1f}%{r[2]*100:12.1f}%")
        except Exception:
            print(f"{name:22}  (no data)")
    print("\n2c. EQUAL-DRIFT TEST: every asset's mean return set to the same 8%/yr (cash stays 2.5%),")
    print("    so the bull-run alpha of AVGO/LLY/Visa/Gold is removed and only risk shape differs.")
    ar = px.pct_change().dropna()
    cols = [c for c in px.columns if c != "CASH"]
    adj = ar.copy()
    for c in cols:
        adj[c] = ar[c] - ar[c].mean() + ((1.08) ** (1 / 252) - 1)
    for key, w in (("1", W1), ("2", W2)):
        r = sum(adj[c] * w[c] for c in w)            # daily-rebalanced constant mix
        e = (1 + r).cumprod()
        p = perf(e)
        print(fmt(f"{key}) {'target' if key == '1' else 'excl. LF'}", p))

    print(f"\n3. TERMINAL WEALTH, {YEARS} years, start {START_WEALTH:,} SEK, +{MONTHLY:,}/month, "
          f"{N_SIM:,} paired block-bootstrap paths")
    r1, r2 = rets["1"].values, rets["2"].values
    n = len(r1); steps = YEARS * 12; per = 21
    rng = np.random.default_rng(7)
    nb = int(np.ceil(steps * per / BLOCK))
    starts = rng.integers(0, n - BLOCK, size=(N_SIM, nb))
    idx = (starts[:, :, None] + np.arange(BLOCK)).reshape(N_SIM, -1)[:, : steps * per]
    out = {}
    for key, r in (("1", r1), ("2", r2)):
        g = (1 + r[idx]).reshape(N_SIM, steps, per).prod(axis=2)   # monthly growth
        v = np.full(N_SIM, float(START_WEALTH)); peak = v.copy(); mdd = np.zeros(N_SIM)
        for t in range(steps):
            v = v * g[:, t] + MONTHLY
            peak = np.maximum(peak, v); mdd = np.minimum(mdd, v / peak - 1)
        out[key] = (v, mdd)
    contrib = START_WEALTH + MONTHLY * steps
    print(f"{'':26}{'P10':>12}{'Median':>12}{'P90':>12}{'Mean':>12}{'Median MaxDD':>14}{'P(<contrib)':>13}")
    for key, label in (("1", "1) target"), ("2", "2) excl. LF pro rata")):
        v, m = out[key]
        p = np.percentile(v, [10, 50, 90])
        print(f"{label:26}{p[0]:12,.0f}{p[1]:12,.0f}{p[2]:12,.0f}{v.mean():12,.0f}{np.median(m)*100:13.1f}%{(v < contrib).mean()*100:12.1f}%")
    d = out["2"][0] - out["1"][0]
    print(f"\nPaired difference (2 minus 1): median {np.median(d):+,.0f}, P10 {np.percentile(d,10):+,.0f}, "
          f"P90 {np.percentile(d,90):+,.0f}; scenario 2 ahead in {(d > 0).mean()*100:.0f}% of paths")
    print(f"Contributions only (no growth): {contrib:,}")
    print("\n3b. TERMINAL WEALTH, EQUAL-DRIFT (all risk assets 8%/yr, same bootstrap blocks)")
    ad = adj.values; cols_all = list(adj.columns)
    nn = len(ad); idx2 = rng.integers(0, nn - BLOCK, size=(N_SIM, nb))
    ii = (idx2[:, :, None] + np.arange(BLOCK)).reshape(N_SIM, -1)[:, : steps * per]
    print(f"{'':26}{'P10':>12}{'Median':>12}{'P90':>12}{'Median MaxDD':>14}")
    res = {}
    for key, w in (("1", W1), ("2", W2)):
        wv = np.array([w.get(c, 0.0) for c in cols_all])
        g = (1 + (ad @ wv)[ii]).reshape(N_SIM, steps, per).prod(axis=2)
        v = np.full(N_SIM, float(START_WEALTH)); peak = v.copy(); mdd = np.zeros(N_SIM)
        for t in range(steps):
            v = v * g[:, t] + MONTHLY; peak = np.maximum(peak, v); mdd = np.minimum(mdd, v / peak - 1)
        res[key] = v
        p = np.percentile(v, [10, 50, 90])
        print(f"{'1) target' if key == '1' else '2) excl. LF pro rata':26}{p[0]:12,.0f}{p[1]:12,.0f}{p[2]:12,.0f}{np.median(mdd)*100:13.1f}%")
    d2 = res["2"] - res["1"]
    print(f"Paired difference (2 minus 1): median {np.median(d2):+,.0f}; scenario 2 ahead in {(d2 > 0).mean()*100:.0f}% of paths")
    print("\nREAD WITH: in-sample mix; 2012-2026 is an AI/bull-heavy window, so levels flatter both;"
          " pre-tax, price/adjusted, TC 10bps per leg.")


if __name__ == "__main__":
    main()
