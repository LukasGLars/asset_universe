"""
run_rolling_outperformance.py

Read-only. How often did AVGO and LLY beat the index (URTH, the LF proxy)?
SEK total return over rolling windows and calendar years, 2012-2026.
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
from run_equal_drift_options import prices


def main():
    px = prices().drop(columns="CASH")
    px["AVGO+LLY"] = np.exp(0.5 * (np.log(px.AVGO / px.AVGO.iloc[0]) + np.log(px.LLY / px.LLY.iloc[0]))) * 100
    print("=" * 90)
    print(f"HOW OFTEN DO THEY BEAT THE INDEX (URTH, SEK)? {px.index[0].date()} -> {px.index[-1].date()}")
    print("=" * 90)
    print(f"\n{'Rolling window':16}" + "".join(f"{n:>26}" for n in ("AVGO", "LLY", "AVGO+LLY 50/50")))
    print(f"{'':16}" + "".join(f"{'beat %':>10}{'median edge':>16}" for _ in range(3)))
    for yrs in (1, 3, 5):
        k = 252 * yrs
        r = px.pct_change(k).dropna()
        line = f"{yrs}-year".ljust(16)
        for n in ("AVGO", "LLY", "AVGO+LLY"):
            ed = (r[n] - r["URTH"]) * 100
            line += f"{(ed > 0).mean()*100:9.0f}%{ed.median():+14.1f} pp"
        print(line)
    print("\nCALENDAR YEARS, return % (edge vs URTH in pp)")
    y = px.resample("YE").last().pct_change().dropna() * 100
    y.index = y.index.year
    print(f"{'':6}{'URTH':>8}{'AVGO':>8}{'edge':>8}{'LLY':>8}{'edge':>8}")
    for yr, r in y.iterrows():
        print(f"{yr:<6}{r.URTH:8.1f}{r.AVGO:8.1f}{r.AVGO-r.URTH:+8.1f}{r.LLY:8.1f}{r.LLY-r.URTH:+8.1f}")
    both = ((y.AVGO > y.URTH) & (y.LLY > y.URTH)).sum(); neither = ((y.AVGO < y.URTH) & (y.LLY < y.URTH)).sum()
    print(f"\nYears both beat URTH: {both} of {len(y)}; years neither did: {neither}; "
          f"AVGO alone {(y.AVGO>y.URTH).sum()}, LLY alone {(y.LLY>y.URTH).sum()}")
    print("\nREAD WITH: 2012-2026 only, URTH stands in for LF; AVGO/LLY are survivors of this window.")


if __name__ == "__main__":
    main()
