"""
run_diversifier_screen.py

Read-only. Which Sightline-ready watchlist name, added to the proposed LF-free
structure, beats today's structure WITH LF in BOTH the raw history and the
equal-drift (bull-run alpha removed) world, on CAGR, max drawdown and Sharpe?

Proposed base: AVGO 25, LLY 28, Visa 12, Gold 20, Cash 15 (cash 0%). A candidate
takes x points (8 or 12) split evenly from Gold and Cash. Each candidate is
compared on its own common-history window (With LF is re-run on the same window).
A name passes only if all three metrics beat With LF in both worlds. Names with
under 8 years of history are listed but not judged.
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
from run_scenario_compare import load
from run_equal_drift_options import prices, equal_drift
from run_candidate_diversifiers import find
from vol_target import REBAL_BAND

CANDS = {"ETN": "USD", "ISRG": "USD", "PLTR": "USD", "TER": "USD", "CRCL": "USD",
         "SAAB_B_ST": "SEK", "RHM_DE": "EUR", "KTOS": "USD", "LMT": "USD"}
WITH_LF = {"GC_F": 10, "CASH": 10, "LLY": 25, "V": 10, "AVGO": 20, "URTH": 25}
BASE = {"GC_F": 20, "CASH": 15, "LLY": 28, "V": 12, "AVGO": 25}
MIN_YEARS = 8


def run(px, w):
    wf = {k: v / 100 for k, v in w.items()}
    eq, _ = band_equity(px[list(wf)], wf, REBAL_BAND)
    p = perf(eq)
    return p["cagr"], p["maxdd"], p["sharpe"]


def main():
    base = prices()
    fx = {"USD": load("fx", "USDSEK_X"), "EUR": find("EURSEK_X")}
    print("=" * 110)
    print("DIVERSIFIER SCREEN: beats WITH LF in raw AND equal-drift on CAGR, max DD, Sharpe")
    print(f"Base without LF: " + ", ".join(f"{k} {v}" for k, v in BASE.items()) + "; candidate takes x pts evenly from Gold and Cash")
    print("=" * 110)
    print(f"{'name':10}{'x':>3}{'from':>11}{'':>3}{'RAW: CAGR':>10}{'MaxDD':>8}{'Sharpe':>8}{'':>3}{'EQUAL: CAGR':>12}{'MaxDD':>8}{'Sharpe':>8}{'beats LF':>10}")
    winners = []
    for c, cur in CANDS.items():
        s = find(c)
        if s is None:
            print(f"{c:10} no data in cache"); continue
        s = s if cur == "SEK" else s * fx[cur].reindex(s.index).ffill()
        px = base.join(s.rename(c), how="inner").dropna()
        yrs = (px.index[-1] - px.index[0]).days / 365.25
        if yrs < MIN_YEARS:
            print(f"{c:10}  only {yrs:.1f} years of history: not judged"); continue
        adj, _ = equal_drift(px, 0.08)
        lf_raw, lf_adj = run(px, WITH_LF), run(adj, WITH_LF)
        print(f"{'With LF':10}{'':>3}{str(px.index[0].date()):>11}{'':>3}{lf_raw[0]*100:9.1f}%{lf_raw[1]*100:7.1f}%{lf_raw[2]:8.2f}{'':>3}"
              f"{lf_adj[0]*100:11.1f}%{lf_adj[1]*100:7.1f}%{lf_adj[2]:8.2f}")
        for x in (8, 12):
            w = dict(BASE); w["GC_F"] -= x / 2; w["CASH"] -= x / 2; w[c] = x
            r, a = run(px, w), run(adj, w)
            ok = all([r[0] > lf_raw[0], r[1] > lf_raw[1], r[2] > lf_raw[2], a[0] > lf_adj[0], a[1] > lf_adj[1], a[2] > lf_adj[2]])
            if ok:
                winners.append((c, x))
            print(f"{c:10}{x:3d}{str(px.index[0].date()):>11}{'':>3}{r[0]*100:9.1f}%{r[1]*100:7.1f}%{r[2]:8.2f}{'':>3}"
                  f"{a[0]*100:11.1f}%{a[1]*100:7.1f}%{a[2]:8.2f}{'YES' if ok else 'no':>10}")
    print("\nPASS (all six comparisons): " + (", ".join(f"{c} {x}" for c, x in winners) if winners else "none"))
    print("READ WITH: in-sample, 8%/yr equal drift is the harsh case; max DD 'better' means shallower.")


if __name__ == "__main__":
    main()
