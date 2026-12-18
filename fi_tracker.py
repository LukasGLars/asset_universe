"""
FI@50 portfolio dashboard.

Usage:
    python fi_tracker.py
"""

import sys
import math
import warnings
warnings.filterwarnings("ignore")

from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

import pandas as pd
from asset_universe import config, portfolio
from asset_universe.analysis.engine import current_regime, query as engine_query

DATA_DIR = config.raw_data_dir()

# ── Data freshness banner ───────────────────────────────────────────────────────
# This script prints TRADE INSTRUCTIONS (rebalance actions, cash deployment,
# tactical triggers). Those are only as good as the store's last bar, and
# nothing here previously said how old that was -- a local run against a
# stale store printed a share count and price with no indication anything
# was wrong. That happened on 2026-08-19: the store was a day behind, so
# AVGO's real drift (+9.66%, 0.34pp inside the band) was reported as +8.6%.
#
# check_local_data_freshness.py has existed since 2026-07-07 for exactly
# this and is wired into sync.yml, so CI is already gated -- but it only
# protects a run that remembers to invoke it first. Reading the same check
# here means a stale run cannot look like a fresh one, whoever started it.
#
# WARN ONLY, never exit non-zero: sync.yml pipes this script's stdout into
# status.md and preview_notification.yml diffs it, so aborting would replace
# the dashboard with nothing on a day the market simply hasn't closed yet.
# The freshness gate that *does* fail the pipeline runs earlier in sync.yml;
# this is the reader-facing half.
try:
    from check_local_data_freshness import check_freshness

    _fresh, _latest_bar, _required_since = check_freshness(DATA_DIR)
except Exception as _e:
    _fresh, _latest_bar, _required_since = True, None, None
    print(f"  [freshness check unavailable — {_e}]")

if not _fresh:
    print("!" * 62)
    print("  STALE DATA -- TRADE INSTRUCTIONS BELOW MAY BE WRONG")
    print(f"  Store's latest bar : {_latest_bar}")
    print(f"  Expected since     : {_required_since}")
    print("  Fix: python check_local_data_freshness.py")
    print("!" * 62)

# ── Pre-compute regime state (used by both macro and signals sections) ──────────

try:
    reg = current_regime(DATA_DIR)
    _regime_error = None
except Exception as _e:
    reg = None
    _regime_error = _e

# ── Portfolio snapshot ──────────────────────────────────────────────────────────
# fi_pace() derives TPV as sum(snapshot().value_sek) and raises if any share
# position is missing price data (see its docstring), so it's wrapped the
# same way current_regime() already is: a data outage blanks only the
# TPV-dependent lines below, not the whole dashboard (guard/signals/earnings
# sections don't need TPV and must keep working).

snap = portfolio.snapshot(DATA_DIR)
try:
    fi = portfolio.fi_pace(DATA_DIR)
    _fi_error = None
except Exception as _e:
    fi = None
    _fi_error = _e
tpv = fi["tpv_sek"] if fi else None

print("=" * 62)
print("ASSET UNIVERSE -- REACTOR CORE C -- PORTFOLIO SNAPSHOT")
print("=" * 78)
# Per-asset target/drift: the 2026-09-04 restructure states the allocation per
# asset, so drift belongs on the position row rather than only at bucket level.
_tw = portfolio.target_weights()
print(f"{'Position':<22} {'Shares':>7} {'Price':>10} {'Value SEK':>12} {'Wt':>6}"
      f" {'Tgt':>6} {'Drift':>7}")
print("-" * 78)

for _, row in snap.iterrows():
    # Funds are held in fractional units (Spiltan 1307.311537), so int() here
    # would silently report a different holding than the one being valued.
    _sh = row["shares"]
    shares_str = ("-" if not _sh else
                  f"{int(_sh)}" if float(_sh).is_integer() else f"{_sh:,.2f}")
    price_str  = f"{row['price_sek']:,.0f} kr" if pd.notna(row["price_sek"]) else (
                 "STALE" if row.get("needs_price") else "manual")
    value_str  = f"{row['value_sek']:,.0f} kr" if pd.notna(row["value_sek"]) else "-"
    wt_str     = f"{row['weight']:.1%}"
    _t = _tw.get(row["name"])
    tgt_str    = f"{_t:.1%}" if _t is not None else "-"
    drift_str  = f"{row['weight'] - _t:+.1%}" if _t is not None else "-"
    print(f"  {row['name']:<20} {shares_str:>7} {price_str:>10} {value_str:>12} {wt_str:>6}"
          f" {tgt_str:>6} {drift_str:>7}")

print("-" * 78)
if tpv is not None:
    print(f"  {'TPV':<20} {'':>7} {'':>10} {tpv:>12,.0f} kr")
    # Target column reads config/portfolio.toml [buckets] -- printed so the
    # bucket-level drift is visible daily instead of only found by
    # inspecting status.md against MEMORY.md prose (which had carried two
    # different splits at once). No alert and no trade instruction: the
    # split is a deliberate operator trade-off, not a banded rule.
    _bucket_tgt = portfolio.bucket_targets()
    # Driven by config + what positions actually carry, NOT a hardcoded list:
    # a bucket added to portfolio.toml but missed here would drop silently out
    # of this table while still counting toward TPV, so the rows would stop
    # summing to 100% and every drift figure would be quietly wrong.
    _labels = {"reactor_core": "Reactor Core", "home_base": "Home Base",
               "war_chest": "War Chest", "crypto_sleeve": "Crypto Sleeve"}
    _order = list(_bucket_tgt) + [b for b in snap["bucket"].unique() if b not in _bucket_tgt]
    for bucket in _order:
        label = _labels.get(bucket, bucket.replace("_", " ").title())
        sub = snap[snap["bucket"] == bucket]["value_sek"].sum()
        pct = sub / tpv if tpv else 0
        if bucket in _bucket_tgt:
            tgt = _bucket_tgt[bucket]
            drift = pct - tgt
            print(f"    {label:<18} {sub:>12,.0f} kr  ({pct:>5.1%})"
                  f"   target {tgt:>5.1%}  drift {drift:+.1%}")
        else:
            print(f"    {label:<18} {sub:>12,.0f} kr  ({pct:>5.1%})")
else:
    print(f"  TPV : [unavailable — {_fi_error}]")

# ── FI@50 pace ──────────────────────────────────────────────────────────────────

print(f"\n{'='*62}")
print("FI@50 PACE TRACKER")
print(f"{'='*62}")

if fi:
    pace_icon = "ON PACE" if fi["on_pace"] else "BEHIND"
    print(f"  Start  ({fi['start_date']})  :  {fi['start_value_sek']:>12,.0f} kr")
    print(f"  Now                     :  {fi['tpv_sek']:>12,.0f} kr")
    # Three threshold lines, because one number cannot carry it: the trigger
    # is wealth-based and inflation-indexed, so "the target" differs
    # depending on which year it fires in. Trigger now = the bar TPV is
    # actually racing today; at horizon = the bar required_cagr is solved
    # against.
    if fi["target_inflation"]:
        _thr_label = f"Threshold ({fi['target_base_year']} kr)"
        print(f"  {_thr_label:<24}:  {fi['target_real_sek']:>12,.0f} kr"
              f"   (indexed {fi['target_inflation']:.1%}/yr)")
        print(f"  {'Trigger now':<24}:  {fi['target_now_sek']:>12,.0f} kr")
        print(f"  {'Trigger @ horizon':<24}:  {fi['target_sek']:>12,.0f} kr")
    else:
        print(f"  Target (FI@50)          :  {fi['target_sek']:>12,.0f} kr")
    print(f"  Years remaining         :  {fi['years_remaining']:.1f}")
    print()
    print(f"  AWAR (trailing)         :  {fi['awar']:>+.1%}")
    print(f"  Required CAGR           :  {fi['required_cagr']:>+.1%}")
    print(f"  Status                  :  {pace_icon}  ({fi['awar'] - fi['required_cagr']:+.1%} margin)")
    print()
    print(f"  Projected @ AWAR        :  {fi['projected_sek']:>12,.0f} kr")
    surplus = fi["surplus_deficit"]
    label = "surplus" if surplus >= 0 else "deficit"
    print(f"  vs target               :  {surplus:>+12,.0f} kr  ({label})")

    monthly_contrib = fi["monthly_contribution_sek"]
    print()
    print(f"  {'Scenario':<14} {'CAGR':>6}  {'Projected':>14}  {'FI date':>10}"
          f"   (incl. {monthly_contrib:,.0f} kr/mo contributions)")
    print(f"  {'-'*72}")
    # FI date is solved against the trigger as it stands TODAY, grown at the
    # indexing rate alongside the portfolio -- not against the horizon-year
    # figure (that bar belongs to 2038 and would be far too high to test a
    # 2031 crossing against) and not against a frozen one (which would let a
    # path that merely beats inflation "reach" FI). Year base is today's
    # actual year, previously hardcoded to 2026.
    _today    = pd.Timestamp.today()
    _year_now = _today.year + (_today.dayofyear - 1) / 365.25
    for label, rate in [("Bear", 0.10), ("Conservative", 0.15), ("Base", 0.20),
                        ("Current AWAR", fi["awar"]), ("Bull", 0.30)]:
        proj      = portfolio.future_value_with_contributions(tpv, rate, fi["years_remaining"], monthly_contrib)
        yrs_to_fi = portfolio.years_to_reach_target(tpv, rate, monthly_contrib,
                                                    fi["target_now_sek"],
                                                    target_inflation=fi["target_inflation"])
        fi_year   = _year_now + yrs_to_fi
        fi_str    = f"~{fi_year:.0f}" if fi_year < 2100 else ">2100"
        print(f"  {label:<14} {rate:>+.0%}  {proj:>14,.0f} kr  {fi_str:>10}")
else:
    print(f"  FI@50 Pace : [unavailable — {_fi_error}]")

# ── Macro regime table ──────────────────────────────────────────────────────────

print(f"\n{'='*62}")
print("MACRO REGIME")
print(f"{'='*62}")

if reg:
    raw     = reg["raw"]
    regimes = reg["regimes"]

    ROWS = [
        ("Nominal 10Y",  "nominal_10y", f"{raw.get('nominal_10y', float('nan')):.2f}%",          "nominal_10y_regime"),
        ("Real Yield",   "ry",          f"{raw.get('ry', float('nan')):+.2f}%",                  "ry_regime"),
        ("Breakeven",    "breakeven",   f"{raw.get('breakeven', float('nan')):.2f}%",             "breakeven_regime"),
        ("HY OAS",       "hy_oas",      f"{raw.get('hy_oas', float('nan')):.0f} bps",             "hy_oas_regime"),
        ("IG Credit",    "baa10y",      f"{raw.get('baa10y', float('nan')):.2f}%",                "baa10y_regime"),
        ("Curve 10Y-3M", "t10y3m",      f"{raw.get('t10y3m', float('nan'))*100:+.0f} bps",       "t10y3m_regime"),
        ("Curve 10Y-2Y", "t10y2y",      f"{raw.get('t10y2y', float('nan'))*100:+.0f} bps",       "t10y2y_regime"),
        ("SE 10Y",       "se_10y",      f"{raw.get('se_10y', float('nan')):.2f}%",                "se_10y_regime"),
        ("USD",          "usd",         f"{raw.get('usd', float('nan')):.1f}",                    "usd_regime"),
    ]

    ry_dir = "  ^" if raw.get("ry_rising") == 1.0 else "  v"
    print(f"\n  {'Feature':<18} {'Value':>10}   {'Regime':<8}")
    print(f"  {'-'*42}")
    for label, key, val_str, regime_key in ROWS:
        regime = regimes.get(regime_key, "--")
        suffix = ry_dir if key == "ry" else ""
        print(f"  {label:<18} {val_str:>10}   {regime}{suffix}")

    hy_20d    = raw.get("hy_20d_delta")
    direction = "widening" if hy_20d and hy_20d > 5 else ("tightening" if hy_20d and hy_20d < -5 else "flat")
    print(f"\n  HY 20d delta  : {hy_20d:+.0f} bps  ({direction})")
    print(f"  Confidence    : {reg['confidence']}")
    print(f"  Data through  : {reg['date']}")
else:
    print(f"  Macro Regime : [unavailable — {_regime_error}]")

# ── Portfolio signals ───────────────────────────────────────────────────────────

print(f"\n{'='*62}")
print("PORTFOLIO SIGNALS")
print(f"{'='*62}")

# Map: (display_name, engine_ticker, momentum_feature_prefix)
# Momentum prefix matches REGIME_FEATURES keys: PPFB_mom_21d, PHAG_mom_21d, etc.
POSITION_MAP = [
    ("Gold",      "PPFB.DE", "PPFB"),
    ("Silver",    "PHAG.L",  "PHAG"),
    ("Eli Lilly", "LLY",     "LLY"),
    ("Walmart",   "WMT",     "WMT"),
    ("Cameco",    "CCJ",     "CCJ"),
    ("Vertiv",    "VRT",     "VRT"),
    ("Broadcom",  "AVGO",    "AVGO"),
]

if reg:
    regimes = reg["regimes"]

    # Core 3 + USD macro base — dynamic, uses current labels
    BASE = {k: regimes[k] for k in
            ["ry_regime", "nominal_10y_regime", "baa10y_regime", "usd_regime"]
            if k in regimes}

    base_str = "  ".join(
        f"{k.replace('_regime','')}={v}" for k, v in BASE.items()
    )
    print(f"\n  Base: {base_str}\n")
    print(f"  {'Position':<14} {'Wt':>5}  {'21d':>5} {'63d':>5}  "
          f"{'63d med':>8} {'252d med':>9} {'W252':>5} {'N':>5}  Note")
    print(f"  {'-'*70}")

    for pos_name, engine_tkr, mom_prefix in POSITION_MAP:
        # Weight from snapshot
        wt_row = snap[snap["name"].str.startswith(pos_name[:5])]
        wt     = float(wt_row["weight"].iloc[0]) if not wt_row.empty else float("nan")

        # Current momentum regime labels for this ticker
        m21_key   = f"{mom_prefix}_mom_21d_regime"
        m63_key   = f"{mom_prefix}_mom_63d_regime"
        m21_label = regimes.get(m21_key, "--")
        m63_label = regimes.get(m63_key, "--")

        # Primary: BASE + per-ticker momentum
        note = ""
        if m21_label != "--" and m63_label != "--":
            conditions = {**BASE, m21_key: m21_label, m63_key: m63_label}
        else:
            conditions = BASE.copy()
            note = "no mom data"

        result  = engine_query(conditions, [engine_tkr], forward_days=[63, 252])
        tkr_out = result["results"].get(engine_tkr, {})
        s63     = tkr_out.get("63d", {})

        # Fallback to BASE only if N < 30 at 63d
        if not s63 or s63.get("insufficient") or s63.get("n", 0) < 30:
            conditions = BASE.copy()
            result     = engine_query(conditions, [engine_tkr], forward_days=[63, 252])
            tkr_out    = result["results"].get(engine_tkr, {})
            s63        = tkr_out.get("63d", {})
            note       = "~base fallback"

        s252 = tkr_out.get("252d", {})

        def _s(s, field, fmt="+.1%"):
            if not s or s.get("insufficient"):
                return "--"
            return format(s[field], fmt)

        n_show = str(s63["n"]) if s63 and not s63.get("insufficient") else "--"
        wt_str = f"{wt:.1%}" if not math.isnan(wt) else "--"

        print(f"  {pos_name:<14} {wt_str:>5}  {m21_label:>5} {m63_label:>5}  "
              f"{_s(s63,'median'):>8} {_s(s252,'median'):>9} "
              f"{_s(s252,'win_rate','.0%'):>5} {n_show:>5}  {note}")
else:
    print(f"  Portfolio Signals : [unavailable — regime unavailable: {_regime_error}]")

# ── Tactical rules ──────────────────────────────────────────────────────────────

print(f"\n{'='*62}")
print("TACTICAL RULES")
print(f"{'='*62}")

# ── Silver GSR tactical ─────────────────────────────────────────────────────────
GSR_T1              = 83.36   # p85
GSR_T2              = 86.45   # p90
GSR_EXIT            = 62.56   # p33 cycle-complete (100% WR on 162 instances)
GSR_PEAK_WINDOW     = 60      # days for rolling peak
GSR_PEAK_FALL_PCT   = 0.05    # must fall ≥5% from peak before signal valid

try:
    import warnings
    warnings.filterwarnings("ignore")

    _gc_path = DATA_DIR / "commodities" / "GC_F.parquet"
    _si_path = DATA_DIR / "commodities" / "SI_F.parquet"

    _gc = pd.read_parquet(_gc_path)
    _gc["date"] = pd.to_datetime(_gc["date"])
    _gc = _gc.set_index("date")["close"].sort_index().dropna()

    _si = pd.read_parquet(_si_path)
    _si["date"] = pd.to_datetime(_si["date"])
    _si = _si.set_index("date")["close"].sort_index().dropna()

    _common = _gc.index.intersection(_si.index)
    _gsr    = (_gc.reindex(_common) / _si.reindex(_common)).dropna()

    _gsr_now      = float(_gsr.iloc[-1])
    _gsr_date     = _gsr.index[-1].date()
    _peak_60d     = float(_gsr.iloc[-GSR_PEAK_WINDOW:].max())
    _fall_from_pk = (_peak_60d - _gsr_now) / _peak_60d  # positive = fallen

    _fallen_enough = _fall_from_pk >= GSR_PEAK_FALL_PCT

    # Weights are READ from run_combined_system.WEIGHTS rather than written
    # out here. They were hardcoded until 2026-08-18 and had silently gone
    # stale against the 25/55/20 base -- T1 still said "AVGO -> 43%" when
    # the strategy table said 28%, and this string is what the Telegram
    # alert echoes verbatim, so a fired trigger would have instructed a
    # trade the strategy does not call for.
    from run_combined_system import WEIGHTS as _W

    def _silver_msg(state: str) -> str:
        w = _W[(False, state)]
        return (f"ADD +{w['SI_F']:.0%} silver (fund from AVGO: "
                f"AVGO -> {w['AVGO']:.0%}, Silver -> {w['SI_F']:.0%})")

    if _gsr_now >= GSR_T2 and _fallen_enough:
        _silver_signal = "T2 ACTIVE"
        _silver_action = _silver_msg("T2")
    elif _gsr_now >= GSR_T1 and _fallen_enough:
        _silver_signal = "T1 ACTIVE"
        _silver_action = _silver_msg("T1")
    elif _gsr_now < GSR_EXIT:
        _silver_signal = "EXIT"
        _silver_action = (f"SELL silver, return to base "
                          f"(AVGO back to {_W[(False, 'INACTIVE')]['AVGO']:.0%}, Silver -> 0%)")
    else:
        _silver_signal = "INACTIVE"
        _silver_action = "No action -- hold base"

    print(f"\n  Silver GSR Tactical")
    print(f"    GSR now        : {_gsr_now:.2f}  (as of {_gsr_date})")
    print(f"    60d GSR peak   : {_peak_60d:.2f}")
    print(f"    Fall from peak : {_fall_from_pk:.1%}  "
          f"({'yes' if _fallen_enough else 'no (need >=5% fall for signal)'})")
    print(f"    T1 threshold   : {GSR_T1}  |  T2: {GSR_T2}  |  Exit: {GSR_EXIT}")
    print(f"    Signal         : {_silver_signal}")
    print(f"    Action         : {_silver_action}")

except Exception as _e:
    print(f"\n  Silver GSR Tactical : [unavailable — {_e}]")

# ── AVGO 200d guard (+ crash guard, + joint-stress escalation) ───────────────
AVGO_MA = 200
LLY_MA  = 200
# Joint-stress escalation (2026-07-02): LLY's diversification vs AVGO is
# regime-dependent -- real in liquidity crashes (COVID), absent in macro/
# trade-driven selloffs (2022 rates, 2025 tariffs) where LLY fell alongside
# or worse than AVGO. When LLY independently trips the SAME validated guard
# logic used for AVGO (no new parameters) while AVGO's guard is also active,
# that's the diversification breaking down -- escalate fully into Gold.
# Validated on AVGO's own history + a TXN analog (2000-2026, incl. 2001/2008):
# monotonic improvement with more Gold, best at 100%. See
# run_joint_stress_validation.py and MEMORY.md.
# Crash guard (2026-07-02): early-activation layer on the SAME guard, not a
# separate strategy -- the 200d SMA can't react to a fast, sharp break (the
# TXN analog test showed -35.3% MaxDD even with the SMA guard active during
# the 2001 dot-com crash). If AVGO drops more than CRASH_ROC_THRESHOLD over
# CRASH_ROC_WINDOW trading days, treat the guard as active immediately.
# Re-entry unchanged -- still governed by price back above the 200d SMA.
# Validated: 20-cell parameter grid, every cell matched or beat the SMA-only
# guard on both AVGO's own history and the TXN analog (2000-2026). See
# run_combined_system.py and MEMORY.md for the full validation.
CRASH_ROC_WINDOW    = 5
CRASH_ROC_THRESHOLD = -0.10

try:
    _av_path = DATA_DIR / "equities" / "AVGO.parquet"
    _av      = pd.read_parquet(_av_path)
    _av["date"] = pd.to_datetime(_av["date"])
    _av      = _av.set_index("date")["close"].sort_index().dropna()

    _av_now   = float(_av.iloc[-1])
    _av_date  = _av.index[-1].date()
    _sma200   = float(_av.iloc[-AVGO_MA:].mean())
    _ma_above = _av_now >= _sma200
    _gap_pct  = (_av_now - _sma200) / _sma200

    _roc_now     = float(_av.iloc[-1] / _av.iloc[-(CRASH_ROC_WINDOW + 1)] - 1)
    _crash_fired = _roc_now <= CRASH_ROC_THRESHOLD

    _above = _ma_above and not _crash_fired
    _guard_active = not _above

    if _crash_fired:
        _avgo_signal = "DEFENSIVE"
        _trigger     = "CRASH"
    elif not _ma_above:
        _avgo_signal = "DEFENSIVE"
        _trigger     = "MA"
    else:
        _avgo_signal = "BASE"
        _trigger     = "none"

    # LLY-stress check (same guard logic, reused as-is) + joint-stress override
    _lly_path  = DATA_DIR / "equities" / "LLY.parquet"
    _lly       = pd.read_parquet(_lly_path)
    _lly["date"] = pd.to_datetime(_lly["date"])
    _lly       = _lly.set_index("date")["close"].sort_index().dropna()

    _lly_now    = float(_lly.iloc[-1])
    _lly_sma    = float(_lly.iloc[-LLY_MA:].mean())
    _lly_ma_ok  = _lly_now >= _lly_sma
    _lly_roc    = float(_lly.iloc[-1] / _lly.iloc[-(CRASH_ROC_WINDOW + 1)] - 1)
    _lly_stress = (not _lly_ma_ok) or (_lly_roc <= CRASH_ROC_THRESHOLD)
    _joint      = _guard_active and _lly_stress

    # Gap-down tranche reminder (2026-08-14, MEMORY.md "Gap-down tranche
    # validated"): fires only on the CRASH trigger, not a plain MA breach --
    # that's the trigger class the tranche plan is tied to. No state tracking
    # exists for whether the tranche was already spent, so this reappears on
    # every future CRASH trigger regardless; track deployment manually.
    #
    # RETIRED 2026-08-16 as a rotation rule. The guard never had a realizable
    # edge: every backtest that validated it traded on the same close that
    # generated the signal (fixed in PR #88). Corrected, it roughly halves
    # CAGR and DEEPENS max drawdown -- base 32.6%/-30.5%/Calmar 1.068 vs
    # guarded 18.4%/-42.1%/0.438, and all 12 cells of the parameter grid lose
    # to holding the base. The crash-ROC leg fired 30 times since 2009 and 26
    # of those rebounded without falling a further 10% (87% false alarm).
    #
    # The block below is kept as a DIAGNOSTIC, not an instruction, for two
    # reasons: the readings themselves (price vs 200d SMA, 5d ROC) are honest
    # and useful context, and the 5d/-10% computation is still load-bearing
    # for the gap-down tranche plan -- which rests on the gap-down forward-
    # return study, methodologically clean because it measures forward returns
    # from an event date with no execution assumption to get wrong.
    #
    # The asymmetry is the whole finding: this trigger is a usable BUY signal
    # and was never a usable SELL signal. Do not reinstate the rotation
    # without clearing the same lagged-execution bar PR #88 established.
    _avgo_action = "No action -- guard retired as a rotation rule (see PR #88); reading is diagnostic only"
    if _trigger == "CRASH":
        _avgo_action = (
            "No rotation. The 5d/-10% trigger has fired -- see the Crash Plan "
            "block below for the amount (MEMORY.md 'Crash plan')."
        )

    print(f"\n  AVGO Trend Diagnostic  [guard RETIRED as a rotation rule -- PR #88]")
    print(f"    AVGO now       : ${_av_now:.2f}  (as of {_av_date})")
    print(f"    200d SMA       : ${_sma200:.2f}  ({_gap_pct:+.1%} gap)")
    # NOTE: the two lines below are parsed by check_signal_changes.py. Keep the
    # "Signal :" label and keep the word "trigger:" appearing exactly ONCE in
    # this block -- the ROC line deliberately says "buy level", not "buy
    # trigger", because a second "trigger:" is matched first by the
    # avgo_trigger regex and silently captures the wrong value.
    print(f"    {CRASH_ROC_WINDOW}d ROC         : {_roc_now:+.1%}  (gap-down buy level: {CRASH_ROC_THRESHOLD:.0%})")
    print(f"    Signal         : {_avgo_signal}  (trigger: {_trigger})  -- informational, no rotation")
    print(f"    LLY stress     : {'ACTIVE' if _lly_stress else 'inactive'}  "
          f"(${_lly_now:.2f} vs 200d SMA ${_lly_sma:.2f}, {CRASH_ROC_WINDOW}d ROC {_lly_roc:+.1%})")
    print(f"    Joint stress   : {'ACTIVE' if _joint else 'inactive'}  "
          f"-- retired alongside the guard, shown for continuity only")
    print(f"    Action         : {_avgo_action}")

except Exception as _e:
    print(f"\n  AVGO Trend Diagnostic : [unavailable — {_e}]")

# ── AVGO volatility-targeted weight (2026-08-17, RETIRED 2026-08-18) ─────────
# DIAGNOSTIC ONLY -- nothing routes against this. Briefly drove NEXT
# CONTRIBUTION and the Rebalance Check (2026-08-17 to 2026-08-18) before the
# backtest that justified it failed to replicate: a self-checked rebuild found
# it loses to the static base in every sub-period and in 0/30 parameter-grid
# cells, while making stress-window drawdown worse. Kept displayed on the same
# basis as the retired AVGO Trend Diagnostic above -- visible, not acted on.
# See vol_target.py's header and MEMORY.md.
try:
    from vol_target import compute_vol_target_weights

    _vt_prices = pd.read_parquet(DATA_DIR / "equities" / "AVGO.parquet")
    _vt_prices["date"] = pd.to_datetime(_vt_prices["date"])
    _vt_prices = _vt_prices.set_index("date")["close"].sort_index().dropna()

    _vt = compute_vol_target_weights(_vt_prices)
    _vt_w = _vt["weights"]

    print(f"\n  AVGO Volatility-Targeted Weight  [RETIRED 2026-08-18 -- diagnostic only]")
    print(f"    Trailing {21}d vol : {_vt['trailing_vol']:.1%} (annualized)")
    print(f"    Long-run avg vol : {_vt['long_run_vol']:.1%} (annualized)")
    print(f"    Scalar           : {_vt['scalar']:.2f}x  (clipped to [0.30x, 1.30x])")
    print(f"    Would-be weights : Gold {_vt_w['GC_F']:.1%}  AVGO {_vt_w['AVGO']:.1%}  LLY {_vt_w['LLY']:.1%}")
    print(f"    NOT ACTED ON     : routing + rebalance use the static base (see MEMORY.md)")

except Exception as _e:
    print(f"\n  AVGO Volatility-Targeted Weight : [unavailable — {_e}]")
    _vt = None

# ── AVGO earnings checkpoint (manual — guard is price-lagging, this is not) ─────
# Fixed 2026-07-06: yfinance's raw trailingEps (GAAP) vs forwardEps (non-GAAP
# consensus) mixes conventions -- for AVGO specifically, VMware-acquisition
# amortization depresses the GAAP side, which inflated the ratio to 3.22x.
# Normalized (non-GAAP TTM actual vs non-GAAP +1yr estimate, both from
# earnings_history/eps_trend), the real ratio is ~2.39x. The original
# "outlier" framing against 1.17-1.41x (AAPL/TDG/ANET) was itself a
# peer-selection artifact -- against real AI/semi peers, AVGO is mid-pack,
# not an outlier. See eps_ratio.py and run_peer_valuation.py.
try:
    import datetime
    import yfinance as yf
    from earnings_reminder import earnings_reminder_state
    from earnings_trajectory import beat_streak, guidance_direction
    from eps_growth_regime import ttm_series, yoy_growth_series
    from eps_ratio import normalized_eps_ratio
    from sec_edgar import fetch_revenue_facts, reconstruct_quarterly_facts

    AVGO_CIK = "0001730168"

    _today_utc = datetime.datetime.now(datetime.timezone.utc).date()

    _av_tk       = yf.Ticker("AVGO")
    _av_info     = _av_tk.info
    _av_hist     = _av_tk.earnings_history
    _av_trend    = _av_tk.eps_trend
    _av_ttm      = _av_hist["epsActual"].tolist() if _av_hist is not None and not _av_hist.empty else []
    _av_fwd_1y   = (_av_trend.loc["+1y", "current"]
                    if _av_trend is not None and "+1y" in _av_trend.index else None)
    _eps_ratio   = normalized_eps_ratio(_av_ttm, _av_fwd_1y)
    _next_ts     = _av_info.get("earningsTimestampStart")
    _next_date   = (datetime.datetime.fromtimestamp(_next_ts, datetime.timezone.utc).date()
                    if _next_ts else None)
    _reminder    = earnings_reminder_state(_next_date, _today_utc)

    # Automatable half of the earnings-day checklist. The other half (actual
    # AI revenue vs. the $56B/$100B guided pace, Anthropic/OpenAI contract
    # commentary) isn't -- no API exposes segment revenue or call transcripts,
    # so that stays a manual read of the release (see earnings_verdict.py).
    _av_streak    = (beat_streak(list(zip(_av_hist["epsActual"], _av_hist["epsEstimate"])))
                      if _av_hist is not None and not _av_hist.empty else None)
    _av_fwd_90d   = (_av_trend.loc["+1y", "90daysAgo"]
                      if _av_trend is not None and "+1y" in _av_trend.index else None)
    _av_guidance  = (guidance_direction(_av_fwd_1y, _av_fwd_90d)
                      if _av_fwd_1y is not None and _av_fwd_90d is not None else "unknown")
    _av_latest_q  = (str(_av_hist.index[-1].date()) if _av_hist is not None and not _av_hist.empty else "n/a")

    # Total-company revenue (NOT the AI-specific segment -- confirmed not
    # available anywhere structured). Actual via SEC EDGAR, TTM YoY growth
    # via the same machinery the research study used. No "revising up/down"
    # trend shown for revenue -- yfinance's revenue_estimate has no
    # historical revision snapshot (unlike eps_trend's 7/30/60/90-day
    # columns), confirmed by checking, not assumed.
    _av_rev_quarters = reconstruct_quarterly_facts(fetch_revenue_facts(AVGO_CIK))
    _av_rev_latest    = next(iter(_av_rev_quarters.values()), None)
    _av_rev_growth_series = yoy_growth_series(ttm_series(_av_rev_quarters))
    _av_rev_growth    = (_av_rev_growth_series[max(_av_rev_growth_series)]
                          if _av_rev_growth_series else None)
    _av_rev_table     = _av_tk.revenue_estimate
    # "0q" is yfinance's label for the upcoming (not-yet-reported) quarter --
    # confirmed against the actual next-earnings date, not assumed. "+1q"
    # would be the quarter AFTER that, one too many periods ahead.
    _av_rev_next_q    = (_av_rev_table.loc["0q", "avg"]
                          if _av_rev_table is not None and "0q" in _av_rev_table.index else None)
    _av_rev_next_g    = (_av_rev_table.loc["0q", "growth"]
                          if _av_rev_table is not None and "0q" in _av_rev_table.index else None)

    # Latest reported quarter's actual EPS vs. what it beat/missed --
    # distinct from TTM EPS above (a trailing sum, not a single print).
    # This is "the actual earnings" in the literal sense: what got
    # reported, against what was expected, for the most recent quarter.
    _av_q_actual   = _av_hist["epsActual"].iloc[-1] if _av_hist is not None and not _av_hist.empty else None
    _av_q_est      = _av_hist["epsEstimate"].iloc[-1] if _av_hist is not None and not _av_hist.empty else None
    _av_q_surprise = _av_hist["surprisePercent"].iloc[-1] if _av_hist is not None and not _av_hist.empty else None

    print(f"\n  AVGO Earnings Checkpoint")
    if _av_q_actual is not None and _av_q_est is not None:
        _surprise_str = f"  ({_av_q_surprise:+.1%} surprise)" if _av_q_surprise is not None else ""
        print(f"    Latest qtr EPS (actual vs est.): ${_av_q_actual:.2f} vs ${_av_q_est:.2f}{_surprise_str}")
    else:
        print(f"    Latest qtr EPS (actual vs est.): n/a")
    print(f"    TTM EPS (non-GAAP actual)  : ${sum(_av_ttm):.2f}" if _av_ttm else "    TTM EPS (non-GAAP actual)  : n/a")
    print(f"    Forward EPS (+1yr est.)    : ${_av_fwd_1y:.2f}" if _av_fwd_1y else "    Forward EPS (+1yr est.)    : n/a")
    if _eps_ratio:
        print(f"    Fwd/Trail ratio (normalized): {_eps_ratio:.2f}x  (mid-pack vs. real AI/semi "
              f"peers; corrected 2026-07-06 from a GAAP/non-GAAP mismatched 3.22x)")
    if _av_rev_latest:
        _av_rev_growth_str = f"  (TTM YoY: {_av_rev_growth:+.1%})" if _av_rev_growth is not None else ""
        print(f"    Revenue (latest qtr, actual): ${_av_rev_latest/1e9:.2f}B{_av_rev_growth_str}")
    else:
        print(f"    Revenue (latest qtr, actual): n/a")
    print(f"    Next-qtr revenue consensus : ${_av_rev_next_q/1e9:.2f}B (implied YoY {_av_rev_next_g:+.1%})"
          if _av_rev_next_q is not None and _av_rev_next_g is not None else "    Next-qtr revenue consensus : n/a")
    print(f"    Next earnings  : {_next_date}" if _next_date else "    Next earnings  : n/a")
    print(f"    Reminder       : {_reminder}")
    print(f"    Latest quarter : {_av_latest_q}")
    print(f"    Beat streak    : {_av_streak}" if _av_streak is not None else "    Beat streak    : n/a")
    print(f"    Guidance trend : {_av_guidance}  (+1yr estimate vs. 90 days ago)")

    from earnings_verdict import format_verdict_line
    _av_verdict_line = format_verdict_line("AVGO")
    if _av_verdict_line:
        print(f"    Last verdict   : {_av_verdict_line}")

except Exception as _e:
    print(f"\n  AVGO Earnings Checkpoint : [unavailable — {_e}]")

# ── LLY earnings checkpoint (mirrors AVGO's, same normalized method) ────────
try:
    import datetime
    import yfinance as yf
    from earnings_reminder import earnings_reminder_state
    from earnings_trajectory import beat_streak, guidance_direction
    from eps_growth_regime import ttm_series, yoy_growth_series
    from eps_ratio import normalized_eps_ratio
    from sec_edgar import fetch_revenue_facts, reconstruct_quarterly_facts

    LLY_CIK = "0000059478"

    _today_utc = datetime.datetime.now(datetime.timezone.utc).date()

    _lly_tk      = yf.Ticker("LLY")
    _lly_info    = _lly_tk.info
    _lly_hist    = _lly_tk.earnings_history
    _lly_trend   = _lly_tk.eps_trend
    _lly_ttm     = _lly_hist["epsActual"].tolist() if _lly_hist is not None and not _lly_hist.empty else []
    _lly_fwd_1y  = (_lly_trend.loc["+1y", "current"]
                    if _lly_trend is not None and "+1y" in _lly_trend.index else None)
    _lly_ratio   = normalized_eps_ratio(_lly_ttm, _lly_fwd_1y)
    _lly_next_ts   = _lly_info.get("earningsTimestampStart")
    _lly_next_date = (datetime.datetime.fromtimestamp(_lly_next_ts, datetime.timezone.utc).date()
                      if _lly_next_ts else None)
    _lly_reminder  = earnings_reminder_state(_lly_next_date, _today_utc)

    _lly_streak   = (beat_streak(list(zip(_lly_hist["epsActual"], _lly_hist["epsEstimate"])))
                      if _lly_hist is not None and not _lly_hist.empty else None)
    _lly_fwd_90d  = (_lly_trend.loc["+1y", "90daysAgo"]
                      if _lly_trend is not None and "+1y" in _lly_trend.index else None)
    _lly_guidance = (guidance_direction(_lly_fwd_1y, _lly_fwd_90d)
                      if _lly_fwd_1y is not None and _lly_fwd_90d is not None else "unknown")
    _lly_latest_q = (str(_lly_hist.index[-1].date()) if _lly_hist is not None and not _lly_hist.empty else "n/a")

    _lly_rev_quarters = reconstruct_quarterly_facts(fetch_revenue_facts(LLY_CIK))
    _lly_rev_latest    = next(iter(_lly_rev_quarters.values()), None)
    _lly_rev_growth_series = yoy_growth_series(ttm_series(_lly_rev_quarters))
    _lly_rev_growth    = (_lly_rev_growth_series[max(_lly_rev_growth_series)]
                           if _lly_rev_growth_series else None)
    _lly_rev_table     = _lly_tk.revenue_estimate
    # "0q" is yfinance's label for the upcoming (not-yet-reported) quarter --
    # see the AVGO block above for the same confirmed convention.
    _lly_rev_next_q    = (_lly_rev_table.loc["0q", "avg"]
                           if _lly_rev_table is not None and "0q" in _lly_rev_table.index else None)
    _lly_rev_next_g    = (_lly_rev_table.loc["0q", "growth"]
                           if _lly_rev_table is not None and "0q" in _lly_rev_table.index else None)

    _lly_q_actual   = _lly_hist["epsActual"].iloc[-1] if _lly_hist is not None and not _lly_hist.empty else None
    _lly_q_est      = _lly_hist["epsEstimate"].iloc[-1] if _lly_hist is not None and not _lly_hist.empty else None
    _lly_q_surprise = _lly_hist["surprisePercent"].iloc[-1] if _lly_hist is not None and not _lly_hist.empty else None

    print(f"\n  LLY Earnings Checkpoint")
    if _lly_q_actual is not None and _lly_q_est is not None:
        _lly_surprise_str = f"  ({_lly_q_surprise:+.1%} surprise)" if _lly_q_surprise is not None else ""
        print(f"    Latest qtr EPS (actual vs est.): ${_lly_q_actual:.2f} vs ${_lly_q_est:.2f}{_lly_surprise_str}")
    else:
        print(f"    Latest qtr EPS (actual vs est.): n/a")
    print(f"    TTM EPS (non-GAAP actual)  : ${sum(_lly_ttm):.2f}" if _lly_ttm else "    TTM EPS (non-GAAP actual)  : n/a")
    print(f"    Forward EPS (+1yr est.)    : ${_lly_fwd_1y:.2f}" if _lly_fwd_1y else "    Forward EPS (+1yr est.)    : n/a")
    if _lly_ratio:
        print(f"    Fwd/Trail ratio (normalized): {_lly_ratio:.2f}x  (baseline established 2026-07-06)")
    if _lly_rev_latest:
        _lly_rev_growth_str = f"  (TTM YoY: {_lly_rev_growth:+.1%})" if _lly_rev_growth is not None else ""
        print(f"    Revenue (latest qtr, actual): ${_lly_rev_latest/1e9:.2f}B{_lly_rev_growth_str}")
    else:
        print(f"    Revenue (latest qtr, actual): n/a")
    print(f"    Next-qtr revenue consensus : ${_lly_rev_next_q/1e9:.2f}B (implied YoY {_lly_rev_next_g:+.1%})"
          if _lly_rev_next_q is not None and _lly_rev_next_g is not None else "    Next-qtr revenue consensus : n/a")
    print(f"    Next earnings  : {_lly_next_date}" if _lly_next_date else "    Next earnings  : n/a")
    print(f"    Reminder       : {_lly_reminder}")
    print(f"    Latest quarter : {_lly_latest_q}")
    print(f"    Beat streak    : {_lly_streak}" if _lly_streak is not None else "    Beat streak    : n/a")
    print(f"    Guidance trend : {_lly_guidance}  (+1yr estimate vs. 90 days ago)")

    from earnings_verdict import format_verdict_line
    _lly_verdict_line = format_verdict_line("LLY")
    if _lly_verdict_line:
        print(f"    Last verdict   : {_lly_verdict_line}")

except Exception as _e:
    print(f"\n  LLY Earnings Checkpoint : [unavailable — {_e}]")

# ── Sightline (hold-or-cut on each thesis holding's disclosed observable) ──
# Readings come from the earnings 8-K on EDGAR when the phrasing parses
# (sightline_reader.py) and from record_sightline.py when it doesn't;
# the state is re-derived from them either way. Deliberately no link to
# the rebalance / contribution blocks below -- Sightline never resizes.
try:
    from sightline import format_dashboard_lines
    from sightline_reader import PARSERS as _SL_PARSERS, auto_read, format_auto_line
    _auto_lines = {}
    for _tkr in _SL_PARSERS:
        try:
            _auto_lines[_tkr] = format_auto_line(auto_read(_tkr))
        except Exception as _e:
            _auto_lines[_tkr] = f"fetch_failed -- {str(_e)[:60]}"
    print()
    print("\n".join(format_dashboard_lines(auto_lines=_auto_lines)))
except Exception as _e:
    print(f"\n  Sightline : [unavailable — {_e}]")

# ── Opportunistic sleeve (war-chest tactical layer, separate from base) ─────
try:
    import run_entry_screen
    run_entry_screen.sleeve_daily_summary()
except Exception as _e:
    print(f"\n  Opportunistic Sleeve : [unavailable — {_e}]")

# ── Crypto trend sleeve (replaced the opportunistic sleeve 2026-09-04) ────
try:
    import run_crypto_trend
    run_crypto_trend.crypto_trend_daily_summary()
except Exception as _e:
    print(f"\n  Crypto Trend Sleeve : [unavailable — {_e}]")

# ── Next contribution (where should the next kr go) ──────────────────────────
# Answers "where does new/monthly capital go today", not "should we hold what
# we already own" (that's the guard above). Gold/AVGO/LLY only -- Silver is
# excluded by design, it has its own GSR trigger and its own funding
# mechanism, not new contributions (see MEMORY.md backlog).
try:
    from next_contribution import next_contribution_target

    # ── Targets and denominator (reworked 2026-10-09) ────────────────────
    #
    # Was: run_combined_system.WEIGHTS[(False, silver)] -- the legacy 3-asset
    # base of Gold 25 / AVGO 40 / LLY 35, measured against INVESTED Reactor
    # Core share positions only. After the 2026-09-27 restructure that base is
    # not what the portfolio runs: the live target is per-asset across the
    # whole Reactor Core account (AVGO 20 / LLY 20 / Gold 20 / Index 25 /
    # Cash 10 / BTC 2.5 / ETH 2.5). Consequences of the old reading, all live
    # until today: the index leg and cash were invisible to routing, the other
    # three were scored against a denominator that excluded both, and the
    # printed answer was a gap against a retired base.
    #
    # Targets are now READ from config/portfolio.toml's per-asset
    # target_weight -- the same field sync_sheet.py maintains -- so they
    # cannot drift from the configured portfolio. Nothing is restated here.
    #
    # The denominator is the set of positions that HAVE a target. That is
    # self-maintaining: add a target to a position and it joins both the
    # numerator and the denominator. Spiltan (target 0, sits outside the
    # Reactor Core account by the operator's instruction) and War Chest
    # (target 0) are excluded by construction rather than by name.
    _pf_cfg = portfolio._load_portfolio_config()
    _targets_cfg = {
        p["name"]: float(p.get("target_weight") or 0.0)
        for p in _pf_cfg["positions"]
        if float(p.get("target_weight") or 0.0) > 0.0
    }

    # ── Recession mode (operator decision 2026-11-15) ────────────────────
    # Growth-Trend at the last completed month end; while ON the configured
    # shift moves from LF Global Index to cash (recession_mode.py). Every
    # block below (routing, band, cash) reads the shifted targets; the crash
    # plan keeps the BASE cash target so the buffer is not its to spend.
    import recession_mode as _rm
    from asset_universe.store import reader as _rreader
    _rm_cfg = _pf_cfg.get("recession_mode", {})
    _base_targets = dict(_targets_cfg)
    try:
        _rm_spx = _rreader.load(_rreader.ticker_path(DATA_DIR, "equities", "SPY"))["close"]
        _rm_un = _rreader.load(_rreader.ticker_path(DATA_DIR, "macro", "UNRATE"))["value"]
        _rm_state = _rm.recession_state(_rm_spx, _rm_un, pd.Timestamp.today())
    except Exception as _rm_e:
        _rm_state = {"state": _rm.NO_DATA, "error": str(_rm_e)}
    _targets_cfg = _rm.apply_targets(_targets_cfg, _rm_cfg, _rm_state["state"])

    def _valued(name):
        row = snap[snap["name"] == name]
        if row.empty:
            return 0.0
        v = row["value_sek"].iloc[0]
        return 0.0 if pd.isna(v) else float(v)

    _target_denom = sum(_valued(n) for n in _targets_cfg)
    if _target_denom <= 0:
        raise ValueError("no valued positions carry a target_weight")

    _target_weights  = dict(_targets_cfg)
    _current_weights = {n: _valued(n) / _target_denom for n in _targets_cfg}

    # Contributions do not fund these. Silver has its own GSR trigger; the
    # crypto legs are sized by the MA ensemble on a full-leg size derived
    # from target_weight (run_crypto_trend.sleeve_capital), so pushing new
    # money in would fight that mechanism. Both
    # still appear in the detail with their real gap -- excluded, not hidden.
    _no_contrib = {"Silver", "Virtune Bitcoin", "Virtune Staked ETH"}
    _next_allowed = {n: n not in _no_contrib for n in _targets_cfg}

    # Cash figures, still reported separately from drift: deploying idle cash
    # and correcting drift are different actions (see the 2026-08-19 bug where
    # cash in the drift denominator fired the band alert on the cash balance).
    # Cash now has its OWN 10% target, so only the part ABOVE that target is
    # deployable -- the old block treated the entire balance as deployable and
    # would have routed the whole sleeve into AVGO.
    _cash_name   = "Reactor Core Cash"
    _rc_cash     = _valued(_cash_name)
    _cash_target = _targets_cfg.get(_cash_name, 0.0)
    _cash_excess = max(0.0, _rc_cash - _cash_target * _target_denom)

    _next_ticker, _next_detail = next_contribution_target(_current_weights, _target_weights, _next_allowed)
    _next_name = _next_ticker
    _next_row  = _next_detail[_next_ticker]

    print(f"\n{'='*62}")
    print("NEXT CONTRIBUTION")
    # Repeated here, not just in the top banner: this section is ~700 lines
    # down and is the part that gets acted on, often read on its own.
    if not _fresh:
        print(f"  [STALE DATA -- prices are from {_latest_bar}, not {_required_since}]")
    print(f"{'='*62}")
    print(f"\n  Next kr        -> {_next_name}")
    print(f"    Current wt (of Reactor Core) : {_next_row['current']:.1%}")
    print(f"    Target wt (config)           : {_next_row['target']:.1%}")
    print(f"    Gap                          : {_next_row['gap']:+.1%}")
    print(f"    Gate                         : {'OPEN' if _next_row['allowed'] else 'CLOSED (fallback)'}")
    print(f"    Note: not funded by contributions -- "
           f"{', '.join(sorted(n for n in _no_contrib if n in _targets_cfg))}")
    print(f"    Denominator: {_target_denom:,.0f} kr "
           f"({len(_targets_cfg)} positions carrying a target)")
    if _rm_cfg.get("enabled", False):
        print()
        print("\n".join(_rm.format_recession_lines(
            _rm_state, _rm_cfg, _valued(_rm_cfg["source"]), _valued(_rm_cfg["sink"]),
            _target_denom, _base_targets)))

except Exception as _e:
    print(f"\n  Next Contribution : [unavailable — {_e}]")

# ── AVGO Rebalance Check (2026-08-17) ─────────────────────────────────────────
# Distinct from NEXT CONTRIBUTION above, which only routes NEW money. This
# checks whether capital you ALREADY HOLD has drifted more than REBAL_BAND
# from the STATIC base weights -- reuses the SAME _current_weights /
# _target_weights computed above, so this can never disagree with routing.
# (Both switched off vol-targeting on 2026-08-18 by that shared variable --
# see the NEXT CONTRIBUTION block above for why.)
# Own try/except: a failure here must never be mislabeled as a NEXT
# CONTRIBUTION failure (that section already succeeded by the time this
# runs) or silently swallowed by its except block.
# Band widened 5% -> 10% on 2026-08-18, re-derived against the static base
# under realistic weight drift -- full table and the reason 10% was chosen
# over the marginally-better-testing 15% are in vol_target.py's REBAL_BAND
# comment and MEMORY.md.
try:
    from vol_target import REBAL_BAND, REBAL_BAND_REL, rebalance_instructions

    # Prices by config name, matching the keys the weights use. A position
    # with no price (cash) gets 0.0, which rebalance_instructions already
    # handles by reporting the gap in kr and suppressing the share count --
    # never a wrong share figure.
    def _px(name):
        row = snap[snap["name"] == name]
        if row.empty:
            return 0.0
        v = row["price_sek"].iloc[0]
        return 0.0 if pd.isna(v) else float(v)

    _rebal_prices = {n: _px(n) for n in _target_weights}

    # Sized off the SAME denominator the weights use. Previously this passed
    # invested-Reactor-Core capital against invested-only weights; both have
    # moved to the account-wide target base, so the two must move together or
    # every gap_kr is scaled wrong.
    # Per-position ceilings ([[positions]].max_weight) -- Broadcom 25% since
    # 2026-11-22: trimmed back to target whenever it exceeds the cap.
    _caps = {p["name"]: float(p["max_weight"]) for p in _pf_cfg["positions"] if p.get("max_weight")}
    _rebal = rebalance_instructions(_current_weights, _target_weights,
                                     _rebal_prices, _target_denom, caps=_caps,
                                     rel_band=REBAL_BAND_REL)

    # Band printed in the units it actually USES. Since 2026-12-17 the line is
    # a fraction of each target (vol_target.REBAL_BAND_REL, the open question
    # left here on 2026-09-27: a constant 10pp absolute band had become twice
    # as loose against halved per-asset targets). Cash keeps the absolute
    # REBAL_BAND. Printing 10pp here for a relative rule would misstate it.
    print(f"\n  Rebalance Check  [existing capital, band: "
          f"+-{REBAL_BAND_REL:.0%} of each target; cash {REBAL_BAND * 100:.0f}pp absolute]")
    for _tkr in sorted(_target_weights):
        _r = _rebal[_tkr]
        _detail = (f" -- ~{_r['shares']} shares (~{abs(_r['gap_kr']):,.0f} kr)"
                    if _r["out_of_band"] and _r["shares"] else
                    f" -- ~{abs(_r['gap_kr']):,.0f} kr"
                    if _r["out_of_band"] else "")
        # "<name> status: X" keeps an unambiguous delimiter for
        # check_signal_changes.py. Column-aligning the name instead left only
        # a single space before the status for a 20-char name, which is not
        # something a parser should have to guess at.
        print(f"    {_tkr} status: {_r['action']}  "
              f"({_r['current']:.1%} actual vs {_r['target']:.1%} target, "
              f"gap {_r['gap']:+.1%}){_detail}")

    # Separate line, deliberately not folded into the band check above: idle
    # cash is a permanent drag on a max-growth accumulation portfolio and is
    # deployable whether or not any leg has drifted out of band. Routed to
    # the most underweight leg, which is the same answer NEXT CONTRIBUTION
    # gives for new money -- same question, capital already on hand.
    print(f"\n  Reactor Core Cash")
    print(f"    Balance        : {_rc_cash:,.0f} kr  "
          f"({_rc_cash / _target_denom:.1%} vs {_cash_target:.0%} target)")
    if _cash_excess > 0:
        _cash_px = _rebal_prices.get(_next_ticker) or 0.0
        _cash_sh = int(_cash_excess // _cash_px) if _cash_px > 0 else 0
        _sh = f" (~{_cash_sh} shares at {_cash_px:,.0f} kr)" if _cash_sh else ""
        print(f"    Above target   : {_cash_excess:,.0f} kr")
        print(f"    Action         : deploy -> {_next_name}{_sh}")
    else:
        # Cash is a TARGETED position now, not a residual. Below target it is
        # the dip sleeve waiting to be refilled, and deploying it is the one
        # thing that must not be suggested -- the 5d-ROC trigger is what
        # spends it (MEMORY.md, cash-tranche laddering 2026-10-02).
        print(f"    Shortfall      : {_cash_target * _target_denom - _rc_cash:,.0f} kr below target")
        if _rm_state.get("state") == _rm.ON:
            print(f"    Action         : fill from {_rm_cfg['source']} -- recession mode is ON "
                  f"(see the Recession Mode block).")
        else:
            print(f"    Action         : none -- hold. This is the dip sleeve; "
                  f"the AVGO/LLY 5d-ROC trigger spends it, not a contribution.")

except Exception as _e:
    print(f"\n  AVGO Rebalance Check : [unavailable — {_e}]")

# ── Crash plan (2026-11-04) ──────────────────────────────────────────────────
# The cash reserve's deployment rule, computed: which holding fired its
# 5d/-10% trigger and how many kr to buy. Replaces the old AVGO-only
# gap-down reminder, whose "50k into AVGO" text had gone stale. Sized off
# the same denominator and cash figure as the blocks above.
try:
    import crash_plan
    from asset_universe.store import reader as _reader

    def _closes(cat, tkr):
        _s = _reader.load(_reader.ticker_path(DATA_DIR, cat, tkr))["close"].dropna()
        _s = _s[~_s.index.duplicated(keep="last")]
        return _s[_s.index.dayofweek < 5]

    _crash_state = crash_plan.load_state()
    _crash_rows = []
    for _name, (_cat, _tkr, _cap) in crash_plan.HOLDINGS.items():
        try:
            _s = _closes(_cat, _tkr)
        except Exception:
            _s = pd.Series(dtype=float)
        _c = [float(x) for x in _s.tolist()]
        _p = _crash_state["pending"].get(_name)
        # Sessions since an open tranche's first half: what the 21-session
        # second-half rule counts.
        _since = int((_s.index > pd.Timestamp(_p["date"])).sum()) if _p else None
        _crash_rows.append({"name": _name, "roc": crash_plan.roc(_c),
                            "close": _c[-1] if _c else None, "value": _valued(_name),
                            "since": _since})
    print()
    # BASE target, not the recession-shifted one: the recession buffer is
    # not the crash plan's to spend (MEMORY.md 2026-11-15).
    _cash_target_kr = _base_targets.get(_cash_name, _cash_target) * _target_denom
    print("\n".join(crash_plan.format_lines(
        crash_plan.plan(_crash_rows, _rc_cash, _target_denom, _cash_target_kr,
                        _crash_state["used"], _crash_state["pending"],
                        paused=_crash_state.get("paused")),
        _rc_cash, _cash_target_kr)))
except Exception as _e:
    print(f"\n  Crash Plan : [unavailable — {_e}]")

# ── Market Watch (2026-11-15) ────────────────────────────────────────────────
# Early-warning gauges, awareness only (recession_mode.py). Each series is
# loaded on its own so one missing file shows as NO_DATA on its row only.
try:
    import recession_mode as _rm
    from asset_universe.store import reader as _wreader

    def _series(cat, tkr, col):
        try:
            return _wreader.load(_wreader.ticker_path(DATA_DIR, cat, tkr))[col]
        except Exception:
            return None

    print()
    print("\n".join(_rm.format_watch_lines(_rm.watch_rows(
        spx=_series("equities", "SPY", "close"),
        sahm=_series("macro", "SAHMREALTIME", "value"),
        claims=_series("macro", "ICSA", "value"),
        curve=_series("macro", "T10Y3M", "value"),
        vix=_series("volatility", "^VIX", "close"),
        vix3m=_series("volatility", "^VIX3M", "close"),
        oil=_series("commodities", "CL=F", "close")))))
except Exception as _e:
    print(f"\n  Market Watch : [unavailable — {_e}]")

# ── Live tracking (2026-12-02) ───────────────────────────────────────────────
# Structure C model vs LF Global Index since adoption (live_tracking.py).
# BASE targets (pre recession shift) and the live band/caps; SEK closes from
# the same store the rest of the dashboard reads.
try:
    import live_tracking as _lt
    from vol_target import REBAL_BAND as _lt_band, REBAL_BAND_REL as _lt_rel
    from asset_universe.store import reader as _lreader

    def _sek(pos):
        s = _lreader.load(_lreader.ticker_path(DATA_DIR, pos["category"], pos["ticker"]))["close"].dropna()
        s = s[~s.index.duplicated(keep="last")]
        if pos["currency"] in ("USD", "EUR"):
            fx = _lreader.load(_lreader.ticker_path(DATA_DIR, "fx", f"{pos['currency']}SEK=X"))["close"].dropna()
            fx = fx[~fx.index.duplicated(keep="last")]
            s = (s * fx.reindex(s.index.union(fx.index)).ffill().reindex(s.index)).dropna()
        return s

    _lt_pos = {p["name"]: p for p in _pf_cfg["positions"]}
    _lt_px, _lt_last = {}, {}
    for _n in _base_targets:
        _p = _lt.PROXY if _n == _lt.PROXIED_LEG else _lt_pos[_n]
        if _p.get("ticker") and _p.get("category"):
            _lt_px[_n] = _sek(_p)
            _lt_last[_n] = _lt_px[_n].index[-1]
    _lt_bench = _sek(_lt.PROXY)
    _lt_last[_lt.BENCH] = _lt_bench.index[-1]
    _lt_frame = pd.DataFrame(_lt_px)
    _lt_nav, _lt_n = _lt.model_nav(_lt_frame, _base_targets, _lt_band,
                                   {p["name"]: float(p["max_weight"]) for p in _pf_cfg["positions"]
                                    if p.get("max_weight")}, rel_band=_lt_rel)
    # Variant: LF Global Index sold, its weight spread pro rata over the other
    # priced legs (cash unchanged). Tracked alongside the model vs URTH.
    _lt_caps = {p["name"]: float(p["max_weight"]) for p in _pf_cfg["positions"] if p.get("max_weight")}
    try:
        _lt_t2 = _lt.exclude_leg(_base_targets, _lt.PROXIED_LEG, set(_lt_frame.columns), _lt.spread_caps(_lt_caps))
        _lt_nav2, _lt_n2 = _lt.model_nav(_lt_frame.drop(columns=[_lt.PROXIED_LEG]), _lt_t2, _lt_band, _lt_caps, rel_band=_lt_rel)
    except Exception as _lt_x:
        _lt_nav2, _lt_n2 = None, 0
        print(f"    Excl. LF       : [unavailable — {_lt_x}]")
    # Scenario M2: keep part of LF, add Saab (targets in live_tracking.M2_TARGETS).
    try:
        _lt_frame_m2 = _lt_frame.assign(Saab=_sek(_lt.SAAB_POS))
        _lt_nav3, _lt_n3 = _lt.model_nav(_lt_frame_m2, _lt.M2_TARGETS, _lt_band, _lt_caps, rel_band=_lt_rel)
    except Exception as _lt_x3:
        _lt_nav3, _lt_n3 = None, 0
        print(f"    RC M2          : [unavailable — {_lt_x3}]")
    # M2 with the Saab slot held by each AI-application candidate (live_tracking.SLOT_MODELS).
    _lt_slot = {}
    for _lt_k, (_lt_leg, _lt_pos_s) in _lt.SLOT_MODELS.items():
        try:
            _lt_slot[_lt_k] = _lt.model_nav(_lt_frame.assign(**{_lt_leg: _sek(_lt_pos_s)}),
                                            _lt.m2_slot_targets(_lt_leg), _lt_band, _lt_caps,
                                            rel_band=_lt_rel)
        except Exception as _lt_xs:
            print(f"    RC M2+{_lt_leg:<10}: [unavailable — {_lt_xs}]")
    # Same, with LF sold too (live_tracking.EXLF_SLOT_MODELS): LF's points spread pro rata.
    for _lt_k, _lt_src in _lt.EXLF_SLOT_MODELS.items():
        try:
            _lt_leg, _lt_pos_s = _lt.SLOT_MODELS[_lt_src]
            _lt_slot[_lt_k] = _lt.model_nav(
                _lt_frame.drop(columns=[_lt.PROXIED_LEG]).assign(**{_lt_leg: _sek(_lt_pos_s)}),
                _lt.m2_slot_exlf_targets(_lt_leg, _lt_caps), _lt_band, _lt_caps, rel_band=_lt_rel)
        except Exception as _lt_xe:
            print(f"    RC M2+{_lt.SLOT_MODELS[_lt_src][0]} excl. LF: [unavailable: {_lt_xe}]")
    # Log tonight's holdings, then read the whole log back for the actual
    # account return (its own try: a history problem must not hide the model).
    try:
        # Dated by the newest price bar, not the clock: the overnight run
        # carries the previous session's closes (same dates as the model).
        _lt.record_snapshot(snap.to_dict("records"), max(_lt_last.values()))
        _lt_acct = _lt.account_line(pd.read_csv(_lt.HISTORY))
    except Exception as _lt_e:
        _lt_acct = f"    Your account   : [unavailable — {_lt_e}]"
    print()
    print("\n".join(_lt.format_lines(_lt_nav, _lt_bench, _lt_last, _lt_n, account=_lt_acct)))
    if _lt_nav2 is not None and len(_lt_nav2) > 1:
        print(f"    RC excl. LF    : {_lt._ret(_lt_nav2):+.1%}  (max drawdown {_lt._mdd(_lt_nav2):.1%}, "
              f"rebalances {_lt_n2}; LF spread pro rata, cash unchanged)")
    if _lt_nav3 is not None and len(_lt_nav3) > 1:
        print(f"    RC M2          : {_lt._ret(_lt_nav3):+.1%}  (max drawdown {_lt._mdd(_lt_nav3):.1%}, "
              f"rebalances {_lt_n3}; LF 15, Saab 8, AVGO 22, LLY 25, Visa 10, Gold 10, cash 10)")
    for _lt_k, (_lt_leg, _) in _lt.SLOT_MODELS.items():
        if _lt_k in _lt_slot and len(_lt_slot[_lt_k][0]) > 1:
            _lt_sn, _lt_sr = _lt_slot[_lt_k]
            print(f"    RC M2+{_lt_leg:<10}: {_lt._ret(_lt_sn):+.1%}  (max drawdown {_lt._mdd(_lt_sn):.1%}, "
                  f"rebalances {_lt_sr}; M2 with the 8-point slot in {_lt_leg} instead of Saab)")
    for _lt_k, _lt_src in _lt.EXLF_SLOT_MODELS.items():
        if _lt_k in _lt_slot and len(_lt_slot[_lt_k][0]) > 1:
            _lt_sn, _lt_sr = _lt_slot[_lt_k]
            print(f"    RC M2+{_lt.SLOT_MODELS[_lt_src][0]} excl. LF: {_lt._ret(_lt_sn):+.1%}  "
                  f"(max drawdown {_lt._mdd(_lt_sn):.1%}, rebalances {_lt_sr}; LF's 15 points spread pro rata)")
    try:    # daily curves for the dashboard; must never hide the summary above
        _lt_h = pd.read_csv(_lt.HISTORY)
        _lt_vars = {"model_exlf": _lt_nav2, "model_m2": _lt_nav3, **{k: v[0] for k, v in _lt_slot.items()}}
        _lt.save_series(_lt_nav, _lt_bench, _lt.account_returns(_lt_h), assets=_lt.asset_series(_lt_h),
                        variants={k: v for k, v in _lt_vars.items() if v is not None} or None)
    except Exception as _lt_s:
        print(f"    Series export  : [unavailable — {_lt_s}]")
except Exception as _e:
    print(f"\n  Live Tracking : [unavailable — {_e}]")

print(f"\n{'='*62}")
