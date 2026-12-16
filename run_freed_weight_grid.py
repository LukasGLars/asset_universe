"""
run_freed_weight_grid.py

Read-only. If LF Global Index (25%) were sold, where could the freed 25 points go?
Coarse grid, not an optimizer: base = RC C target without LF (AVGO 20, LLY 25,
Gold 10, Visa 10, Cash 10); the freed 25 is split in 5-point steps over Gold,
Cash, LLY, Visa and AVGO (AVGO capped at 25 total, the operator's rule).
SEK, band-rebalanced, URTH not held. Cash = 2.5%/yr placeholder.

Selection rule is deliberately dull: a split only counts if it holds in BOTH
2012-2022 and 2023-2026 (ranked on the worse of the two Calmars). The spread
among the top candidates is printed so a flat landscape is visible: if many
splits look alike, the precise choice carries no information.
In-sample, one bull regime; run_clean_sheet_search.py found weight searches
do not transfer out of sample.
"""
from __future__ import annotations

import io
import itertools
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
from run_scenario_compare import load, CASH_ANN
from vol_target import REBAL_BAND

BASE = {"GC_F": 10, "AVGO": 20, "LLY": 25, "V": 10, "CASH": 10}
STEP, FREED, AVGO_CAP = 5, 25, 25
PERIODS = [("2012-2022", "2012-01-01", "2022-12-31"), ("2023-2026", "2023-01-01", "2026-12-31")]


def grid():
    keys = ["GC_F", "CASH", "LLY", "V", "AVGO"]
    n = FREED // STEP
    for combo in itertools.product(range(n + 1), repeat=len(keys)):
        if sum(combo) != n:
            continue
        w = dict(BASE)
        for k, c in zip(keys, combo):
            w[k] += c * STEP
        if w["AVGO"] > AVGO_CAP:
            continue
        yield w


def label(w):
    return f"Au{w['GC_F']:>3} Ca{w['CASH']:>3} LLY{w['LLY']:>3} V{w['V']:>3} AVGO{w['AVGO']:>3}"


def evaluate(px, w):
    wf = {k: v / 100 for k, v in w.items()}
    eq, _ = band_equity(px[list(wf)], wf, REBAL_BAND)
    out = {}
    for name, a, b in PERIODS:
        e = eq.loc[a:b]
        out[name] = perf(e / e.iloc[0])
    out["full"] = perf(eq)
    return out, eq


def main():
    fx = load("fx", "USDSEK_X")
    px = pd.DataFrame({"GC_F": load("commodities", "GC_F"), "AVGO": load("equities", "AVGO"),
                       "LLY": load("equities", "LLY"), "V": load("equities", "V"),
                       "URTH": load("benchmark", "URTH")}).dropna()
    px = px.mul(fx.reindex(px.index).ffill(), axis=0).dropna()
    days = (px.index[1:] - px.index[:-1]).days
    px["CASH"] = np.concatenate([[1.0], np.cumprod((1 + CASH_ANN) ** (days / 365.25))])
    print("=" * 100)
    print(f"FREED-WEIGHT GRID (LF sold, 25 pts redistributed), SEK, band {REBAL_BAND:.0%}, "
          f"{px.index[0].date()} -> {px.index[-1].date()}")
    print("=" * 100)

    refs = {
        "WITH LF (target)": {"GC_F": 10, "AVGO": 20, "LLY": 25, "V": 10, "URTH": 25, "CASH": 10},
        "pro rata, AVGO capped": {"GC_F": 14.4, "AVGO": 25, "LLY": 36.1, "V": 14.4, "CASH": 10},
    }
    rows = []
    print(f"{'':32}{'Calmar 12-22':>13}{'Calmar 23-26':>13}{'CAGR full':>11}{'MaxDD full':>12}{'Sharpe':>8}")
    for n, w in refs.items():
        r, _ = evaluate(px, w)
        print(f"{n:32}{r['2012-2022']['calmar']:13.2f}{r['2023-2026']['calmar']:13.2f}"
              f"{r['full']['cagr']*100:10.1f}%{r['full']['maxdd']*100:11.1f}%{r['full']['sharpe']:8.2f}")
    for w in grid():
        r, _ = evaluate(px, w)
        rows.append({"w": w, "c1": r["2012-2022"]["calmar"], "c2": r["2023-2026"]["calmar"],
                     "cagr": r["full"]["cagr"], "mdd": r["full"]["maxdd"], "sh": r["full"]["sharpe"]})
    df = pd.DataFrame(rows)
    df["worst"] = df[["c1", "c2"]].min(axis=1)
    df = df.sort_values("worst", ascending=False).reset_index(drop=True)
    print(f"\n{len(df)} candidates. Top 10 by the worse of the two sub-period Calmars:")
    print(f"{'split':34}{'Calmar 12-22':>13}{'Calmar 23-26':>13}{'CAGR full':>11}{'MaxDD full':>12}{'Sharpe':>8}")
    for _, r in df.head(10).iterrows():
        print(f"{label(r['w']):34}{r['c1']:13.2f}{r['c2']:13.2f}{r['cagr']*100:10.1f}%{r['mdd']*100:11.1f}%{r['sh']:8.2f}")
    print(f"\nFlatness: top-10 worst-Calmar range {df['worst'].head(10).min():.2f}-{df['worst'].head(10).max():.2f}; "
          f"all {len(df)}: median {df['worst'].median():.2f}, best {df['worst'].max():.2f}, worst {df['worst'].min():.2f}")
    print("\nAverage allocation of the top 10: " + ", ".join(
        f"{k} {np.mean([w[k] for w in df.head(10)['w']]):.0f}" for k in ("GC_F", "CASH", "LLY", "V", "AVGO")))
    print("\nBy where the freed 25 mostly goes (mean worst-Calmar of all candidates):")
    for k, nm in (("GC_F", "Gold"), ("CASH", "Cash"), ("LLY", "LLY"), ("V", "Visa")):
        hi = df[[w[k] - BASE[k] >= 10 for w in df["w"]]]["worst"]
        lo = df[[w[k] - BASE[k] == 0 for w in df["w"]]]["worst"]
        print(f"  >=10 pts to {nm:5}: {hi.mean():.2f} ({len(hi)} splits)   0 pts: {lo.mean():.2f} ({len(lo)} splits)")
    print("\nREAD WITH: in-sample, one regime; a coarse map of what matters, not an optimum.")


if __name__ == "__main__":
    main()
