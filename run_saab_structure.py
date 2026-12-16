"""
run_saab_structure.py

Read-only. RC with LF vs the proposed LF-free structure, with and without 8 pts of
Saab. SEK, band-rebalanced, cash 0%. Raw history and equal-drift 8%/yr (bull-run
alpha removed), plus stress windows and a 12-year paired bootstrap.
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
from run_scenario_compare import START_WEALTH, MONTHLY, YEARS, N_SIM, BLOCK
from run_equal_drift_options import prices, equal_drift
from run_candidate_diversifiers import find
from vol_target import REBAL_BAND

OPTS = {
    "With LF (today)":        {"GC_F": 10, "CASH": 10, "LLY": 25, "V": 10, "AVGO": 20, "URTH": 25},
    "Proposed, no defense":   {"GC_F": 20, "CASH": 15, "LLY": 28, "V": 12, "AVGO": 25},
    "Proposed + Saab 8":      {"GC_F": 16, "CASH": 11, "LLY": 28, "V": 12, "AVGO": 25, "SAAB": 8},
    "URTH only":              {"URTH": 100},
}
WINS = [("2018Q4", "2018-09-20", "2018-12-24"), ("Covid", "2020-02-19", "2020-03-23"),
        ("2022 bear", "2022-01-03", "2022-10-12"), ("2025 spring", "2025-02-19", "2025-04-08")]


def table(px, title):
    print(f"\n{title}")
    print(f"{'':26}{'Calmar 12-22':>13}{'Calmar 23-26':>13}{'CAGR':>8}{'MaxDD':>8}{'Sharpe':>8}")
    eqs = {}
    for n, w in OPTS.items():
        wf = {k: v / 100 for k, v in w.items()}
        eq, _ = band_equity(px[list(wf)], wf, REBAL_BAND); eqs[n] = eq
        c = []
        for a, b in (("2012-01-01", "2022-12-31"), ("2023-01-01", "2026-12-31")):
            e = eq.loc[a:b]; c.append(perf(e / e.iloc[0])["calmar"])
        p = perf(eq)
        print(f"{n:26}{c[0]:13.2f}{c[1]:13.2f}{p['cagr']*100:7.1f}%{p['maxdd']*100:7.1f}%{p['sharpe']:8.2f}")
    return eqs


def main():
    px = prices()
    saab = find("SAAB_B_ST")
    px = px.join(saab.rename("SAAB"), how="inner").dropna()
    # keep cash column consistent after the inner join
    days = (px.index[1:] - px.index[:-1]).days
    px["CASH"] = np.concatenate([[1.0], np.cumprod(1 + 0 * days)])
    print("=" * 100)
    print(f"STRUCTURES WITH SAAB (see list), SEK, band {REBAL_BAND:.0%}, cash 0%, {px.index[0].date()} -> {px.index[-1].date()}")
    print("=" * 100)
    for n, w in OPTS.items():
        print(f"  {n}: " + ", ".join(f"{k} {v:g}" for k, v in w.items()))
    eq_raw = table(px, "RAW HISTORY")
    adj, _ = equal_drift(px, 0.08)
    eq_adj = table(adj, "EQUAL DRIFT 8%/yr (bull-run alpha removed)")
    print("\nSTRESS WINDOWS (raw, total return %)")
    print(f"{'':26}" + "".join(f"{n:>13}" for n, *_ in WINS))
    for n, e in eq_raw.items():
        row = ""
        for _, a, b in WINS:
            s = e.loc[a:b]; row += f"{(s.iloc[-1]/s.iloc[0]-1)*100:12.1f}%"
        print(f"{n:26}{row}")
    for tag, eqs in (("RAW", eq_raw), ("EQUAL DRIFT 8%", eq_adj)):
        steps, per = YEARS * 12, 21
        rets = {n: e.pct_change().dropna().values for n, e in eqs.items()}
        rng = np.random.default_rng(5); n_ = len(next(iter(rets.values()))); nb = int(np.ceil(steps * per / BLOCK))
        ii = (rng.integers(0, n_ - BLOCK, size=(N_SIM, nb))[:, :, None] + np.arange(BLOCK)).reshape(N_SIM, -1)[:, : steps * per]
        print(f"\nTERMINAL WEALTH, {tag}, 12y, start {START_WEALTH:,}, +{MONTHLY:,}/month, SEK")
        print(f"{'':26}{'P10':>12}{'Median':>12}{'P90':>12}{'Median MaxDD':>14}{'ahead of With LF':>18}")
        base = None
        for nme, r in rets.items():
            g = (1 + r[ii]).reshape(N_SIM, steps, per).prod(axis=2)
            v = np.full(N_SIM, float(START_WEALTH)); pk = v.copy(); dd = np.zeros(N_SIM)
            for t in range(steps):
                v = v * g[:, t] + MONTHLY; pk = np.maximum(pk, v); dd = np.minimum(dd, v / pk - 1)
            if base is None:
                base = v
            p = np.percentile(v, [10, 50, 90])
            print(f"{nme:26}{p[0]:12,.0f}{p[1]:12,.0f}{p[2]:12,.0f}{np.median(dd)*100:13.1f}%{(v > base).mean()*100:17.0f}%")
    print("\nREAD WITH: in-sample, one regime; Saab's 2022 and 2025-26 run is war-driven and may not repeat.")


if __name__ == "__main__":
    main()
