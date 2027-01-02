"""Successor check (2027-01-02): if Sightline ever says CUT on a holding, what
replaces it? Decided in advance and recomputed every sync, so a sale never
leaves the money waiting on a decision.

A candidate (a watchlist name with recorded Sightline readings that passes its
own Sightline and growth-floor checks today) replaces holding H only if the
current model with H swapped for it is NOT WORSE than the current model on all
three of:
  1. total return            (backtest from BACKTEST_START, today's weights)
  2. max drawdown            (no deeper)
  3. correlation with Broadcom: the candidate's own weekly correlation with
     Broadcom no higher than that of the holding it replaces (the swap must not
     add AI-capex concentration; Eaton cleared 1-2 for Visa but sits ~0.55 with
     Broadcom in every sub-period vs Visa's ~0.33, see MEMORY.md). Measured per
     name, not on the model NAV: swapping in ANY calmer asset raises the model's
     correlation with Broadcom simply because Broadcom's share of the risk grows.
Among passing candidates the highest return wins. If none passes, the money
is spread over the remaining holdings by target weight (live_tracking.exclude_leg).

In-sample caveat: today's holdings were picked knowing they did well, so the
bar is hard to clear. That is accepted on purpose: a new name must not hurt.
Nothing here trades or alerts; it is shown on the dashboard only.
"""
from __future__ import annotations

import pandas as pd

import live_tracking as lt

BACKTEST_START = "2021-04-01"
AI_LEG = "Broadcom"
# Sightline ticker -> model leg name
HOLDINGS = {"AVGO": "Broadcom", "LLY": "Eli Lilly", "V": "Visa", "SAAB": "Saab"}


def _weekly_corr(a: pd.Series, b: pd.Series) -> float:
    df = pd.concat([a, b], axis=1).dropna().resample("W-FRI").last().pct_change().dropna()
    return float(df.iloc[:, 0].corr(df.iloc[:, 1]))


def stats(nav: pd.Series, own: pd.Series, ai: pd.Series, start: str) -> dict:
    """Model return and drawdown; `corr` is the swapped-in name's own correlation with Broadcom."""
    own, ai = own[own.index >= pd.Timestamp(start)], ai[ai.index >= pd.Timestamp(start)]
    return {"ret": lt._ret(nav), "mdd": lt._mdd(nav), "corr": _weekly_corr(own, ai)}


def passes(cand: dict, base: dict) -> dict:
    return {"return": cand["ret"] >= base["ret"], "drawdown": cand["mdd"] >= base["mdd"],
            "correlation": cand["corr"] <= base["corr"]}


def candidate_ok(entry: dict) -> bool:
    """Sightline HOLD/REQUALIFIED on its recorded readings and not below its growth floor."""
    from sightline import derive_state, CUT
    from run_watchlist_readings import rolling_growth
    rows = entry.get("readings")
    if not isinstance(rows, list) or not rows:
        return False
    kind = entry.get("kind_readings", "level")
    state, _ = derive_state(rows, None, kind)
    floor, roll = entry.get("floor_growth_pct"), rolling_growth(rows, kind)
    return state != CUT and not (floor is not None and roll is not None and roll < floor)


def evaluate(frame: pd.DataFrame, targets: dict, caps: dict, cands: dict[str, pd.Series],
             start: str = BACKTEST_START, band: float = .05, rel_band: float | None = None) -> dict:
    """frame: SEK closes of the model's priced legs; cands: name -> SEK close.
    Returns {holding_leg: {"successor", "rows": [...], "base": {...}}}."""
    run = lambda f, t: lt.model_nav(f, t, band, caps, start=start, rel_band=rel_band)[0]
    base_nav = run(frame, targets)
    ai = frame[AI_LEG]
    out = {}
    for leg in HOLDINGS.values():
        if leg not in targets:
            continue
        base = stats(base_nav, frame[leg], ai, start)     # corr = the holding's own tie to Broadcom
        rows = []
        for name, px in cands.items():
            t = {k: w for k, w in targets.items() if k != leg}
            t[name] = targets[leg]
            f = frame.drop(columns=[leg]).assign(**{name: px})
            try:
                s = stats(run(f, t), px, ai, start)
            except ValueError:          # candidate has no price on/after start
                continue
            p = passes(s, base)
            rows.append({"name": name, **{k: round(v, 4) for k, v in s.items()}, "checks": p, "ok": all(p.values())})
        rows.sort(key=lambda r: (not r["ok"], -sum(r["checks"].values()), -r["ret"]))
        ok = [r for r in rows if r["ok"]]
        out[leg] = {"successor": ok[0]["name"] if ok else None, "rows": rows,
                    "base": {k: round(v, 4) for k, v in base.items()}}
    return out


def build(start: str = BACKTEST_START) -> dict:
    """Live inputs from the local price store (the sync has it); keyed by Sightline ticker."""
    import tomllib
    from pathlib import Path
    import run_tracking_backtest as rtb
    from asset_universe import portfolio
    from vol_target import REBAL_BAND, REBAL_BAND_REL
    cfg = portfolio._load_portfolio_config()
    pos = {p["name"]: p for p in cfg["positions"]}
    caps = {n: float(p["max_weight"]) for n, p in pos.items() if p.get("max_weight")}
    targets = lt.m2_slot_exlf_targets("Saab", caps)          # the "No LF + Saab" model
    frame = pd.DataFrame({n: (rtb.gold_sek(pos[n]) if n == "Gold" else
                              rtb.sek(lt.SAAB_POS if n == "Saab" else pos[n]))
                          for n in targets if n != lt.CASH_LEG})
    wl = tomllib.loads((Path(__file__).parent / "config" / "watchlist.toml").read_text(encoding="utf-8"))
    us = set((Path(__file__).parent / "config" / "universes" / "us_equities.txt").read_text().split())
    held = {p.get("ticker") for p in pos.values()} | {lt.SAAB_POS["ticker"]}
    cur = {".DE": "EUR", ".ST": "SEK"}
    cands = {}
    for t, e in wl.items():
        tk = e.get("ticker", t) if isinstance(e, dict) else t
        if not isinstance(e, dict) or tk in held or not candidate_ok(e):
            continue
        sfx = next((k for k in cur if tk.endswith(k)), None)
        p = ({"category": "equities", "ticker": tk, "currency": "USD"} if tk in us else
             {"category": "watchlist", "ticker": tk, "currency": cur[sfx]} if sfx else None)
        if p is None:
            print(f"successor: {tk} skipped (no price position)")
            continue
        try:
            cands[e.get("name", t)] = rtb.sek(p)
        except Exception as ex:                              # not in the price store
            print(f"successor: {tk} skipped ({ex})")
    res = evaluate(frame, targets, caps, cands, start, REBAL_BAND, REBAL_BAND_REL)
    return {tk: dict(res[leg], tested=len(res[leg]["rows"])) for tk, leg in HOLDINGS.items() if leg in res}
