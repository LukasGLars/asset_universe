"""
build_dashboard.py

Builds the standalone dashboard from the series CSVs in comparison_results/:

  comparison_results/dashboard.html        public: charts + hover descriptions
  comparison_results/dashboard_local.html  LOCAL ONLY (gitignored): the same page, and
                                           hovering a model also lists the exact SEK
                                           and share counts to buy/sell to reach it

The trade lists read config/portfolio.toml (shares) and the price store, so they are
a snapshot of the last build: rebuild to refresh. Base = the Reactor Core account
(Gold, Broadcom, Eli Lilly, Visa, LF Global Index, Reactor Core Cash); Spiltan,
War Chest and crypto are outside it. Targets are the exact model weights, ignoring
the rebalance band. Whole shares (LF in fractional units); cash is what is left.

    python build_dashboard.py [--public | --local | --both]    (default --both)

The daily sync runs --public (the runner must never produce amounts); refresh_dashboard.ps1
runs --local on your machine after pulling the synced series and refreshing prices.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from asset_universe import config, portfolio
import live_tracking as lt

RES = ROOT / "comparison_results"
FRACTIONAL = {"LF Global Index"}          # fund units; everything else trades in whole shares
CASH = "Reactor Core Cash"
ACCOUNT_LEGS = ["Gold", "Broadcom", "Eli Lilly", "Visa", "Saab", "LF Global Index", CASH]

DESC = {
    "model": "(Reactor Core C.) The structure you ran until 2026-12-21, kept for comparison (frozen): AVGO 20, LLY 25, Gold 10, Visa 10, LF Global Index 25, cash 10. Rebalanced when a leg drifts past the band or hits its cap. LF is priced as URTH. Cash earns 0%.",
    "model_exlf": "(C ex-LF.) The old structure (frozen Structure C) with LF Global Index sold and its 25 points spread pro rata over the other priced legs (AVGO cap kept). Cash unchanged.",
    "model_m2_saab_exlf": "(No LF + Saab.) LF sold in full; the M2 shape (Saab 8, AVGO 22, LLY 25, Visa 10, Gold 10, cash 10) with LF's 15 points spread pro rata, Broadcom held at 25% (weights in the holdings table). Saab is the diversifier (about 0.1 correlation with AVGO), so this is the lower-risk way to use the slot. This is the structure you run now (adopted 2026-12-21).",
    "model_m2_app_exlf": "(No LF + AppLovin.) The same shape with AppLovin in the 8-point slot, LF's 15 points spread pro rata, Broadcom held at 25% (weights in the holdings table). In the 2021-04 study it returned more than No LF but with a deeper drawdown and more rebalancing, so not better after risk, and AppLovin's edge is one regime. Optimising the split did not beat pro rata out of sample.",
    "AppLovin": "APP. Applied AI (ad engine). Held only in No LF + AppLovin, not in your account. Only 5.7 yrs of history.",
    "Saab": "SAAB B. Defense. Part of the No LF + Saab structure (9.8%), the one you run now. The diversifier (about 0.1 correlation with AVGO).",
    "bench": "MSCI World through the URTH ETF, translated to SEK. The benchmark the model is compared with, and the proxy for the LF Global Index leg.",
    "account": "Your actual account, time-weighted (deposits removed), from the nightly holdings log.",
    "Broadcom": "AVGO. AI semiconductors and custom AI chips. Model target 20%: the upside and AI-capex bet.",
    "Eli Lilly": "LLY. Pharma, GLP-1 drugs. Model target 25%: the non-AI growth leg.",
    "Gold": "Gold in SEK. Model target 10%: the real-rate exposure.",
    "LF Global Index": "Global index fund (broad market). Model target 25%. The model prices it as URTH because the fund has no price feed.",
    "Spiltan Räntefond": "Swedish interest-rate fund held as Home Base, outside the Reactor Core targets.",
    "Visa": "Payments compounder. Model target 10%: steady, offsets AVGO. Currently underfilled in the account.",
}


# ── trade lists ──────────────────────────────────────────────────────────────
def model_targets(base: dict, priced: set, caps: dict) -> dict[str, dict]:
    """Target weights of every tracked model (same definitions live_tracking uses)."""
    out = {"model": dict(base),
           "model_exlf": lt.exclude_leg(base, lt.PROXIED_LEG, priced, lt.spread_caps(caps))}
    for col, (leg, _) in lt.EXLF_SLOT_MODELS.items():
        out[col] = lt.m2_slot_exlf_targets(leg, caps)
    return out


def trade_list(targets: dict, current: dict, price: dict, base_sek: float) -> dict:
    """Exact SEK and shares to reach `targets` (weights of base_sek) from `current` SEK values.

    Whole shares rounded to nearest (fund units to 2 decimals); the cash leg is what is
    left after the rounded trades, so the list always balances."""
    legs, spent = [], 0.0
    for leg in dict.fromkeys([*targets, *current]):       # a held leg absent from the model targets 0 (sold)
        if leg == CASH:
            continue
        cur = current.get(leg, 0.0)
        tgt = targets.get(leg, 0.0) * base_sek
        p = price[leg]
        sh = round((tgt - cur) / p, 2) if leg in FRACTIONAL else float(round((tgt - cur) / p))
        spent += sh * p
        legs.append({"leg": leg, "now": cur, "target": tgt, "shares": sh, "sek": sh * p, "price": p})
    cash_now = current.get(CASH, 0.0)
    legs.append({"leg": CASH, "now": cash_now, "target": targets.get(CASH, 0.0) * base_sek,
                 "shares": None, "sek": -spent, "price": None})
    return {"base": base_sek, "legs": legs, "cash_after": cash_now - spent}


def all_trade_lists() -> dict:
    from run_tracking_backtest import sek as sek_series
    snap = portfolio.snapshot()
    cfg = portfolio._load_portfolio_config()
    rows = snap.set_index("name")
    current = {n: float(rows.loc[n, "value_sek"]) for n in ACCOUNT_LEGS}
    price = {n: float(rows.loc[n, "price_sek"]) for n in ACCOUNT_LEGS if n != CASH}
    for leg, pos in model_only_positions().items():
        price[leg] = float(sek_series(pos).iloc[-1])
    base = dict(lt.STRUCTURE_C)          # frozen: the config now holds the live structure
    caps = {p["name"]: float(p["max_weight"]) for p in cfg["positions"] if p.get("max_weight")}
    base_sek = sum(current.values())
    out = {}
    for col, tg in model_targets(base, set(base) - {CASH}, caps).items():
        out[col] = trade_list(tg, current, price, base_sek)
    return out


def fmt_trade_html(tl: dict) -> str:
    def k(v):
        return f"{v:,.0f}".replace(",", " ")
    rows = ["<table class=tt><tr><th>Leg</th><th>Now</th><th>Wt now</th><th>Target</th><th>Wt target</th><th>Trade</th><th>Shares</th><th>Wt after</th></tr>"]
    for l in tl["legs"]:
        act = "Buy" if l["sek"] > 0 else "Sell"
        if l["leg"] == CASH:
            gap = l["target"] - l["now"]                  # cash trade = target minus current, like every leg: - means spend cash
            trade, sh = (f"{'+' if gap >= 0 else '-'}{k(abs(gap))} kr", "")
            after = l["now"] + l["sek"]
        else:
            after = l["now"] + l["sek"]
            trade = f"{act} {k(abs(l['sek']))} kr" if abs(l["sek"]) >= 0.5 else "-"
            sh = (f"{abs(l['shares']):,.2f}".replace(",", " ") if l["leg"] in FRACTIONAL else f"{abs(l['shares']):.0f}") if l["shares"] else ""
            sh = f"{act.lower()} {sh}" if sh else ""
        w_now, w_tgt = l["now"] / tl["base"] * 100, l["target"] / tl["base"] * 100
        rows.append(f"<tr><td>{l['leg']}</td><td>{k(l['now'])}</td><td>{w_now:.1f}%</td><td>{k(l['target'])}</td>"
                    f"<td>{w_tgt:.1f}%</td><td>{trade}</td><td>{sh}</td><td>{after / tl['base'] * 100:.1f}%</td></tr>")
    rows.append("</table>")
    cash = next(l for l in tl["legs"] if l["leg"] == CASH)
    extra = cash["now"] - cash["target"]
    summary = (f"<p><b>Cash now {k(cash['now'])} kr ({cash['now'] / tl['base'] * 100:.1f}%)</b>; the target is "
               f"{k(cash['target'])} kr ({cash['target'] / tl['base'] * 100:.1f}%), so "
               f"<b>{k(abs(extra))} kr {'above' if extra >= 0 else 'below'} target</b>. "
               f"After these trades: {k(tl['cash_after'])} kr ({tl['cash_after'] / tl['base'] * 100:.1f}%).</p>")
    return (f"<b>To reach this model</b> (account {k(tl['base'])} kr)" + summary + "".join(rows)
            + "<i>Exact target weights, band ignored; whole shares, so cash is what is left. Snapshot of the last build.</i>")


# ── series ───────────────────────────────────────────────────────────────────
def read_series(path: Path) -> dict:
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    d = {"dates": [r["date"] for r in rows]}
    for key in rows[0]:
        if key != "date":
            d[key] = [float(r[key]) if r[key] != "" else None for r in rows]
    return d


HOLDINGS = ["Broadcom", "Eli Lilly", "Gold", "LF Global Index", "Spiltan Räntefond", "Visa"]


def fx_effects(live_start: str, bt_start: str, bt2_start: str, end: str) -> dict:
    """Currency effect in percentage points: each model's SEK return minus the same model
    with USD/SEK frozen at the start date. Holdings likewise (live window only)."""
    import run_tracking_backtest as rt
    pos = {p["name"]: p for p in portfolio._load_portfolio_config()["positions"]}
    usd = rt.fx_series("USD")
    out = {"usdsek": {}}
    for tag, start in (("live", live_start), ("bt", bt_start), ("bt2", bt2_start)):
        a, f = rt.build_navs(start), rt.build_navs(start, freeze_fx=True)
        out[tag] = {c: round(float(a[c].iloc[-1] - f[c].iloc[-1]), 1) for c in a.columns if c in f}
        out["usdsek"][tag] = round((float(usd.asof(pd.Timestamp(end))) / float(usd.asof(pd.Timestamp(start))) - 1) * 100, 1)
    for n in HOLDINGS:
        p = pos.get(n, {})
        if n == "Gold" or p.get("currency") in ("USD", "EUR"):
            s, sf = (rt.gold_sek(p), rt.gold_sek(p, live_start)) if n == "Gold" else (rt.sek(p), rt.sek(p, live_start))
            s, sf = s[s.index >= live_start], sf[sf.index >= live_start]
            out["live"][n] = round((s.iloc[-1] / s.iloc[0] - sf.iloc[-1] / sf.iloc[0]) * 100, 1)
        else:
            out["live"][n] = 0.0
    for n, p in model_only_positions().items():
        if p["currency"] in ("USD", "EUR"):
            s, sf = rt.sek(p), rt.sek(p, live_start)
            s, sf = s[s.index >= live_start], sf[sf.index >= live_start]
            out["live"][n] = round((s.iloc[-1] / s.iloc[0] - sf.iloc[-1] / sf.iloc[0]) * 100, 1)
        else:
            out["live"][n] = 0.0
    return out


KC_CORR, KC_CAPTURE = 0.5, 0.5     # warning levels (operator can change): correlation with AVGO, share of AVGO's loss


def kc_status(n_now: int, n_prev: int) -> str:
    """Keep / Watch / Trim: two or more warnings at both of the last two quarter reads = Trim."""
    if n_now >= 2 and n_prev >= 2:
        return "Trim"
    return "Watch" if n_now >= 1 else "Keep"


def keep_or_cut() -> dict:
    """Per holding: rolling 52-week correlation with AVGO, loss in AVGO's worst 5% of weeks as a
    share of AVGO's loss, and the 3-year CAGR edge over URTH, now and 3 months ago. Weekly SEK."""
    import run_tracking_backtest as rt
    pos = {p["name"]: p for p in portfolio._load_portfolio_config()["positions"]}
    s = {"AVGO": rt.sek(pos["Broadcom"]), "Visa": rt.sek(pos["Visa"]), "Eli Lilly": rt.sek(pos["Eli Lilly"]),
         "Saab": rt.sek(lt.SAAB_POS), "Gold": rt.gold_sek(pos["Gold"]), "URTH": rt.sek(lt.PROXY)}
    d = pd.concat(s, axis=1, sort=True).ffill().dropna()
    end = d.index[-1]
    prev = end - pd.DateOffset(months=3)

    def read(asof, c):
        dd = d[d.index <= asof]
        w = dd.resample("W-FRI").last().pct_change().dropna()
        corr = float(w["AVGO"].rolling(52).corr(w[c]).iloc[-1])
        q = w["AVGO"] <= w["AVGO"].quantile(.05)
        cap = float(w.loc[q, c].mean() / w.loc[q, "AVGO"].mean())
        x = dd[dd.index >= asof - pd.DateOffset(years=3)]
        yrs = (x.index[-1] - x.index[0]).days / 365.25
        edge = float((x[c].iloc[-1] / x[c].iloc[0]) ** (1 / yrs) - (x["URTH"].iloc[-1] / x["URTH"].iloc[0]) ** (1 / yrs))
        warn = [corr > KC_CORR, cap > KC_CAPTURE, False if c == "Gold" else edge <= 0]   # gold is not meant to beat URTH
        return {"corr": round(corr, 2), "cap": round(cap, 2), "edge": None if c == "Gold" else round(edge, 3),
                "w": warn, "n": int(sum(warn))}

    rows = []
    for c in ("Visa", "Eli Lilly", "Saab", "Gold"):
        now, before = read(end, c), read(prev, c)
        rows.append({"k": c, "now": now, "prev": before, "status": kc_status(now["n"], before["n"])})
    return {"asof": str(end.date()), "prev": str(prev.date()), "rows": rows,
            "th": {"corr": KC_CORR, "cap": KC_CAPTURE}}


def risk_stats(x: pd.Series) -> dict:
    """Return, CAGR, max drawdown and efficiency ratios of one NAV curve (rf = 0)."""
    yrs = (x.index[-1] - x.index[0]).days / 365.25
    tot = float(x.iloc[-1] / x.iloc[0] - 1)
    cagr = (1 + tot) ** (1 / yrs) - 1
    dd = float((x / x.cummax() - 1).min())
    r = x.pct_change().dropna()
    return {"tot": round(tot, 4), "cagr": round(cagr, 4), "dd": round(dd, 4),
            "calmar": round(cagr / -dd, 2) if dd < 0 else None,
            "tdd": round(tot / -dd, 1) if dd < 0 else None,
            "sharpe": round(float(r.mean() / r.std() * 252 ** .5), 2)}


def risk_tables(starts: dict) -> dict:
    """Risk-adjusted metrics per backtest window and model, in SEK and with USD/SEK frozen at the
    window start (ex-FX). Same navs as the backtest charts; no amounts, safe on the public page."""
    import run_tracking_backtest as rt
    out = {}
    for tag, start in starts.items():
        a, f = rt.build_navs(start), rt.build_navs(start, freeze_fx=True)
        out[tag] = {c: {"sek": risk_stats(a[c]), "exfx": risk_stats(f[c])} for c in a.columns if c in f}
    return out


def model_only_positions() -> dict:
    """Holdings that a tracked model has but your account does not (price positions)."""
    return {leg: pos for leg, pos in lt.EXLF_SLOT_MODELS.values()}


def add_model_only_holdings(series: dict) -> None:
    """Adds their SEK prices, rebased to 100 at the live start, as extra columns of the live
    series so the holdings chart covers every holding of every tracked model."""
    import run_tracking_backtest as rt
    idx = pd.DatetimeIndex(series["dates"])
    for name, pos in model_only_positions().items():
        s = rt.sek(pos)
        s = s.reindex(s.index.union(idx)).ffill().reindex(idx)
        # A holding bought after the live start (Saab, 2026-12-21) arrives from the account log
        # as an all-blank column, because the log has no row for it on the start date: refill it
        # from prices. A complete column from the log is kept.
        have = series.get(name)
        if s.isna().any() or (have is not None and all(v is not None for v in have)):
            continue
        series[name] = [round(float(v), 4) for v in s / s.iloc[0] * 100]

# ── Sightline section (2026-12-19) ───────────────────────────────────────────
# Config only (config/sightline.toml is public), so safe on the public page.
# Per holding: state, latest reading, the number the NEXT report must beat (the
# same quarter a year earlier -- below it is YoY < 0, the CUT rule), the room
# left to fall, any pending guide, the manual-reading status, and the YoY history.

def _next_label(label: str) -> str:
    import sightline as sl
    prefix, year, q = sl.parse_quarter(label)
    width = 2 if year < 100 else 4
    year, q = (year + 1, 1) if q == 4 else (year, q + 1)
    return f"{prefix}{year:0{width}d}Q{q}"


def _series_card(readings: list[dict], kind: str, guides: list[dict] | None = None,
                 sequential: bool = False) -> dict:
    import sightline as sl
    ys = sl.yoy_series(readings, kind)
    hist = [[q, round(y * 100, 1)] for q, _, y in ys if y is not None]
    latest_q, latest_v, latest_y = ys[-1] if ys else (None, None, None)
    out = {"hist": hist, "levels": [[r["quarter"].upper(), float(r["value"])] for r in
                                    sorted(readings, key=lambda r: sl._sort_key(r["quarter"]))][-7:],
           "latest_q": latest_q, "latest_v": latest_v,
           "latest_yoy": None if latest_y is None else round(latest_y * 100, 1)}
    if latest_q is None:
        return out
    nxt = _next_label(latest_q)
    out["next_q"] = nxt
    if kind == "growth":                       # the reading IS the YoY: CUT below 0%
        out["threshold"], out["room_pp"] = 0.0, round(latest_v, 1)
    else:
        prior = {r["quarter"].upper(): float(r["value"]) for r in readings}.get(sl.prior_year_label(nxt))
        if prior:
            out["threshold"], out["room_pct"] = prior, round((prior / latest_v - 1) * 100, 1)
    if sequential and kind == "level":
        # Sequential rule: next quarter must not print below the latest one, unless the
        # same transition a year earlier was also a dip (seasonal). Binding when higher.
        by_q = {r["quarter"].upper(): float(r["value"]) for r in readings}
        if sl.seq_decline(by_q, nxt, latest_v - 1e-9) is not None:
            out["seq_threshold"] = latest_v
    g = [x for x in (guides or []) if x["quarter"].upper() == nxt]
    if g:
        gv = float(g[0]["value"])
        out["guide"] = gv
        if out.get("threshold"):
            out["guide_yoy"] = round((gv / out["threshold"] - 1) * 100, 1)
    return out


# Plain-language name of the number each card tracks (the config's
# `observable` is the precise definition and is shown as small print).
SL_SHORT = {"AVGO": "AI chip revenue", "LLY": "Mounjaro + Zepbound revenue",
            "V": "Payments volume", "SAAB": "Order backlog"}


def sightline_cards(today=None, succ: dict | None = None) -> list[dict]:
    import sightline as sl
    cfg = sl.load_config()
    cards = []
    for t, e in cfg.items():
        if t == "exemptions":
            continue
        state, detail = sl.entry_state(e)
        c = {"ticker": t, "name": e.get("name", t), "short": SL_SHORT.get(t, e["observable"]),
             "observable": e["observable"], "unit": e.get("unit", ""),
             "kind": e.get("kind", "level"), "state": state, "detail": detail, "action": e["action"],
             "main": _series_card(e.get("readings", []), e.get("kind", "level"), e.get("guides"),
                                  str(e.get("sequential", "")).lower() == "true")}
        if e.get("readings2"):
            c["second"] = dict(_series_card(e["readings2"], e.get("kind2", "level")),
                               label=e.get("short2", "second"), kind=e.get("kind2", "level"))
        due = sl.reading_due(e, today)
        c["reading"] = ({"status": due[0], "detail": due[1].replace("{ticker}", t)} if due
                        else {"status": "AUTO", "detail": "read automatically from the 8-K on EDGAR"})
        if succ and t in succ:
            s = succ[t]
            c["successor"] = {"name": s["successor"], "tested": s["tested"],
                              "closest": next((r["name"] for r in s["rows"] if not r["ok"]), None)}
        cards.append(c)
    return cards


TEMPLATE = (ROOT / "dashboard_template.html").read_text(encoding="utf-8")


def model_target_weights() -> dict:
    """Target weights (fractions of the Reactor Core account) per tracked model. Config only,
    no prices and no account values, so it is safe on the public page."""
    cfg = portfolio._load_portfolio_config()
    base = dict(lt.STRUCTURE_C)          # frozen: the config now holds the live structure
    caps = {p["name"]: float(p["max_weight"]) for p in cfg["positions"] if p.get("max_weight")}
    return model_targets(base, set(base) - {CASH}, caps)


def build(trades: dict | None, out: Path) -> None:
    lt_s = read_series(RES / "live_tracking_series.csv")
    lb_s = read_series(RES / "tracking_backtest_series.csv")
    lb2_s = read_series(RES / "tracking_backtest_2021_series.csv")
    try:
        add_model_only_holdings(lt_s)
    except Exception as e:                    # needs the price store; the page still builds without it
        print(f"model-only holdings skipped: {e}")
    try:
        fx = fx_effects(lt_s["dates"][0], lb_s["dates"][0], lb2_s["dates"][0], lt_s["dates"][-1])
    except Exception as e:                    # needs the price store; the page still builds without it
        print(f"FX effect skipped: {e}")
        fx = {}
    tr = {k: fmt_trade_html(v) for k, v in (trades or {}).items()}
    try:
        risk = risk_tables({"bt2": lb2_s["dates"][0], "bt": lb_s["dates"][0]})
    except Exception as e:                    # needs the price store; the page still builds without it
        print(f"risk table skipped: {e}")
        risk = {}
    try:
        kc = keep_or_cut()
    except Exception as e:                    # needs the price store; the page still builds without it
        print(f"keep-or-cut skipped: {e}")
        kc = None
    try:
        tg = model_target_weights()
    except Exception as e:
        print(f"model holdings skipped: {e}")
        tg = {}
    try:
        try:
            import successor
            succ = successor.build()
        except Exception as e:
            print(f"successor check skipped: {e}")
            succ = None
        slc = sightline_cards(succ=succ)
    except Exception as e:
        print(f"sightline section skipped: {e}")
        slc = []
    try:                                       # percentages only: no TPV or account values on the public page
        _fi = portfolio.fi_pace(config.raw_data_dir())
        fi = {"awar": float(_fi["awar"]), "req": float(_fi["required_cagr"])}
    except Exception as e:
        print(f"FI pace skipped: {e}")
        fi = None
    acct = None                                # your own weights: local page only
    if trades and "model" in trades:
        t0 = trades["model"]
        acct = {l["leg"]: l["now"] / t0["base"] for l in t0["legs"]}
    html = (TEMPLATE.replace("__KC__", json.dumps(kc)).replace("__RISK__", json.dumps(risk)).replace("__TARGETS__", json.dumps(tg)).replace("__ACCT__", json.dumps(acct))
            .replace("__LT__", json.dumps(lt_s)).replace("__FX__", json.dumps(fx))
            .replace("__LB__", json.dumps(lb_s)).replace("__LB2__", json.dumps(lb2_s)).replace("__DESC__", json.dumps(DESC, ensure_ascii=False))
            .replace("__TRADES__", json.dumps(tr, ensure_ascii=False))
            .replace("__SL__", json.dumps(slc, ensure_ascii=False)).replace("__FI__", json.dumps(fi)))
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)} ({len(html) // 1024} KB){' with trade lists' if trades else ''}")


def main() -> None:
    which = sys.argv[1] if len(sys.argv) > 1 else "--both"     # --public (CI) | --local | --both
    if which in ("--public", "--both"):
        build(None, RES / "dashboard.html")
    if which in ("--local", "--both"):
        try:
            build(all_trade_lists(), RES / "dashboard_local.html")
        except Exception as e:                # the public page must never depend on this
            print(f"dashboard_local.html skipped: {e}")


if __name__ == "__main__":
    main()
