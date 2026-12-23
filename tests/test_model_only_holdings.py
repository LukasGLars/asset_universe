import pandas as pd

import build_dashboard as bd
import run_tracking_backtest as rt


def _prices(idx):
    return pd.Series([100.0, 102.0, 101.0], index=pd.DatetimeIndex(idx))


def test_blank_column_from_the_account_log_is_refilled_from_prices(monkeypatch):
    # Saab was bought after the live start: the account log gives an all-blank column.
    dates = ["2026-12-01", "2026-12-02", "2026-12-03"]
    monkeypatch.setattr(rt, "sek", lambda pos: _prices(dates))
    monkeypatch.setattr(bd, "model_only_positions", lambda: {"Saab": {"ticker": "X"}})
    series = {"dates": dates, "Saab": [None, None, None]}
    bd.add_model_only_holdings(series)
    assert series["Saab"] == [100.0, 102.0, 101.0]


def test_complete_column_from_the_account_log_is_kept(monkeypatch):
    dates = ["2026-12-01", "2026-12-02", "2026-12-03"]
    monkeypatch.setattr(rt, "sek", lambda pos: _prices(dates))
    monkeypatch.setattr(bd, "model_only_positions", lambda: {"Saab": {"ticker": "X"}})
    series = {"dates": dates, "Saab": [100.0, 99.0, 98.0]}
    bd.add_model_only_holdings(series)
    assert series["Saab"] == [100.0, 99.0, 98.0]
