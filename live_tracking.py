"""Live tracking of structure C vs the broad index (2026-12-02).

Answers "is the structure actually beating the index since we adopted it?"
with a MODEL portfolio, not the account balance: the account's TPV moves with
contributions, deposits and trade timing, which would flatter or punish the
structure for things it did not do. The model holds the current per-position
targets from config/portfolio.toml, starting at the adoption-day close,
rebalanced to target by the same rule as the live system (any leg more than
REBAL_BAND from target, or above its max_weight cap). Cash earns 0%.

Benchmark: LF Global Index NAV (the MSCI World tracker held in the account).

Every input's last bar date is printed, and an input lagging the newest bar by
more than STALE_DAYS is flagged STALE (CLAUDE.md: a live number is only as
good as the bar it was computed from).
"""
from __future__ import annotations

import pandas as pd

START = "2026-12-01"          # structure C adopted (PR #143), model starts at this close
BENCH = "LF Global Index"
STALE_DAYS = 4                # calendar days behind the newest input bar


def model_nav(prices: pd.DataFrame, targets: dict, band: float, caps: dict | None = None,
              start: str = START) -> tuple[pd.Series, int]:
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
        drift = max([abs(w[n] - targets[n]) for n in names] + [abs(w_cash - cash_w)])
        over_cap = any(w[n] > caps[n] for n in names if n in caps)
        if drift > band or over_cap:
            hold = {n: nav * targets[n] / row[n] for n in names}
            cash = nav * cash_w
            rebal += 1
    return pd.Series(dict(out)).sort_index(), rebal


def _ret(s: pd.Series) -> float:
    return float(s.iloc[-1] / s.iloc[0] - 1)


def _mdd(s: pd.Series) -> float:
    return float((s / s.cummax() - 1).min())


def format_lines(nav: pd.Series, bench: pd.Series, last_bars: dict, rebal: int,
                 start: str = START) -> list[str]:
    # Same dates and carry-forward as the model: the fund NAV publishes a day
    # late, so its base must be the bar the model used, not the next one.
    bench = bench.sort_index()
    bench = bench.reindex(bench.index.union(nav.index)).ffill().reindex(nav.index).dropna()
    newest = max(last_bars.values())
    stale = sorted(n for n, d in last_bars.items() if (newest - d).days > STALE_DAYS)
    lines = [f"  Live Tracking  [structure C model vs {BENCH}, since {start} close]"]
    if len(nav) < 2 or len(bench) < 2:
        lines.append(f"    Status         : WAITING  (need a second close after {start}; "
                     f"model {len(nav)} / index {len(bench)} bars)")
    else:
        m, b = _ret(nav), _ret(bench)
        lines.append(f"    Structure C    : {m:+.1%}  (max drawdown {_mdd(nav):.1%}, rebalances {rebal})")
        lines.append(f"    {BENCH:<15}: {b:+.1%}  (max drawdown {_mdd(bench):.1%})")
        lines.append(f"    Difference     : {m - b:+.1%} pp  "
                     f"({'ahead' if m >= b else 'behind'}; through {min(nav.index[-1], bench.index[-1]):%Y-%m-%d})")
    lines.append("    Last bars      : " + ", ".join(f"{n} {d:%Y-%m-%d}" for n, d in sorted(last_bars.items())))
    if stale:
        lines.append(f"    STALE          : {', '.join(stale)} -- >{STALE_DAYS}d behind the newest bar; "
                     f"the numbers above carry their last close forward")
    lines.append("    Note           : model at target weights (no contributions, cash 0%); "
                 "not the account balance")
    return lines
