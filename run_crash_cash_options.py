"""
run_crash_cash_options.py

Read-only. Does the repo's crash plan (crash_plan.py) work without LF, and how big
should cash be? A simplified replay of the plan on 2012-2026 SEK data:

  - trigger: a holding closes >=10% below its close 5 sessions earlier
  - reserve: 3 tranches, each 1/3 of the cash target (share of today's account)
  - each tranche bought in halves: half at the trigger, half 21 sessions later or
    at a further -10% from the trigger close, whichever is first
  - max 2 tranches per holding, no new tranche on a name with one still open
  - caps: AVGO 25%, LLY 28%, index (URTH) 38% of the account; a buy that would
    breach a cap is skipped and counted as BLOCKED
  - eligible: AVGO, LLY (+ the index while LF is held)
  - reset: 252 sessions after the last buy the reserve is rebuilt to target by
    trimming the risk assets pro rata (stands in for new contributions)
Risk assets are rebalanced monthly to fixed proportions; cash is not touched
otherwise and earns 0%. Compared against the same structure with the plan off.
Raw history and equal-drift 8% (bull-run alpha removed) are both shown.
In-sample, simplified; counts of BLOCKED buys show where the caps bite.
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
from run_equal_drift_options import prices, equal_drift

TRIG, WIN, NT, MAXH, AFTER, DROP, RESET = -0.10, 5, 3, 2, 21, 0.10, 252
CAPS = {"AVGO": .25, "LLY": .28, "URTH": .38}

# risk proportions at 10% cash (sum 90); scaled to 1-c for other cash sizes
STRUCT = {
    "With LF":             ({"GC_F": 10, "V": 10, "LLY": 25, "AVGO": 20, "URTH": 25}, ("AVGO", "LLY", "URTH")),
    "No LF, LLY40/AVGO25": ({"GC_F": 15, "V": 10, "LLY": 40, "AVGO": 25}, ("AVGO", "LLY")),
    "No LF, balanced":     ({"GC_F": 15, "V": 28, "LLY": 27, "AVGO": 20}, ("AVGO", "LLY")),
}


def sim(px, prop, elig, c, plan):
    A = list(prop); P = px[A].values; D = px.index
    tot_p = sum(prop.values())
    w0 = {a: prop[a] / tot_p * (1 - c) for a in A}
    sh = {a: w0[a] / P[0, i] for i, a in enumerate(A)}
    cash = c; used = {a: 0 for a in A}; opened = 0
    open2 = {}                  # asset -> (due_idx, trigger_px, notional)
    last_buy = None
    eq = np.empty(len(D)); buys = blocked = 0
    mon = D[0].month
    for t in range(len(D)):
        pr = {a: P[t, i] for i, a in enumerate(A)}
        val = {a: sh[a] * pr[a] for a in A}; tot = cash + sum(val.values())
        if D[t].month != mon:                      # monthly rebalance of the risk assets only
            mon = D[t].month; R = sum(val.values())
            for a in A:
                sh[a] = prop[a] / tot_p * R / pr[a]
            val = {a: sh[a] * pr[a] for a in A}
        if plan and t >= WIN:
            def buy(a, amt):
                nonlocal cash, buys, blocked, last_buy
                amt = min(amt, cash)
                if amt <= 0:
                    return False
                if (val[a] + amt) / tot > CAPS.get(a, 1) + 1e-9:
                    blocked += 1; return False
                sh[a] += amt / pr[a]; val[a] += amt; cash -= amt; buys += 1; last_buy = t
                return True
            for a in list(open2):                   # second halves
                due, tp, amt = open2[a]
                if t >= due or pr[a] <= tp * (1 - DROP):
                    buy(a, amt); del open2[a]
            for a in elig:
                if a in open2 or used[a] >= MAXH or opened >= NT:
                    continue
                if pr[a] / P[t - WIN, A.index(a)] - 1 <= TRIG:
                    half = tot * c / NT / 2
                    if buy(a, half):
                        used[a] += 1; opened += 1; open2[a] = (t + AFTER, pr[a], half)
            if last_buy is not None and t - last_buy >= RESET and not open2 and cash < c * tot * 0.99:
                R = sum(sh[a] * pr[a] for a in A); tot = cash + R; want = c * tot
                f = (R - (want - cash)) / R
                for a in A:
                    sh[a] *= f
                cash = want; used = {a: 0 for a in A}; opened = 0; last_buy = None
        eq[t] = cash + sum(sh[a] * pr[a] for a in A)
    return pd.Series(eq / eq[0], index=D), buys, blocked


def stats(e):
    yrs = (e.index[-1] - e.index[0]).days / 365.25
    cagr = e.iloc[-1] ** (1 / yrs) - 1; dd = (e / e.cummax() - 1).min()
    return cagr, dd, cagr / abs(dd), float(e.iloc[-1])


def main():
    px = prices().drop(columns="CASH")
    raw = px; adj, _ = equal_drift(prices(), 0.08); adj = adj.drop(columns="CASH")
    print("=" * 100)
    print(f"CRASH PLAN x CASH SIZE, SEK, cash 0%, {px.index[0].date()} -> {px.index[-1].date()}")
    print("=" * 100)
    for title, data in (("RAW HISTORY", raw), ("EQUAL DRIFT 8%/yr (bull-run alpha removed)", adj)):
        print(f"\n{title}")
        print(f"{'structure / cash':34}{'plan':>5}{'CAGR':>8}{'MaxDD':>8}{'Calmar':>8}{'x wealth':>9}{'buys':>6}{'blocked':>8}")
        for name, (prop, elig) in STRUCT.items():
            for c in ((0.10,) if name != "No LF, balanced" else (0.10, 0.12, 0.15)):
                for plan in (False, True):
                    e, b, bl = sim(data, prop, elig, c, plan)
                    cg, dd, cal, w = stats(e)
                    print(f"{name + f' / {c:.0%}':34}{'on' if plan else 'off':>5}{cg*100:7.1f}%{dd*100:7.1f}%{cal:8.2f}{w:9.1f}{b:6d}{bl:8d}")
    print("\nREAD WITH: simplified replay; reset by trimming stands in for new money; in-sample.")


if __name__ == "__main__":
    main()
