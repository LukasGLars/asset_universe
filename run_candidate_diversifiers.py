"""
run_candidate_diversifiers.py

Read-only. Which watchlist name could take ~8 points of the proposed RC structure
(AVGO 25, LLY 28, Visa 12, Gold 20, Cash 15) instead of part of Gold/cash?
For ETN, ISRG, SAAB-B.ST, RHM.DE, LMT, KTOS (SEK, daily):
  - correlation with AVGO, LLY, Visa, Gold, URTH
  - volatility, worst dip, worst of 2018Q4/Covid/2022/2025-spring windows
  - effect on the structure: swap 8 pts of Gold+cash for the name
In-sample, one regime; correlations are the useful part, returns are not a forecast.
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
from run_equal_drift_options import prices
from run_scenario_compare import load

DATA = config.raw_data_dir()
CANDS = {"ETN": "USD", "ISRG": "USD", "SAAB-B_ST": "SEK", "RHM_DE": "EUR", "LMT": "USD", "KTOS": "USD"}
WINS = [("2018Q4", "2018-09-20", "2018-12-24"), ("Covid", "2020-02-19", "2020-03-23"),
        ("2022", "2022-01-03", "2022-10-12"), ("2025spr", "2025-02-19", "2025-04-08")]


def find(stem):
    for p in DATA.rglob(f"{stem}.parquet"):
        df = pd.read_parquet(p); df["date"] = pd.to_datetime(df["date"])
        return df.set_index("date")["close"].sort_index().dropna()
    return None


def main():
    px = prices().drop(columns="CASH")
    fx = {"USD": load("fx", "USDSEK_X")}
    e = find("EURSEK_X")
    if e is not None:
        fx["EUR"] = e
    cols = {}
    for c, cur in CANDS.items():
        s = find(c)
        if s is None:
            print(f"{c}: no data in cache"); continue
        if cur == "SEK":
            cols[c] = s
        elif cur in fx:
            cols[c] = s * fx[cur].reindex(s.index).ffill()
        else:
            print(f"{c}: no {cur}SEK series"); continue
    cand = pd.DataFrame(cols)
    allp = px.join(cand, how="inner").dropna()
    r = allp.pct_change().dropna()
    print("=" * 100)
    print(f"CANDIDATE DIVERSIFIERS, SEK, {allp.index[0].date()} -> {allp.index[-1].date()} (common history)")
    print("=" * 100)
    print(f"\n{'':12}{'corr AVGO':>10}{'LLY':>7}{'Visa':>7}{'Gold':>7}{'URTH':>7}{'vol':>7}{'CAGR':>8}{'worst dip':>11}")
    yrs = (allp.index[-1] - allp.index[0]).days / 365.25
    for c in cand.columns:
        cr = r.corr()[c]; e_ = allp[c] / allp[c].iloc[0]
        print(f"{c:12}{cr['AVGO']:10.2f}{cr['LLY']:7.2f}{cr['V']:7.2f}{cr['GC_F']:7.2f}{cr['URTH']:7.2f}"
              f"{r[c].std()*np.sqrt(252)*100:6.0f}%{(e_.iloc[-1]**(1/yrs)-1)*100:7.1f}%{(e_/e_.cummax()-1).min()*100:10.0f}%")
    print("\nSTRESS WINDOWS (total return %)")
    print(f"{'':12}" + "".join(f"{n:>10}" for n, *_ in WINS))
    for c in ["URTH", "AVGO", "LLY", "V", "GC_F"] + list(cand.columns):
        row = ""
        for n, a, b in WINS:
            s = allp[c].loc[a:b]
            row += f"{(s.iloc[-1]/s.iloc[0]-1)*100:9.0f}%" if len(s) > 1 else f"{'n/a':>10}"
        print(f"{c:12}{row}")
    print("\nSTRUCTURE: AVGO 25, LLY 28, Visa 12, Gold 20, Cash 15 vs swapping 8 pts of Gold/cash into the name")
    print(f"{'':28}{'CAGR':>8}{'vol':>7}{'MaxDD':>8}{'Calmar':>8}")
    base = {"AVGO": .25, "LLY": .28, "V": .12, "GC_F": .20}
    def run(w):                        # monthly-rebalanced, cash 0% (1 - sum(w)) idle
        rr = sum(r[k] * v for k, v in w.items())
        rr = rr.groupby([rr.index.year, rr.index.month]).apply(lambda x: x)  # keep daily; weights fixed daily (approx)
        e = (1 + rr.droplevel([0, 1]) if isinstance(rr.index, pd.MultiIndex) else 1 + rr).cumprod()
        return e
    def stats(w, name):
        rr = sum(r[k] * v for k, v in w.items()); e = (1 + rr).cumprod()
        cg = e.iloc[-1] ** (1 / yrs) - 1; dd = (e / e.cummax() - 1).min()
        print(f"{name:28}{cg*100:7.1f}%{rr.std()*np.sqrt(252)*100:6.0f}%{dd*100:7.1f}%{cg/abs(dd):8.2f}")
    stats(base, "Proposed (cash 15, 0%)")
    for c in cand.columns:
        w = dict(base); w["GC_F"] = .20 - .04; w[c] = .08          # 4 from Gold, 4 from cash
        stats(w, f"+8 {c} (-4 Au, -4 cash)")
    print("\nREAD WITH: constant daily weights, cash 0%; in-sample; defense/AI-power names ran hard in 2025-26.")


if __name__ == "__main__":
    main()
