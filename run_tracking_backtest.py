"""
run_tracking_backtest.py

Read-only. The live-tracking models (model, excl. LF, M2 with Saab, M2 with
NOW / APP / PLTR in the 8-point slot) replayed from a fixed EARLIER start than
the live 2026-12-01, so the candidates have a longer record to be read against.

This is a BACKTEST, not live tracking: today's targets applied to past prices,
same band/caps/proxy (LF = URTH) as live_tracking.model_nav. In-sample, and it
carries no account line. Writes comparison_results/tracking_backtest_series.csv
(each column rebased to 100 at the first bar on or after the start).

    python run_tracking_backtest.py [--start 2026-01-01]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from asset_universe import config, portfolio
from asset_universe.store import reader
import live_tracking as lt
from vol_target import REBAL_BAND

OUT = ROOT / "comparison_results" / "tracking_backtest_series.csv"
DATA = config.raw_data_dir()


def sek(pos: dict) -> pd.Series:
    s = reader.load(reader.ticker_path(DATA, pos["category"], pos["ticker"]))["close"].dropna()
    s = s[~s.index.duplicated(keep="last")]
    if pos["currency"] in ("USD", "EUR"):
        fx = reader.load(reader.ticker_path(DATA, "fx", f"{pos['currency']}SEK=X"))["close"].dropna()
        fx = fx[~fx.index.duplicated(keep="last")]
        s = (s * fx.reindex(s.index.union(fx.index)).ffill().reindex(s.index)).dropna()
    return s


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2026-01-01")
    start = ap.parse_args().start

    cfg = portfolio._load_portfolio_config()
    pos = {p["name"]: p for p in cfg["positions"]}
    base = {n: float(p.get("target_weight") or 0) for n, p in pos.items() if float(p.get("target_weight") or 0) > 0}
    caps = {n: float(p["max_weight"]) for n, p in pos.items() if p.get("max_weight")}

    px = {}
    for n in base:
        p = lt.PROXY if n == lt.PROXIED_LEG else pos[n]
        if p.get("ticker") and p.get("category"):
            px[n] = sek(p)
    frame = pd.DataFrame(px)
    bench = sek(lt.PROXY)

    navs = {}
    navs["model"] = lt.model_nav(frame, base, REBAL_BAND, caps, start=start)[0]
    t2 = lt.exclude_leg(base, lt.PROXIED_LEG, set(frame.columns), caps)
    navs["model_exlf"] = lt.model_nav(frame.drop(columns=[lt.PROXIED_LEG]), t2, REBAL_BAND, caps, start=start)[0]
    navs["model_m2"] = lt.model_nav(frame.assign(Saab=sek(lt.SAAB_POS)), lt.M2_TARGETS, REBAL_BAND, caps, start=start)[0]
    for col, (leg, p) in lt.SLOT_MODELS.items():
        try:
            navs[col] = lt.model_nav(frame.assign(**{leg: sek(p)}), lt.m2_slot_targets(leg), REBAL_BAND, caps, start=start)[0]
        except ValueError as e:      # no complete price row on/after start (e.g. short history)
            print(f"{col}: skipped ({e})")

    out = pd.DataFrame(navs)
    b = bench.reindex(bench.index.union(out.index)).ffill().reindex(out.index)
    out.insert(1, "bench", b)
    out = out.dropna()
    out = out / out.iloc[0] * 100
    out.index.name = "date"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, float_format="%.4f")
    print(f"BACKTEST (not live): {out.index[0].date()} -> {out.index[-1].date()}  start={start}, band {REBAL_BAND:.0%}")
    for c in out.columns:
        s = out[c]
        print(f"  {c:14} {s.iloc[-1]-100:+7.1f}%   max drawdown {(s / s.cummax() - 1).min():7.1%}")
    print("Today's targets on past prices; LF = URTH; in-sample; no account line.")


if __name__ == "__main__":
    main()
