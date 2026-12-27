"""
run_cyber_screen.py

Read-only. Do cybersecurity names diversify AVGO? Correlation / beta of each name to
Broadcom (daily and weekly returns, USD prices), full sample and by year, plus the
rolling 52-week (252d) correlation now / min / max. LLY, V and GLD are printed as
reference points for what a holding that passes looks like.
Screen from MEMORY (AppLovin): drop a name whose rolling 52w correlation to AVGO sits above ~0.5.
In-sample, one regime; a full-sample number is not believed until the by-year rows agree.
Output also written to comparison_results/cyber_screen.txt.
"""
from __future__ import annotations

import io
import sys
import warnings
from pathlib import Path

import pandas as pd
import yfinance as yf

warnings.filterwarnings("ignore")
ROOT = Path(__file__).parent
CANDS = ["CRWD", "PANW", "ZS", "NET", "FTNT", "CHKP", "OKTA", "S", "TENB", "VRNS", "AKAM", "CSCO", "MSFT"]
REFS = ["LLY", "V", "GLD"]
BASE = "AVGO"
THRESH = 0.5


def main() -> None:
    out = io.StringIO()

    def p(*a):
        print(*a)
        print(*a, file=out)

    tk = [BASE] + CANDS + REFS
    raw = yf.download(tk, period="max", interval="1d", auto_adjust=True, progress=False, threads=True)["Close"]
    px = raw.dropna(how="all")
    last = px.index.max()
    p(f"Prices through {last.date()}; USD, adjusted closes (yfinance).")
    missing = [t for t in tk if t not in px or px[t].dropna().empty]
    if missing:
        p(f"No data: {missing}")
    ret = px.pct_change(fill_method=None)
    wk = px.resample("W-FRI").last().pct_change(fill_method=None)
    rows = []
    for t in CANDS + REFS:
        if t not in px or t in missing:
            continue
        pair = ret[[BASE, t]].dropna()
        pw = wk[[BASE, t]].dropna()
        roll = pair[BASE].rolling(252).corr(pair[t]).dropna()
        yrs = {y: g[BASE].corr(g[t]) for y, g in pair.groupby(pair.index.year) if len(g) > 100 and y >= last.year - 3}
        rows.append({
            "ticker": t, "since": pair.index.min().date(), "corr_d": pair[BASE].corr(pair[t]),
            "corr_w": pw[BASE].corr(pw[t]), "beta": pair[t].cov(pair[BASE]) / pair[BASE].var(),
            "roll_now": roll.iloc[-1] if len(roll) else float("nan"),
            "roll_min": roll.min() if len(roll) else float("nan"), "roll_max": roll.max() if len(roll) else float("nan"),
            "yrs": yrs,
        })
    df = pd.DataFrame(rows)
    yrs_all = sorted({y for r in rows for y in r["yrs"]})
    p(f"\nCorrelation to {BASE} (beta = of the name to {BASE}); roll = rolling 252d correlation.")
    hdr = f"{'tkr':<5}{'since':>11}{'corr_d':>8}{'corr_w':>8}{'beta':>7}{'roll_now':>9}{'roll_min':>9}{'roll_max':>9}" + "".join(f"{y:>7}" for y in yrs_all)
    p(hdr)
    for r in rows:
        line = (f"{r['ticker']:<5}{str(r['since']):>11}{r['corr_d']:>8.2f}{r['corr_w']:>8.2f}{r['beta']:>7.2f}"
                f"{r['roll_now']:>9.2f}{r['roll_min']:>9.2f}{r['roll_max']:>9.2f}"
                + "".join(f"{r['yrs'].get(y, float('nan')):>7.2f}" for y in yrs_all))
        p(line + ("   (ref)" if r["ticker"] in REFS else ""))
    p(f"\nPass = rolling 252d corr now AND weekly full-sample corr below {THRESH}, and no by-year value above {THRESH + 0.2:.1f}:")
    for r in rows:
        if r["ticker"] in REFS:
            continue
        ok = r["roll_now"] < THRESH and r["corr_w"] < THRESH and all(v < THRESH + 0.2 for v in r["yrs"].values())
        p(f"  {r['ticker']:<5}{'PASS' if ok else 'fail'}")
    p("\nPrice position (entry rule: near the 52w high before a print = wait):")
    p(f"{'tkr':<5}{'last':>9}{'vs52wHi':>9}{'vs50d':>8}{'vs200d':>8}{'1m':>8}{'3m':>8}")
    for t in ["CRWD", "ZS", "CHKP", "AVGO"]:
        if t not in px or t in missing:
            continue
        c = px[t].dropna()
        p(f"{t:<5}{c.iloc[-1]:>9.2f}{c.iloc[-1]/c.tail(252).max()-1:>+9.1%}{c.iloc[-1]/c.tail(50).mean()-1:>+8.1%}"
          f"{c.iloc[-1]/c.tail(200).mean()-1:>+8.1%}{c.iloc[-1]/c.iloc[-22]-1:>+8.1%}{c.iloc[-1]/c.iloc[-64]-1:>+8.1%}")
    (ROOT / "comparison_results").mkdir(exist_ok=True)
    (ROOT / "comparison_results" / "cyber_screen.txt").write_text(out.getvalue(), encoding="utf-8")


if __name__ == "__main__":
    main()
