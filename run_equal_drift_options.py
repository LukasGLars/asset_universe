"""
run_equal_drift_options.py

Read-only. Four portfolio options tested with the bull-run alpha removed:
every risk asset's mean daily return is set to the same annual drift (8%, then
5% as a harsher case); volatility, correlations and crash shapes are kept.
Cash stays 2.5%/yr. SEK, band-rebalanced. URTH stands in for LF.
Terminal wealth: paired block bootstrap, 12 years, start 1,144,906 SEK, +6,500/month.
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
from run_target_performance import band_equity, perf
from run_scenario_compare import load, CASH_ANN, START_WEALTH, MONTHLY, YEARS, N_SIM, BLOCK
from vol_target import REBAL_BAND

OPTIONS = {
    "With LF (today)":      {"GC_F": 10, "CASH": 10, "LLY": 25, "V": 10, "AVGO": 20, "URTH": 25},
    "Pro rata, AVGO cap":   {"GC_F": 14.4, "CASH": 10, "LLY": 36.1, "V": 14.4, "AVGO": 25},
    "Grid top split":       {"GC_F": 10, "CASH": 20, "LLY": 40, "V": 10, "AVGO": 20},
    "Cash kept at 10":      {"GC_F": 15, "CASH": 10, "LLY": 40, "V": 10, "AVGO": 25},
    "Defensive A (Au20 Ca20)": {"GC_F": 20, "CASH": 20, "LLY": 30, "V": 10, "AVGO": 20},
    "Defensive B (Au25 Ca20)": {"GC_F": 25, "CASH": 20, "LLY": 25, "V": 10, "AVGO": 20},
    "Defensive C (Au20 Ca25)": {"GC_F": 20, "CASH": 25, "LLY": 25, "V": 10, "AVGO": 20},
    "URTH index only":      {"URTH": 100},
}
PERIODS = [("2012-2022", "2012-01-01", "2022-12-31"), ("2023-2026", "2023-01-01", "2026-12-31")]


def prices():
    fx = load("fx", "USDSEK_X")
    px = pd.DataFrame({"GC_F": load("commodities", "GC_F"), "AVGO": load("equities", "AVGO"),
                       "LLY": load("equities", "LLY"), "V": load("equities", "V"),
                       "URTH": load("benchmark", "URTH")}).dropna()
    px = px.mul(fx.reindex(px.index).ffill(), axis=0).dropna()
    days = (px.index[1:] - px.index[:-1]).days
    px["CASH"] = np.concatenate([[1.0], np.cumprod((1 + CASH_ANN) ** (days / 365.25))])
    return px


def equal_drift(px, drift):
    r = px.pct_change().dropna()
    out = r.copy()
    for c in r.columns:
        if c != "CASH":
            out[c] = r[c] - r[c].mean() + ((1 + drift) ** (1 / 252) - 1)
    adj = (1 + out).cumprod()
    return adj, out


def table(px_use, title):
    print(f"\n{title}")
    print(f"{'':26}{'Calmar 12-22':>13}{'Calmar 23-26':>13}{'CAGR':>8}{'MaxDD':>8}{'Sharpe':>8}")
    eqs = {}
    for n, w in OPTIONS.items():
        wf = {k: v / 100 for k, v in w.items()}
        eq, _ = band_equity(px_use[list(wf)], wf, REBAL_BAND)
        eqs[n] = eq
        c = []
        for _, a, b in PERIODS:
            e = eq.loc[a:b]; c.append(perf(e / e.iloc[0])["calmar"])
        p = perf(eq)
        print(f"{n:26}{c[0]:13.2f}{c[1]:13.2f}{p['cagr']*100:7.1f}%{p['maxdd']*100:7.1f}%{p['sharpe']:8.2f}")
    return eqs


def main():
    px = prices()
    print("=" * 100)
    print(f"EQUAL-DRIFT OPTIONS, SEK, band {REBAL_BAND:.0%}, {px.index[0].date()} -> {px.index[-1].date()}")
    print("Bull-run alpha removed: every risk asset gets the same mean return; risk shape kept.")
    print("=" * 100)
    table(px, "RAW (as in the earlier grid, for reference)")
    for drift in (0.08, 0.05):
        adj_px, adj_r = equal_drift(px, drift)
        eqs = table(adj_px, f"EQUAL DRIFT {drift:.0%}/yr")
        rets = {n: e.pct_change().dropna().values for n, e in eqs.items()}
        steps, per = YEARS * 12, 21
        rng = np.random.default_rng(11)
        nb = int(np.ceil(steps * per / BLOCK)); n = len(next(iter(rets.values())))
        ii = (rng.integers(0, n - BLOCK, size=(N_SIM, nb))[:, :, None] + np.arange(BLOCK)).reshape(N_SIM, -1)[:, : steps * per]
        print(f"  Terminal wealth, 12y, SEK:{'P10':>12}{'Median':>12}{'P90':>12}{'Median MaxDD':>14}{'vs With LF':>12}")
        base = None
        for nme, r in rets.items():
            g = (1 + r[ii]).reshape(N_SIM, steps, per).prod(axis=2)
            v = np.full(N_SIM, float(START_WEALTH)); pk = v.copy(); dd = np.zeros(N_SIM)
            for t in range(steps):
                v = v * g[:, t] + MONTHLY; pk = np.maximum(pk, v); dd = np.minimum(dd, v / pk - 1)
            if base is None:
                base = v
            p = np.percentile(v, [10, 50, 90])
            print(f"  {nme:26}{p[0]:12,.0f}{p[1]:12,.0f}{p[2]:12,.0f}{np.median(dd)*100:13.1f}%{(v > base).mean()*100:11.0f}%")
    print("\n'vs With LF' = share of paths where the option ends ahead of today's mix.")
    print("READ WITH: in-sample risk shape; AVGO/LLY crash behaviour is from 2012-2026 only.")


if __name__ == "__main__":
    main()
