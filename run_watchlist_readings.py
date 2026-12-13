"""
Read-only watchlist readings: facts per candidate in config/watchlist.toml.

Prints, for each watchlist name, the price-based readings the entry screen
uses (distance to the 50-day average, 5/20/63-day returns, 20-day relative
strength vs SPY, a 5-day crash flag, next earnings date). It states facts
only: no pass/fail, no enter/drop, nothing is written, no position opened.

Usage:
    python run_watchlist_readings.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

import warnings
warnings.filterwarnings("ignore")

import pandas as pd

try:
    import tomllib
except ImportError:
    import tomli as tomllib  # type: ignore

from asset_universe import config
from asset_universe.store import reader

ROOT = Path(__file__).parent
WATCHLIST = ROOT / "config" / "watchlist.toml"
CATEGORIES = ["equities", "se_equities", "watchlist", "intl_etfs"]
CRASH_5D = -0.10


def _ret(prices: pd.Series, n: int) -> float | None:
    if len(prices) < n + 1:
        return None
    return float(prices.iloc[-1] / prices.iloc[-(n + 1)] - 1)


def readings(prices: pd.Series, spy: pd.Series) -> dict | None:
    """Price facts for one name. None if there are fewer than 50 closes."""
    prices = prices.dropna().sort_index()
    if len(prices) < 50:
        return None
    ma50 = float(prices.rolling(50, min_periods=25).mean().iloc[-1])
    r5, r20, r63 = _ret(prices, 5), _ret(prices, 20), _ret(prices, 63)
    s20 = _ret(spy.dropna().sort_index(), 20)
    return {
        "as_of": str(prices.index[-1].date()),
        "price": float(prices.iloc[-1]),
        "vs_ma50": float(prices.iloc[-1]) / ma50 - 1,
        "r5": r5, "r20": r20, "r63": r63,
        "rs20": (r20 - s20) if (r20 is not None and s20 is not None) else None,
        "crash5d": bool(r5 is not None and r5 <= CRASH_5D),
    }


def _find(data_dir: Path, ticker: str) -> pd.Series | None:
    for cat in CATEGORIES:
        path = reader.ticker_path(data_dir, cat, ticker)
        if path.exists():
            return reader.load(path)["close"]
    return None


def _pct(x: float | None) -> str:
    return "n/a" if x is None else f"{x * 100:+.1f}%"


def _earnings(ticker: str) -> str:
    try:
        from asset_universe.analysis.engine import _next_earnings
        d = _next_earnings(ticker)
        return str(d) if d else "unknown"
    except Exception:
        return "unknown"


def main() -> None:
    cfg = tomllib.loads(WATCHLIST.read_text(encoding="utf-8"))
    tickers = [v.get("ticker", t) for t, v in cfg.items() if isinstance(v, dict) and "theme" in v]
    data_dir = config.raw_data_dir()
    spy = _find(data_dir, "SPY")
    if spy is None:
        print("SPY not found in the data cache; relative strength unavailable.")
        spy = pd.Series(dtype=float)
    print("Watchlist readings (facts only, no verdicts)")
    print("| Ticker | As of | vs MA50 | 5d | 20d | 63d | RS 20d vs SPY | 5d crash | Next earnings |")
    print("|---|---|---|---|---|---|---|---|---|")
    for t in tickers:
        px = _find(data_dir, t)
        r = readings(px, spy) if px is not None else None
        if r is None:
            print(f"| {t} | no data yet | | | | | | | |")
            continue
        print(f"| {t} | {r['as_of']} | {_pct(r['vs_ma50'])} | {_pct(r['r5'])} | "
              f"{_pct(r['r20'])} | {_pct(r['r63'])} | {_pct(r['rs20'])} | "
              f"{'yes' if r['crash5d'] else 'no'} | {_earnings(t)} |")
    print("\nvs MA50 = price relative to its 50-day average. RS = 20-day return minus SPY's. "
          "Defense names are not listed individually in the watchlist yet.")


if __name__ == "__main__":
    main()
