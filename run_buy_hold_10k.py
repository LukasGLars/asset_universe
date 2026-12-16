"""
run_buy_hold_10k.py

Read-only. SEK 10,000 bought in each asset and held, ending at the last close,
for several start dates (SEK, dividend-adjusted where the cache is adjusted;
URTH stands in for LF Global Index). Also the worst point reached on the way.
"""
from __future__ import annotations

import io
import sys
import warnings
from pathlib import Path

if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
warnings.filterwarnings("ignore")

import pandas as pd

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from run_equal_drift_options import prices


def main():
    px = prices().drop(columns="CASH")
    end = px.index[-1]
    names = {"URTH": "Index (URTH, LF proxy)", "AVGO": "Broadcom", "LLY": "Eli Lilly", "V": "Visa", "GC_F": "Gold"}
    print("=" * 96)
    print(f"SEK 10,000 BOUGHT AND HELD, SEK, ending {end.date()}")
    print("=" * 96)
    for years in (14, 12, 10, 7, 5):
        start = max(px.index[0], end - pd.DateOffset(years=years))
        s = px.loc[px.index >= start]
        lab = "full sample" if years == 14 else f"{years} years"
        print(f"\n{lab}: from {s.index[0].date()}")
        print(f"{'':26}{'End value':>14}{'x':>8}{'CAGR':>8}{'Worst dip':>11}")
        for k, n in names.items():
            e = s[k] / s[k].iloc[0]; yrs = (s.index[-1] - s.index[0]).days / 365.25
            print(f"{n:26}{10000*e.iloc[-1]:14,.0f}{e.iloc[-1]:8.1f}{(e.iloc[-1]**(1/yrs)-1)*100:7.1f}%{(e/e.cummax()-1).min()*100:10.0f}%")
    print("\nREAD WITH: past winners in one window; not a forecast. Dividends only where the price cache is adjusted.")


if __name__ == "__main__":
    main()
