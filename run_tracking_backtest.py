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
from vol_target import REBAL_BAND, REBAL_BAND_REL

OUT = ROOT / "comparison_results" / "tracking_backtest_series.csv"
DATA = config.raw_data_dir()


def fx_series(currency: str) -> pd.Series:
    fx = reader.load(reader.ticker_path(DATA, "fx", f"{currency}SEK=X"))["close"].dropna()
    return fx[~fx.index.duplicated(keep="last")]


def sek(pos: dict, freeze_fx_at: str | None = None) -> pd.Series:
    """Close in SEK. With freeze_fx_at the FX rate is held at that date's value, so the
    difference to the normal series is the currency effect (used by build_dashboard)."""
    s = reader.load(reader.ticker_path(DATA, pos["category"], pos["ticker"]))["close"].dropna()
    s = s[~s.index.duplicated(keep="last")]
    if pos["currency"] in ("USD", "EUR"):
        fx = fx_series(pos["currency"])
        if freeze_fx_at is not None:
            return (s * float(fx.asof(pd.Timestamp(freeze_fx_at)))).dropna()
        s = (s * fx.reindex(s.index.union(fx.index)).ffill().reindex(s.index)).dropna()
    return s


GOLD_PROXY = {"category": "commodities", "ticker": "GC_F", "currency": "USD"}   # same proxy run_comparison_backtest uses


def gold_sek(pos: dict, freeze_fx_at: str | None = None) -> pd.Series:
    """The Gold leg (an Avanza product with ~1 year of history) extended backwards with
    gold futures in SEK, scaled to match at the splice. The leg is treated as USD gold,
    so freezing FX divides the USD/SEK path out of the whole spliced series."""
    a = sek(pos)
    usd = fx_series("USD")
    g = sek(GOLD_PROXY)
    pre = g[g.index < a.index[0]]
    pre = pre * (a.iloc[0] / g.asof(a.index[0]))
    s = pd.concat([pre, a])
    s = s[~s.index.duplicated(keep="last")]
    if freeze_fx_at is not None:
        fx = usd.reindex(usd.index.union(s.index)).ffill().reindex(s.index)
        s = (s / fx * float(usd.asof(pd.Timestamp(freeze_fx_at)))).dropna()
    return s


def build_navs(start: str, freeze_fx: bool = False) -> pd.DataFrame:
    """The tracked models (plus URTH as 'bench') from `start`, rebased to 100."""
    fz = start if freeze_fx else None
    cfg = portfolio._load_portfolio_config()
    pos = {p["name"]: p for p in cfg["positions"]}
    base = {n: float(p.get("target_weight") or 0) for n, p in pos.items() if float(p.get("target_weight") or 0) > 0}
    caps = {n: float(p["max_weight"]) for n, p in pos.items() if p.get("max_weight")}

    px = {}
    for n in base:
        p = lt.PROXY if n == lt.PROXIED_LEG else pos[n]
        if p.get("ticker") and p.get("category"):
            px[n] = gold_sek(p, fz) if n == "Gold" else sek(p, fz)
    frame = pd.DataFrame(px)
    bench = sek(lt.PROXY, fz)

    navs = {}
    navs["model"] = lt.model_nav(frame, base, REBAL_BAND, caps, start=start, rel_band=REBAL_BAND_REL)[0]
    t2 = lt.exclude_leg(base, lt.PROXIED_LEG, set(frame.columns), lt.spread_caps(caps))
    navs["model_exlf"] = lt.model_nav(frame.drop(columns=[lt.PROXIED_LEG]), t2, REBAL_BAND, caps, start=start, rel_band=REBAL_BAND_REL)[0]
    navs["model_m2"] = lt.model_nav(frame.assign(Saab=sek(lt.SAAB_POS, fz)), lt.M2_TARGETS, REBAL_BAND, caps, start=start, rel_band=REBAL_BAND_REL)[0]
    for col, (leg, p) in lt.SLOT_MODELS.items():
        try:
            navs[col] = lt.model_nav(frame.assign(**{leg: sek(p, fz)}), lt.m2_slot_targets(leg), REBAL_BAND, caps, start=start, rel_band=REBAL_BAND_REL)[0]
        except ValueError as e:      # no complete price row on/after start (e.g. short history)
            print(f"{col}: skipped ({e})")
    for col, src in lt.EXLF_SLOT_MODELS.items():
        leg, p = lt.SLOT_MODELS[src]
        try:
            navs[col] = lt.model_nav(frame.drop(columns=[lt.PROXIED_LEG]).assign(**{leg: sek(p, fz)}),
                                     lt.m2_slot_exlf_targets(leg, caps), REBAL_BAND, caps, start=start, rel_band=REBAL_BAND_REL)[0]
        except ValueError as e:
            print(f"{col}: skipped ({e})")

    out = pd.DataFrame(navs)
    b = bench.reindex(bench.index.union(out.index)).ffill().reindex(out.index)
    out.insert(1, "bench", b)
    out = out.dropna()
    out = out / out.iloc[0] * 100
    out.index.name = "date"
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2026-01-01")
    ap.add_argument("--out", default=str(OUT), help="CSV path (default: the 2026 backtest file)")
    args = ap.parse_args()
    start, path = args.start, Path(args.out)
    out = build_navs(start)
    path.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(path, float_format="%.4f")
    print(f"BACKTEST (not live): {out.index[0].date()} -> {out.index[-1].date()}  start={start}, band +-{REBAL_BAND_REL:.0%} of target")
    for c in out.columns:
        s = out[c]
        print(f"  {c:14} {s.iloc[-1]-100:+7.1f}%   max drawdown {(s / s.cummax() - 1).min():7.1%}")
    print("Today's targets on past prices; LF = URTH; in-sample; no account line.")


if __name__ == "__main__":
    main()
