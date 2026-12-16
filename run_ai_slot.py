"""
run_ai_slot.py

Read-only. Which applied-AI or physical-AI name should compete with Saab for the
8-point slot in scenario M2 (LF 15, AVGO 22, LLY 25, Visa 10, Gold 10, Cash 10)?
Each candidate replaces Saab (8 pts) in M2; compared on its own common-history
window against M2 with Saab and today's structure With LF, raw and equal drift 8%.
Also shows correlation with AVGO (overlap with the AI-infrastructure bet already held)
and Sightline readiness from config/watchlist.toml. SEK, cash 0%, in-sample.
"""
from __future__ import annotations

import io
import sys
import tomllib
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

WITH_LF = {"GC_F": 10, "CASH": 10, "LLY": 25, "V": 10, "AVGO": 20, "URTH": 25}
M2 = {"GC_F": 10, "CASH": 10, "LLY": 25, "V": 10, "AVGO": 22, "URTH": 15}
SLOT = 8
# (cache stem, currency, watchlist key, role)
CANDS = {
    "SAAB_B_ST": ("SEK", "SAAB_B_ST", "defense (reference)"),
    "PLTR": ("USD", "PLTR", "applied AI"),
    "ISRG": ("USD", "ISRG", "physical AI (surgical robots)"),
    "TER": ("USD", "TER", "physical AI (robotics, test)"),
    "ETN": ("USD", "ETN", "AI power equipment"),
    "NOW": ("USD", "NOW", "applied AI (software)"),
    "APP": ("USD", "APP", "applied AI (ads)"),
    "SYM": ("USD", "SYM", "physical AI (warehouse robots)"),
    "6954_T": ("JPY", "6954.T", "physical AI (Fanuc)"),
}


def stats(px, w):
    wf = {k: v / 100 for k, v in w.items()}
    eq, _ = band_equity(px[list(wf)], wf, REBAL_BAND)
    p = perf(eq)
    return p["cagr"], p["maxdd"], p["sharpe"]


def main():
    wl = tomllib.loads((ROOT / "config" / "watchlist.toml").read_text(encoding="utf-8"))
    base = prices()
    fx = {"USD": load("fx", "USDSEK_X"), "JPY": find("JPYSEK_X")}
    print("=" * 112)
    print("AI SLOT: candidates replacing Saab's 8 pts in M2 (LF 15, AVGO 22, LLY 25, Visa 10, Gold 10, Cash 10)")
    print("=" * 112)
    print(f"{'name':10}{'role':32}{'ready':>6}{'yrs':>5}{'corr AVGO':>10}{'':>2}{'RAW CAGR':>9}{'MaxDD':>7}{'Shrp':>6}{'':>2}{'EQUAL CAGR':>11}{'MaxDD':>7}{'Shrp':>6}")
    for stem, (cur, key, role) in CANDS.items():
        s = find(stem)
        if s is None:
            print(f"{stem:10}{role:32} no data in cache"); continue
        if cur == "JPY" and fx["JPY"] is None:
            print(f"{stem:10}{role:32} no JPYSEK series"); continue
        s = s if cur == "SEK" else s * fx[cur].reindex(s.index).ffill()
        px = base.join(s.rename("X"), how="inner").dropna()
        yrs = (px.index[-1] - px.index[0]).days / 365.25
        adj, _ = equal_drift(px, 0.08)
        ready = "yes" if wl.get(key, {}).get("sightline_ready") else "no"
        r = px.pct_change().dropna()
        ca = r["X"].corr(r["AVGO"])
        m2x = dict(M2); m2x["X"] = SLOT
        a, b = stats(px, m2x), stats(adj, m2x)
        print(f"{stem:10}{role:32}{ready:>6}{yrs:5.1f}{ca:10.2f}{'':>2}{a[0]*100:8.1f}%{a[1]*100:6.1f}%{a[2]:6.2f}{'':>2}{b[0]*100:10.1f}%{b[1]*100:6.1f}%{b[2]:6.2f}")
        if stem == "SAAB_B_ST":
            lf, lfa = stats(px, WITH_LF), stats(adj, WITH_LF)
            print(f"{'  With LF':10}{'(same window)':32}{'':>6}{'':>5}{'':>10}{'':>2}{lf[0]*100:8.1f}%{lf[1]*100:6.1f}%{lf[2]:6.2f}{'':>2}{lfa[0]*100:10.1f}%{lfa[1]*100:6.1f}%{lfa[2]:6.2f}")
    print("\nNames with under ~8 years of history (PLTR, SYM) are judged on a short, one-regime window: weak evidence.")
    print("READ WITH: in-sample; correlation with AVGO is the overlap check; 'ready' = Sightline five fields written.")


if __name__ == "__main__":
    main()
