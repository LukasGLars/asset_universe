"""Live tracking of structure C vs the broad index (2026-12-02).

Answers "is the structure actually beating the index since we adopted it?"
with a MODEL portfolio, not the account balance: the account's TPV moves with
contributions, deposits and trade timing, which would flatter or punish the
structure for things it did not do. The model holds the current per-position
targets from config/portfolio.toml, starting at the adoption-day close,
rebalanced to target by the same rule as the live system (any leg more than
REBAL_BAND_REL of its target away, cash more than REBAL_BAND, or a leg above its
max_weight cap). Cash earns 0%.

Benchmark: URTH (iShares MSCI World ETF), dividend-adjusted, in SEK. It also
prices the model's LF Global Index leg: the LF NAV publishes a day late and so
misses the latest session, while URTH closes with AVGO and LLY. It is a proxy:
fees and pricing time differ from the LF fund actually held.

Every input's last bar date is printed, and an input lagging the newest bar by
more than STALE_DAYS is flagged STALE (CLAUDE.md: a live number is only as
good as the bar it was computed from).
"""
from __future__ import annotations

import pandas as pd

START = "2026-12-01"          # structure C adopted (PR #143), model starts at this close
BENCH = "MSCI World URTH"
PROXY = {"category": "benchmark", "ticker": "URTH", "currency": "USD"}
PROXIED_LEG = "LF Global Index"    # model leg priced with PROXY instead of its NAV
# Structure C, FROZEN (adopted 2026-12-01, replaced 2026-12-21 by No LF + Saab as the live
# structure). The "LF 25" and "No LF" comparison models are defined from this, not from
# config/portfolio.toml: the config now holds the live structure, and reading it here would
# silently rewrite those two models' history.
STRUCTURE_C = {"Broadcom": .20, "Eli Lilly": .25, "Gold": .10, "Visa": .10,
               "LF Global Index": .25, "Reactor Core Cash": .10}
# Scenario "M2" shape (2026-12-16): LF 15, an 8-point slot, AVGO 22 and the rest unchanged. Since
# 2026-12-18 the operator is selling ALL of LF, so M2 is no longer tracked as such: it is only the
# base the "No LF + slot" models below are derived from (LF's 15 points spread pro rata).
M2_TARGETS = {"Broadcom": .22, "Eli Lilly": .25, "Gold": .10, "Visa": .10,
              "LF Global Index": .15, "Saab": .08, "Reactor Core Cash": .10}
SAAB_POS = {"category": "se_equities", "ticker": "SAAB-B.ST", "currency": "SEK"}
APP_POS = {"category": "equities", "ticker": "APP", "currency": "USD"}


def m2_slot_targets(leg: str) -> dict:
    """M2 targets with the Saab slot given to `leg`."""
    t = {k: w for k, w in M2_TARGETS.items() if k != "Saab"}
    t[leg] = M2_TARGETS["Saab"]
    return t


# Slot models with LF sold (2026-12-18, operator is selling LF): M2 with the 8-point slot in
# `leg`, LF's 15 points spread pro rata over the other priced legs (an optimised split did not
# beat pro rata after the training window: MEMORY.md). series column -> (leg, price position).
# The LF 15 variants (Saab/ServiceNow/AppLovin/Palantir) were dropped the same day: LF is being
# sold in full, so keeping 15 points of it is no longer a live option. Nothing trades on these.
EXLF_SLOT_MODELS = {
    "model_m2_saab_exlf": ("Saab", SAAB_POS),
    "model_m2_app_exlf": ("AppLovin", APP_POS),
}
CASH_LEG = "Reactor Core Cash"
# When LF's points are spread over the other legs, Broadcom stops at 25% even though its trim
# cap (config max_weight) is 28%: a target at or just under the trim cap makes the cap fire
# constantly (270 rebalances since 2009 at 25/25) and the band never decides anything.
SPREAD_CAPS = {"Broadcom": .25}


def spread_caps(caps: dict | None = None) -> dict:
    """Caps for exclude_leg: the trim caps, tightened by SPREAD_CAPS."""
    out = dict(caps or {})
    for n, c in SPREAD_CAPS.items():
        out[n] = min(c, out.get(n, c))
    return out


def m2_slot_exlf_targets(leg: str, caps: dict | None = None) -> dict:
    """m2_slot_targets(leg) with LF Global Index sold, pro rata over the other priced legs."""
    t = m2_slot_targets(leg)
    return exclude_leg(t, PROXIED_LEG, {n for n in t if n != CASH_LEG}, spread_caps(caps))


STALE_DAYS = 4                # calendar days behind the newest input bar


def model_nav(prices: pd.DataFrame, targets: dict, band: float, caps: dict | None = None,
              start: str = START, rel_band: float | None = None) -> tuple[pd.Series, int]:
    """Daily NAV (start = 100) of a target-weight portfolio.

    prices: SEK closes, one column per non-cash target. Cash (any target name
    with no price column) is held at a constant value. Rebalances fully to
    targets whenever a leg is more than `band` off target or above its cap.
    Returns (nav, number_of_rebalances).
    """
    caps = caps or {}
    names = [n for n in targets if n in prices.columns]
    cash_w = sum(w for n, w in targets.items() if n not in prices.columns)
    # Base = the last close at or before `start` for every leg (a fund NAV
    # that publishes a day late has no bar ON the start date).
    px = prices[names].sort_index()
    px = px.reindex(px.index.union([pd.Timestamp(start)])).ffill()
    px = px[px.index >= pd.Timestamp(start)].dropna()
    if px.empty:
        raise ValueError(f"no complete price row on or after {start}")
    hold = {n: 100 * targets[n] / px[n].iloc[0] for n in names}   # units
    cash = 100 * cash_w
    out, rebal = [], 0
    for d, row in px.iterrows():
        vals = {n: hold[n] * row[n] for n in names}
        nav = sum(vals.values()) + cash
        out.append((d, nav))
        w = {n: v / nav for n, v in vals.items()}
        w_cash = cash / nav
        # rel_band (opt-in): a leg's line is rel_band x its target; cash keeps the
        # absolute band (same rule as vol_target.rebalance_instructions).
        off = any(abs(w[n] - targets[n]) > (rel_band * targets[n] if rel_band is not None and targets[n] > 0 else band)
                  for n in names) or abs(w_cash - cash_w) > band
        over_cap = any(w[n] > caps[n] for n in names if n in caps)
        if off or over_cap:
            hold = {n: nav * targets[n] / row[n] for n in names}
            cash = nav * cash_w
            rebal += 1
    return pd.Series(dict(out)).sort_index(), rebal


def exclude_leg(targets: dict, leg: str, priced: set, caps: dict | None = None) -> dict:
    """Targets with `leg` sold and its weight spread pro rata over the other
    priced legs (cash keeps its weight). A leg that would land above its cap
    is held at the cap and the excess goes pro rata to the rest."""
    caps = caps or {}
    keep = {n: w for n, w in targets.items() if n != leg}
    pool = [n for n in keep if n in priced]
    total = sum(keep[n] for n in pool) + targets.get(leg, 0.0)
    out, free = dict(keep), list(pool)
    while free:
        base = sum(keep[n] for n in free)
        room = total - sum(out[n] for n in pool if n not in free)
        trial = {n: keep[n] * room / base for n in free}
        hit = [n for n in free if n in caps and trial[n] > caps[n] + 1e-12]
        if not hit:
            out.update(trial); break
        for n in hit:
            out[n] = caps[n]; free.remove(n)
    return out


def _ret(s: pd.Series) -> float:
    return float(s.iloc[-1] / s.iloc[0] - 1)


def _mdd(s: pd.Series) -> float:
    return float((s / s.cummax() - 1).min())


def format_lines(nav: pd.Series, bench: pd.Series, last_bars: dict, rebal: int,
                 start: str = START, account: str | None = None) -> list[str]:
    # Same dates and carry-forward as the model: the fund NAV publishes a day
    # late, so its base must be the bar the model used, not the next one.
    bench = bench.sort_index()
    bench = bench.reindex(bench.index.union(nav.index)).ffill().reindex(nav.index).dropna()
    newest = max(last_bars.values())
    stale = sorted(n for n, d in last_bars.items() if (newest - d).days > STALE_DAYS)
    lines = [f"  Live Tracking  [Reactor Core C model vs {BENCH}, since {start} close]"]
    if len(nav) < 2 or len(bench) < 2:
        lines.append(f"    Status         : WAITING  (need a second close after {start}; "
                     f"model {len(nav)} / index {len(bench)} bars)")
    else:
        m, b = _ret(nav), _ret(bench)
        lines.append(f"    Reactor Core C : {m:+.1%}  (max drawdown {_mdd(nav):.1%}, rebalances {rebal})")
        lines.append(f"    {BENCH:<15}: {b:+.1%}  (max drawdown {_mdd(bench):.1%})")
        lines.append(f"    Difference     : {m - b:+.1%} pp  "
                     f"({'ahead' if m >= b else 'behind'}; through {min(nav.index[-1], bench.index[-1]):%Y-%m-%d})")
    if account is not None:
        lines.append(account)
    lines.append("    Last bars      : " + ", ".join(f"{n} {d:%Y-%m-%d}" for n, d in sorted(last_bars.items())))
    if stale:
        lines.append(f"    STALE          : {', '.join(stale)} -- >{STALE_DAYS}d behind the newest bar; "
                     f"the numbers above carry their last close forward")
    lines.append("    Note           : model at target weights (no contributions, cash 0%); "
                 "not the account balance")
    return lines


SERIES = "comparison_results/live_tracking_series.csv"


def asset_series(hist: pd.DataFrame, start: str = START) -> pd.DataFrame:
    """Current holdings' SEK prices from the account log, rebased to 100 at `start`.

    A holding = shares > 0 and a price in the latest snapshot (cash and manual
    rows have no price). Missing days carry the last price forward.
    """
    hist = hist.copy()
    hist["date"] = pd.to_datetime(hist["date"])
    last = hist[hist["date"] == hist["date"].max()]
    names = sorted(last.loc[(last["shares"] > 0) & (last["price_sek"] > 0), "name"])
    px = hist[hist["name"].isin(names)].pivot(index="date", columns="name", values="price_sek")
    px = px[px.index >= pd.Timestamp(start)].ffill()
    if px.empty:
        return px
    return px / px.iloc[0] * 100


def save_series(nav: pd.Series, bench: pd.Series, acct: pd.DataFrame | None = None,
                path: str = SERIES, start: str = START,
                assets: pd.DataFrame | None = None,
                variants: dict | None = None) -> pd.DataFrame:
    """Daily curves, each rebased to 100 at the model's first bar.

    model = Reactor Core C NAV, bench = URTH (same dates and carry-forward as
    format_lines), account = chained time-weighted account return (deposits
    removed) from account_returns(); blank before the first account day.
    """
    from pathlib import Path
    bench = bench.sort_index()
    bench = bench.reindex(bench.index.union(nav.index)).ffill().reindex(nav.index).dropna()
    out = pd.DataFrame({"model": nav / nav.iloc[0] * 100, "bench": bench / bench.iloc[0] * 100})
    out = out.dropna()
    for name, v in (variants or {}).items():      # e.g. model_exlf: same dates/rebase as model
        v = v.sort_index()
        out[name] = (v.reindex(v.index.union(out.index)).ffill().reindex(out.index)
                     / v.reindex(v.index.union(out.index)).ffill().reindex(out.index).iloc[0] * 100)
    out["account"] = float("nan")
    if acct is not None and len(acct):
        r = acct[acct.index > pd.Timestamp(start)]
        if len(r):
            idx = (1 + r["ret"]).cumprod() * 100
            out.loc[out.index.isin(idx.index), "account"] = idx.reindex(out.index).dropna()
            out.loc[out.index == pd.Timestamp(start), "account"] = 100.0
            out["account"] = out["account"].ffill()
    if assets is not None and len(assets):
        out = out.join(assets.reindex(out.index).ffill())
    out.index.name = "date"
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(path, float_format="%.4f")
    return out


# ── Actual account return (2026-12-02) ───────────────────────────────────────
# The nightly sync logs every position (shares, SEK price, SEK value) to
# HISTORY. Day over day, the external flow is what the holdings changed by,
# valued at TODAY's prices: a trade nets to ~0 (cash out = shares in), a
# deposit does not. Return = (V_t - flow) / V_{t-1} - 1, chained (time-
# weighted, so deposits neither flatter nor punish it). Known bias: a dividend
# lands as cash and counts as a deposit (return reads <= ~0.5pp/yr low).
# Validated on 2026-10-22..12-02 reconstructed from status.md history: crypto
# exits and the AVGO buy netted to <1k, the 12.5k LF deposit was detected, and
# a Visa trade recorded across two days netted to -355 kr (MEMORY.md).
HISTORY = "comparison_results/account_history.csv"
FIELDS = ["date", "name", "shares", "price_sek", "value_sek"]


def record_snapshot(rows: list[dict], date, path: str = HISTORY) -> None:
    """Upsert one day's positions (the latest run of a day wins)."""
    from pathlib import Path
    p = Path(path)
    day = pd.Timestamp(date).strftime("%Y-%m-%d")
    new = pd.DataFrame([{**{k: r.get(k) for k in FIELDS[1:]}, "date": day} for r in rows])[FIELDS]
    if p.exists():
        old = pd.read_csv(p, dtype={"date": str})
        new = pd.concat([old[old["date"] != day], new], ignore_index=True)
    new.sort_values(["date", "name"]).to_csv(p, index=False, float_format="%.6g")


# Rainy-day reserve, outside the structure the models describe (operator, 2026-12-23): the account
# line compares like with like, so these rows are left out of it. The log keeps them, and the
# FI@50 pace figures still count them.
RESERVE_ROWS = ("Spiltan Räntefond", "War Chest")


def account_returns(hist: pd.DataFrame) -> pd.DataFrame:
    """Per day: Reactor Core TPV, external flow and time-weighted return vs the prior day."""
    hist = hist[~hist["name"].isin(RESERVE_ROWS)].copy()
    hist["date"] = pd.to_datetime(hist["date"])
    days = sorted(hist["date"].unique())
    by = {d: g.set_index("name") for d, g in hist.groupby("date")}
    out = []
    for a, b in zip(days, days[1:]):
        A, B = by[a], by[b]
        v0, v1 = float(A["value_sek"].sum()), float(B["value_sek"].sum())
        flow = 0.0
        for n in A.index.union(B.index):
            r1 = B.loc[n] if n in B.index else None
            r0 = A.loc[n] if n in A.index else None
            px = r1["price_sek"] if r1 is not None else (r0["price_sek"] if r0 is not None else float("nan"))
            sh1 = float(r1["shares"]) if r1 is not None else 0.0
            sh0 = float(r0["shares"]) if r0 is not None else 0.0
            val1 = float(r1["value_sek"]) if r1 is not None else 0.0
            val0 = float(r0["value_sek"]) if r0 is not None else 0.0
            if pd.notna(px) and px > 0 and (sh0 or sh1):
                flow += (sh1 - sh0) * float(px)
            else:                                   # cash / manual rows: the value IS the holding
                flow += val1 - val0
        out.append({"date": b, "tpv": v1, "flow": flow, "ret": (v1 - flow) / v0 - 1 if v0 else 0.0})
    if not out:
        return pd.DataFrame(columns=["tpv", "flow", "ret"], index=pd.DatetimeIndex([], name="date"))
    return pd.DataFrame(out).set_index("date")


def account_line(hist: pd.DataFrame, start: str = START) -> str:
    r = account_returns(hist)
    r = r[r.index > pd.Timestamp(start)]
    if r.empty:
        return f"    Your account   : WAITING  (need a snapshot after {start})"
    twr = float((1 + r["ret"]).prod() - 1)
    return (f"    Your account   : {twr:+.1%}  (time-weighted, deposits removed; net deposits "
            f"{r['flow'].sum():+,.0f} kr; dividends count as deposits)")
