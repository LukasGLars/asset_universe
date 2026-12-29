import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_dashboard as bd

PRICE = {"A": 100.0, "LF Global Index": 600.0, "B": 50.0}
CUR = {"A": 1000.0, "LF Global Index": 600.0, "B": 0.0, bd.CASH: 400.0}


def test_trades_balance_and_cash_is_what_is_left():
    tl = bd.trade_list({"A": .5, "LF Global Index": .3, "B": .1, bd.CASH: .1}, CUR, PRICE, 2000.0)
    assert abs(sum(l["sek"] for l in tl["legs"])) < 1e-9
    cash = next(l for l in tl["legs"] if l["leg"] == bd.CASH)
    assert abs(tl["cash_after"] - (400.0 + cash["sek"])) < 1e-9


def test_whole_shares_but_fund_units_fractional():
    tl = bd.trade_list({"A": .5, "LF Global Index": .3, "B": .1, bd.CASH: .1}, CUR, PRICE, 2000.0)
    by = {l["leg"]: l for l in tl["legs"] if l["leg"] != bd.CASH}
    assert by["A"]["shares"] == 0.0 and by["B"]["shares"] == 4.0     # B: 10% of 2000 = 200 / 50
    tl = bd.trade_list({"A": .5, "LF Global Index": .4, bd.CASH: .1}, CUR, PRICE, 2000.0)
    lf = next(l for l in tl["legs"] if l["leg"] == "LF Global Index")
    assert lf["shares"] == 0.33                                       # fund units to 2 decimals


def test_a_held_leg_absent_from_the_model_is_sold_in_full():
    tl = bd.trade_list({"A": .9, bd.CASH: .1}, CUR, PRICE, 2000.0)
    lf = next(l for l in tl["legs"] if l["leg"] == "LF Global Index")
    assert lf["shares"] == -1.0 and lf["target"] == 0.0


def test_trade_html_shows_cash_gap_and_weights_after_trades():
    tl = bd.trade_list({"A": .5, "LF Global Index": .3, "B": .1, bd.CASH: .1}, CUR, PRICE, 2000.0)
    html = bd.fmt_trade_html(tl)
    cash = next(l for l in tl["legs"] if l["leg"] == bd.CASH)
    assert "Wt after" in html and "Cash now" in html and "target" in html
    assert f"{cash['now'] + cash['sek']:,.0f}".replace(",", " ") in html      # cash after the trades is printed


def test_cash_row_trade_is_target_minus_current():
    tl = bd.trade_list({"A": .5, "LF Global Index": .3, "B": .1, bd.CASH: .1}, CUR, PRICE, 2000.0)
    cash = next(l for l in tl["legs"] if l["leg"] == bd.CASH)
    gap = cash["target"] - cash["now"]
    html = bd.fmt_trade_html(tl)
    assert f"{'+' if gap >= 0 else '-'}{abs(gap):,.0f}".replace(",", " ") + " kr" in html
