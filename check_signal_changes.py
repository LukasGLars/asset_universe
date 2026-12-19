"""
check_signal_changes.py

Extracts an "actionable signal fingerprint" from a status.md dashboard
snapshot (AVGO guard state, LLY-stress, joint-stress, silver GSR state,
opportunistic sleeve status AND risk state (stop breach / time-exit due /
tripwire -- not just the bare OPEN/CLOSED word, which never changes for
the life of a trade no matter what the price does), a new ENTER candidate
appearing while the sleeve stays closed (the daily 4-gate screen reruns
every day regardless of manual triggering, but nothing used to diff its
verdict -- only the bare CLOSED word, which never changes either),
confirmed regime flip, AVGO/LLY earnings reminders and reported-quarter
changes) and compares
two snapshots. Used
by sync.yml to decide whether the daily run is worth an email: silence
when nothing actionable changed, a one-line summary when something did.
Price/valuation noise (which changes every day) is deliberately not part
of the fingerprint.

The "just reported" trigger (latest_quarter changing) fires the automated
half of the earnings-day checklist (beat streak, guidance-revision
direction) alongside an explicit prompt for the two items that aren't
automatable -- actual AI revenue vs. guided pace and contract-timing
commentary both require reading the real release/call, no API exposes
them.

Usage:
    python check_signal_changes.py <prev_status.md> <curr_status.md>

Exit code 0 always. Prints nothing (no output) if unchanged. Prints a
one-line, human-readable summary to stdout if something changed -- that
output is used directly as the notification email body by sync.yml.
Missing/unparseable fields degrade to "unknown" rather than crashing --
check_sync_health.py already fails the job loudly on genuinely broken
status.md content; this script's job is signal comparison, not validation.
"""
from __future__ import annotations

import re
import sys


# HY credit OAS push level, requested by the operator 2026-10-09. HY was
# 309 bps and had widened 38 bps over 20 sessions while IG stayed TIGHT --
# the one credit series currently deteriorating, so the one worth a push.
HY_OAS_ALERT_BPS = 400


def _find(pattern: str, text: str, default: str = "unknown") -> str:
    m = re.search(pattern, text, re.DOTALL)
    return m.group(1).strip() if m else default


def _as_int(value: str) -> int | None:
    """Parsed integer, or None for "unknown"/garbage. Keeps the threshold
    comparison from throwing on a status.md that failed to render."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _rebal_rows(text: str) -> dict[str, dict[str, str]]:
    """Every row of the Rebalance Check block, keyed by position name.

    Generic on purpose: the set of positions carrying a target is config-
    driven since the 2026-09-27 restructure, so LF Global Index and Reactor
    Core Cash can drift out of band too and the old hardcoded Gold/AVGO/LLY
    loop could never have alerted on either.

    Matches the older "AVGO Rebalance Check" heading as well, so a previous
    status.md written before PR #120 still parses.
    """
    m = re.search(r"Rebalance Check[^\n]*\n(.*?)(?:\n\s*\n|\Z)", text, re.DOTALL)
    if not m:
        return {}
    rows: dict[str, dict[str, str]] = {}
    for line in m.group(1).splitlines():
        mm = re.match(r"\s+(.+?) status:\s*(\S+)\s*(.*)$", line)
        if mm:
            rows[mm.group(1).strip()] = {
                "status": mm.group(2).strip(),
                "detail": mm.group(3).strip(),
            }
    return rows


def _crash_rows(text: str) -> dict[str, dict[str, str]]:
    """Rows of the Crash Plan block, keyed by holding (same shape as
    _rebal_rows, scoped to its own block so neither parser sees the other's
    rows)."""
    # Anchored to the block's own header line: the AVGO Action text says
    # "see the Crash Plan block below", and an unanchored match landed there,
    # read the blank line after it and returned {} -- dropping the amount from
    # the 2026-11-06 AVGO gap-down alert.
    m = re.search(r"^[ \t]*Crash Plan[ \t]+\[[^\n]*\n(.*?)(?:\n\s*\n|\Z)", text, re.DOTALL | re.MULTILINE)
    if not m:
        return {}
    rows: dict[str, dict[str, str]] = {}
    for line in m.group(1).splitlines():
        mm = re.match(r"\s+(.+?) status:\s*(\S+)\s*(.*)$", line)
        if mm:
            rows[mm.group(1).strip()] = {"status": mm.group(2).strip(), "detail": mm.group(3).strip()}
    return rows


def _block_rows(text: str, header: str) -> dict[str, dict[str, str]]:
    """'<name> status: STATE  detail' rows of the block whose own header line
    starts with `header` followed by ' [' -- anchored like _crash_rows so a
    mention of the block name elsewhere cannot capture it."""
    m = re.search(rf"^[ \t]*{re.escape(header)}[ \t]+\[[^\n]*\n(.*?)(?:\n\s*\n|\Z)", text, re.DOTALL | re.MULTILINE)
    if not m:
        return {}
    rows: dict[str, dict[str, str]] = {}
    for line in m.group(1).splitlines():
        mm = re.match(r"\s+(.+?) status:\s*(\S+)\s*(.*)$", line)
        if mm:
            rows[mm.group(1).strip()] = {"status": mm.group(2).strip(), "detail": mm.group(3).strip()}
    return rows


def _recession_legs() -> set[str]:
    """Source and sink of the recession shift, read from config -- not
    restated here, so a config change cannot leave this suppressing the
    wrong rows."""
    try:
        import tomllib
        from pathlib import Path
        with open(Path(__file__).parent / "config" / "portfolio.toml", "rb") as f:
            cfg = tomllib.load(f).get("recession_mode", {})
        return {cfg["source"], cfg["sink"]}
    except Exception:
        return set()


def _recession(text: str) -> dict[str, str]:
    """Recession Mode block: status, its detail, and the computed Action line."""
    m = re.search(r"^[ \t]*Recession Mode[ \t]+\[[^\n]*\n(.*?)(?:\n\s*\n|\Z)", text, re.DOTALL | re.MULTILINE)
    if not m:
        return {}
    st = re.search(r"Recession mode status:\s*(\S+)\s*([^\n]*)", m.group(1))
    act = re.search(r"Action:\s*([^\n]+)", m.group(1))
    if not st:
        return {}
    return {"status": st.group(1), "detail": st.group(2).strip(), "action": act.group(1).strip() if act else ""}


def extract_fingerprint(text: str) -> dict:
    return {
        "avgo_guard": _find(r"AVGO Trend Diagnostic.*?Signal\s*:\s*(\S+)", text),
        "avgo_trigger": _find(r"AVGO Trend Diagnostic.*?trigger:\s*(\S+)\)", text),
        "avgo_action": _find(r"AVGO Trend Diagnostic.*?Action\s*:\s*([^\n]+)", text),
        "lly_stress": _find(r"LLY stress\s*:\s*(\S+)", text),
        "joint_stress": _find(r"Joint stress\s*:\s*(\S+)", text),
        "silver_signal": _find(r"Silver GSR Tactical.*?Signal\s*:\s*(\S+)", text),
        "silver_action": _find(r"Silver GSR Tactical.*?Action\s*:\s*([^\n]+)", text),
        "sleeve_status": _find(r"Opportunistic Sleeve.*?Status\s*:\s*(\S+)", text),
        "sleeve_risk": _find(r"Opportunistic Sleeve.*?Risk\s*:\s*(\S+)", text),
        "sleeve_price": _find(r"Opportunistic Sleeve.*?Current price\s*:\s*(\S+)", text),
        "sleeve_stop": _find(r"Opportunistic Sleeve.*?Binding stop\s*:\s*(\S+)", text),
        "sleeve_risk_to_stop": _find(
            r"Opportunistic Sleeve.*?Current price\s*:\s*\S+\s*\(risk to stop:\s*([^)]+)\)", text),
        "sleeve_tripwire_detail": _find(r"Opportunistic Sleeve.*?Tripwire detail\s*:\s*([^\n]+)", text),
        "sleeve_candidate": _find(r"Opportunistic Sleeve.*?Best candidate\s*:\s*(\S+)", text),
        "sleeve_basket_candidate": _find(r"Opportunistic Sleeve.*?Basket-crash\s*:\s*(\S+)", text),
        # Scoped to each candidate's OWN Plan/Open lines (not just "the first
        # Plan: in the section") -- both can now appear together since
        # basket-crash visibility was decoupled from extension-gate priority
        # (see MEMORY.md "Basket-crash visibility decoupled from extension-
        # gate priority", 2026-07-30), so a single generic capture would grab
        # the extension's Plan/Open even when building the basket-crash
        # alert. The negative lookahead skips the "none eligible" case,
        # which has no following Plan/Open lines to match anyway.
        "sleeve_plan": _find(
            r"Best candidate\s*:\s*(?!none eligible)[^\n]*\n\s*Plan\s*:\s*([^\n]+)", text),
        "sleeve_open_cmd": _find(
            r"Best candidate\s*:\s*(?!none eligible)[^\n]*\n\s*Plan\s*:[^\n]*\n\s*Open\s*:\s*([^\n]+)", text),
        "sleeve_basket_plan": _find(
            r"Basket-crash\s*:\s*(?!none eligible)[^\n]*\n\s*Plan\s*:\s*([^\n]+)", text),
        "sleeve_basket_open_cmd": _find(
            r"Basket-crash\s*:\s*(?!none eligible)[^\n]*\n\s*Plan\s*:[^\n]*\n\s*Open\s*:\s*([^\n]+)", text),
        # Crypto trend sleeve. Two fields per asset on purpose: the bare
        # percentage is the trigger (a capital edit must not fire an alert),
        # the full Target line is what the message quotes, so the kr figure
        # is always the one fi_tracker computed rather than restated here.
        "crypto_btc_exposure": _find(r"Crypto Trend Sleeve.*?BTC-USD.*?Target\s*:\s*(\S+)", text),
        "crypto_eth_exposure": _find(r"Crypto Trend Sleeve.*?ETH-USD.*?Target\s*:\s*(\S+)", text),
        "crypto_btc_target": _find(r"Crypto Trend Sleeve.*?BTC-USD.*?Target\s*:\s*([^\n]+)", text),
        "crypto_eth_target": _find(r"Crypto Trend Sleeve.*?ETH-USD.*?Target\s*:\s*([^\n]+)", text),
        # HY credit OAS. Same split as the crypto sleeve above: the bare
        # integer drives the threshold comparison, the full line is what the
        # message quotes, so the printed spread is always the one fi_tracker
        # computed rather than restated here.
        "hy_oas": _find(r"HY OAS\s+(\d+)\s*bps", text),
        "hy_oas_line": _find(r"(HY OAS\s+\d+\s*bps[^\n]*)", text),
        "hy_20d_delta": _find(r"HY 20d delta\s*:\s*([^\n]+)", text),
        "regime_flip": "FLIP" if re.search(r"REGIME CHANGE ALERT", text) else "stable",
        "avgo_earnings_reminder": _find(r"AVGO Earnings Checkpoint.*?Reminder\s*:\s*(\S+)", text),
        "lly_earnings_reminder": _find(r"LLY Earnings Checkpoint.*?Reminder\s*:\s*(\S+)", text),
        "avgo_latest_quarter": _find(r"AVGO Earnings Checkpoint.*?Latest quarter\s*:\s*(\S+)", text),
        "avgo_beat_streak": _find(r"AVGO Earnings Checkpoint.*?Beat streak\s*:\s*(\S+)", text),
        "avgo_guidance_trend": _find(r"AVGO Earnings Checkpoint.*?Guidance trend\s*:\s*([^\n(]+)", text),
        "avgo_eps_actual_vs_est": _find(r"AVGO Earnings Checkpoint.*?Latest qtr EPS \(actual vs est\.\)\s*:\s*([^\n]+)", text),
        "avgo_revenue_actual": _find(r"AVGO Earnings Checkpoint.*?Revenue \(latest qtr, actual\)\s*:\s*([^\n]+)", text),
        "avgo_revenue_next_q": _find(r"AVGO Earnings Checkpoint.*?Next-qtr revenue consensus\s*:\s*([^\n]+)", text),
        "lly_latest_quarter": _find(r"LLY Earnings Checkpoint.*?Latest quarter\s*:\s*(\S+)", text),
        "lly_beat_streak": _find(r"LLY Earnings Checkpoint.*?Beat streak\s*:\s*(\S+)", text),
        "lly_guidance_trend": _find(r"LLY Earnings Checkpoint.*?Guidance trend\s*:\s*([^\n(]+)", text),
        "lly_eps_actual_vs_est": _find(r"LLY Earnings Checkpoint.*?Latest qtr EPS \(actual vs est\.\)\s*:\s*([^\n]+)", text),
        "lly_revenue_actual": _find(r"LLY Earnings Checkpoint.*?Revenue \(latest qtr, actual\)\s*:\s*([^\n]+)", text),
        "lly_revenue_next_q": _find(r"LLY Earnings Checkpoint.*?Next-qtr revenue consensus\s*:\s*([^\n]+)", text),
        # Sightline: state is the trigger, the other three are quoted in the
        # message so observable and action can never drift from config.
        "sightline_avgo_state": _find(r"Sightline.*?AVGO \(.*?State\s*:\s*(\S+)", text),
        "sightline_avgo_latest": _find(r"Sightline.*?AVGO \(.*?Latest\s*:\s*([^\n]+)", text),
        "sightline_avgo_observable": _find(r"Sightline.*?AVGO \(.*?Observable\s*:\s*([^\n]+)", text),
        "sightline_avgo_action": _find(r"Sightline.*?AVGO \(.*?Action\s*:\s*([^\n]+)", text),
        "sightline_lly_state": _find(r"Sightline.*?LLY \(.*?State\s*:\s*(\S+)", text),
        "sightline_lly_latest": _find(r"Sightline.*?LLY \(.*?Latest\s*:\s*([^\n]+)", text),
        "sightline_lly_observable": _find(r"Sightline.*?LLY \(.*?Observable\s*:\s*([^\n]+)", text),
        "sightline_lly_action": _find(r"Sightline.*?LLY \(.*?Action\s*:\s*([^\n]+)", text),
        # Whole line: sightline_reader makes it unique per filing and
        # constant between filings, so a plain != is the new-filing test.
        "sightline_avgo_autoread": _find(r"Sightline.*?AVGO \(.*?Auto-read\s*:\s*([^\n]+)", text),
        # Visa (2026-11-25): anchored to the row start -- a bare "V (" would
        # also match inside other words.
        "sightline_v_state": _find(r"Sightline.*?\n\s+V \(.*?State\s*:\s*(\S+)", text),
        "sightline_v_latest": _find(r"Sightline.*?\n\s+V \(.*?Latest\s*:\s*([^\n]+)", text),
        "sightline_v_observable": _find(r"Sightline.*?\n\s+V \(.*?Observable\s*:\s*([^\n]+)", text),
        "sightline_v_action": _find(r"Sightline.*?\n\s+V \(.*?Action\s*:\s*([^\n]+)", text),
        "sightline_v_autoread": _find(r"Sightline.*?\n\s+V \(.*?Auto-read\s*:\s*([^\n]+)", text),
        "sightline_lly_autoread": _find(r"Sightline.*?LLY \(.*?Auto-read\s*:\s*([^\n]+)", text),
        # Saab (2026-12-19): no auto-reader (not on EDGAR); "Reading" is the
        # manual-reading DUE/OK line that replaces the auto-read alert.
        "sightline_saab_state": _find(r"Sightline.*?SAAB \(.*?State\s*:\s*(\S+)", text),
        "sightline_saab_latest": _find(r"Sightline.*?SAAB \(.*?Latest\s*:\s*([^\n]+)", text),
        "sightline_saab_observable": _find(r"Sightline.*?SAAB \(.*?Observable\s*:\s*([^\n]+)", text),
        "sightline_saab_action": _find(r"Sightline.*?SAAB \(.*?Action\s*:\s*([^\n]+)", text),
        "sightline_saab_reading": _find(r"Sightline.*?SAAB \(.*?Reading\s*:\s*([^\n]+)", text),
        # Parsed generically from whatever rows the block prints, keyed by
        # position name -- see _rebal_rows. Was three hardcoded Gold/AVGO/LLY
        # regexes anchored on the literal "AVGO Rebalance Check" heading;
        # PR #119 renamed the heading and the row format and those regexes
        # silently degraded to "unknown", which the unknown-guard then
        # suppressed. A broken parser looked exactly like a quiet market.
        "rebal_rows": _rebal_rows(text),
        "crash_rows": _crash_rows(text),
        "recession": _recession(text),
        "watch_rows": _block_rows(text, "Market Watch"),
    }


LABELS = {
    "avgo_guard": "AVGO trend state",
    "avgo_trigger": "AVGO trend trigger",
    "lly_stress": "LLY stress",
    "joint_stress": "Joint stress",
    "silver_signal": "Silver GSR",
    "sleeve_status": "Opportunistic sleeve",
    "crypto_btc_exposure": "Crypto sleeve BTC",
    "crypto_eth_exposure": "Crypto sleeve ETH",
    "regime_flip": "Regime",
    "hy_oas": "HY credit OAS",
    "sightline_avgo_state": "Sightline AVGO",
    "sightline_lly_state": "Sightline LLY",
    "sightline_v_state": "Sightline V",
    "sightline_saab_state": "Sightline SAAB",
}


def build_actionable_message(prev: dict, curr: dict) -> tuple[str, str] | None:
    """
    Builds (subject, body) leading with the exact instruction to act on --
    not just "X changed to Y". Pulls the same Action-line text fi_tracker.py
    already computes and prints live, so the wording here can never drift
    from what the dashboard itself says to do.

    Returns None if nothing actionable changed.
    """
    blocks: list[str] = []
    subject_parts: list[str] = []

    # AVGO guard RETIRED as a rotation rule 2026-08-16 -- it no longer
    # produces an actionable alert. A trend-state flip on its own is not a
    # trade: corrected for execution lag the guard halves CAGR and deepens
    # drawdown, and its crash leg is an 87% false alarm (PR #88).
    #
    # The ONE case still worth a push is the crash trigger, which survives as
    # a BUY signal for the gap-down tranche -- that rests on the gap-down
    # forward-return study, which has no execution assumption to get wrong.
    # A plain MA breach, an MA-breach clearing, or a joint-stress flip are all
    # silent now.
    # Broadcom's crash-plan alert is the SAME message as Lilly's and the
    # index's ("CRASH TRIGGER -- Broadcom: ... BUY X kr ..."), the format the
    # operator approved in preview_all_triggers (2026-11-05). The AVGO trigger
    # flip and the Broadcom row's ARMED -> FIRED are the same 5d/-10% event,
    # so on the live day both change together; until 2026-11-06 the AVGO flip
    # took over and sent an "AVGO GAP-DOWN TRIGGER" block instead, a format
    # the preview never exercised. Now the AVGO flip only counts as a second
    # route to the Broadcom crash block (covering a missing or non-ARMED
    # baseline row), and falls back to a plain warning only when no Broadcom
    # row can be read at all.
    def _crash_block(name: str, detail: str) -> None:
        blocks.append(
            f"CRASH TRIGGER -- {name}: {detail}\n"
            "Crash plan: act once; the band is the backstop after cash runs out."
        )
        subject_parts.append(f"Crash trigger {name}")

    _crash_now = curr.get("crash_rows", {})
    _crash_prev = prev.get("crash_rows", {})
    broadcom_sent = False
    if (prev["avgo_trigger"] != curr["avgo_trigger"]
            and curr["avgo_trigger"] == "CRASH"
            and "unknown" not in (prev["avgo_trigger"], curr["avgo_trigger"])):
        _row = _crash_now.get("Broadcom")
        if _row is None:
            blocks.append(
                "AVGO GAP-DOWN TRIGGER: 5d ROC breached -10%\n"
                f"ACTION: {curr['avgo_action']}\n"
                "CRASH PLAN: Broadcom row NOT FOUND in status.md -- read the amount "
                "from fi_tracker's Crash Plan block before buying."
            )
            subject_parts.append("AVGO gap-down trigger")
            broadcom_sent = True
        elif _row["status"] == "FIRED" and (_crash_prev.get("Broadcom") or {}).get("status") != "FIRED":
            _crash_block("Broadcom", _row["detail"])
            broadcom_sent = True
        elif _row["status"] == "WAITING":
            # FYI (operator request 2026-11-21): a new AVGO crash while the
            # open tranche's second half is pending buys nothing -- say so,
            # so a silent day is not mistaken for a missed trigger.
            blocks.append(
                "AVGO CRASH TRIGGER hit again (5d <= -10%) -- no new buy: Broadcom's "
                f"second half is still pending {_row['detail']}"
            )
            subject_parts.append("AVGO crash trigger (second half pending)")
            broadcom_sent = True

    # Crash plan (2026-11-04): one alert per holding on ARMED -> FIRED, quoting
    # the row fi_tracker computed (amount, cap, second-half price) verbatim.
    # A holding with no baseline row (first run) is skipped.
    for _name, _row in _crash_now.items():
        _p = _crash_prev.get(_name)
        if _p and _p["status"] == "ARMED" and _row["status"] == "FIRED":
            if not (_name == "Broadcom" and broadcom_sent):
                _crash_block(_name, _row["detail"])
        elif _p and _p["status"] == "WAITING" and _row["status"] == "SECOND_HALF":
            blocks.append(f"CRASH PLAN -- {_name}: second half due {_row['detail']}")
            subject_parts.append(f"Crash plan second half {_name}")

    # HY credit OAS crossing its push level.
    #
    # Fires on the CROSSING -- previous reading below the level, current at
    # or above -- not on every day spent above it, so a sustained widening
    # alerts once rather than daily. The accepted cost: a spread oscillating
    # around the level re-alerts on each upward cross. Suppressing that would
    # need persistent armed-state, and this script is a stateless prev/curr
    # diff with nowhere to keep it. A re-cross of the level is informative
    # anyway.
    #
    # The spread is NEVER restated in prose here -- the message quotes
    # fi_tracker's own line and interpolates the same constant the
    # comparison uses, so the two cannot drift (CLAUDE.md, PR #100).
    hy_prev, hy_curr = _as_int(prev["hy_oas"]), _as_int(curr["hy_oas"])
    if hy_prev is not None and hy_curr is not None and hy_prev < HY_OAS_ALERT_BPS <= hy_curr:
        blocks.append(
            f"HY CREDIT OAS crossed {HY_OAS_ALERT_BPS} bps\n"
            f"  {curr['hy_oas_line']}\n"
            f"  20d change: {curr['hy_20d_delta']}\n"
            f"ACTION: review only -- no rule fires on this. Credit widening is "
            f"context for the growth sleeve, not a trade."
        )
        subject_parts.append(f"HY OAS {hy_curr} bps")

    if prev["silver_signal"] != curr["silver_signal"] and "unknown" not in (prev["silver_signal"], curr["silver_signal"]):
        blocks.append(
            f"SILVER GSR: {prev['silver_signal']} -> {curr['silver_signal']}\n"
            f"ACTION: {curr['silver_action']}"
        )
        subject_parts.append(f"Silver -> {curr['silver_signal']}")

    if prev["sleeve_status"] != curr["sleeve_status"] and "unknown" not in (prev["sleeve_status"], curr["sleeve_status"]):
        blocks.append(
            f"OPPORTUNISTIC SLEEVE: {prev['sleeve_status']} -> {curr['sleeve_status']}\n"
            f"REVIEW: run `run_entry_screen.py` for the candidate/exit details."
        )
        subject_parts.append(f"Sleeve -> {curr['sleeve_status']}")

    # Risk state on an OPEN position -- distinct from the status line above,
    # which only flips OPEN/CLOSED on a manual --open/--close and would
    # otherwise never fire again for the life of the trade no matter what
    # the price actually does (this was the actual gap: exit triggers were
    # being computed and shown in status.md, but nothing diffed the values,
    # only the bare OPEN/CLOSED word).
    if (prev["sleeve_risk"] != curr["sleeve_risk"]
            and "unknown" not in (prev["sleeve_risk"], curr["sleeve_risk"])):
        urgent = curr["sleeve_risk"] in ("STOPPED", "TIME-EXIT-DUE")
        label = "ACTION" if urgent else "REVIEW"
        detail = (f"price {curr['sleeve_price']} vs stop {curr['sleeve_stop']}"
                  if curr["sleeve_risk"] == "STOPPED" else
                  "time exit has arrived" if curr["sleeve_risk"] == "TIME-EXIT-DUE" else
                  "see tripwire detail below")
        lines = [
            f"OPPORTUNISTIC SLEEVE RISK: {prev['sleeve_risk']} -> {curr['sleeve_risk']}",
            f"{label}: {detail}",
        ]
        # Full picture every time, not just whichever check happens to have
        # fired -- cluster health in particular is a coarse sector-only
        # match (confirmed 2026-07-09), so it shouldn't be the only thing
        # the alert says when it's the noisiest of the four checks.
        if curr["sleeve_tripwire_detail"] != "unknown":
            lines.append(f"Tripwire detail: {curr['sleeve_tripwire_detail']}")
        if curr["sleeve_risk_to_stop"] != "unknown":
            lines.append(
                f"Risk to stop: {curr['sleeve_risk_to_stop']} "
                f"(price {curr['sleeve_price']} vs stop {curr['sleeve_stop']})"
            )
        blocks.append("\n".join(lines))
        subject_parts.append(f"Sleeve risk -> {curr['sleeve_risk']}")

    # New ENTER candidate while the sleeve stays closed -- distinct from the
    # sleeve_status block above, which only fires on OPEN/CLOSED transitions
    # and would otherwise never catch a candidate quietly flipping PASS ->
    # ENTER in the daily rerun (2026-07-26 gap: the screen already reran
    # every day, nothing diffed its verdict). Guarded to CLOSED on both
    # sides so this can't double-fire alongside (or instead of) the
    # sleeve_status alert on the day the sleeve actually opens/closes.
    # Self-contained on purpose (see MEMORY.md "Sleeve alert clarity",
    # 2026-07-30): quotes the exact Plan/Open lines fi_tracker.py already
    # computed and printed, rather than telling the user to go run the
    # screen themselves -- they may not be able to before the signal moves.
    if (prev["sleeve_status"] == "CLOSED" and curr["sleeve_status"] == "CLOSED"
            and prev["sleeve_candidate"] in ("none", "unknown")
            and curr["sleeve_candidate"] not in ("none", "unknown")):
        lines = [f"OPPORTUNISTIC SLEEVE CANDIDATE: {curr['sleeve_candidate']} is now ENTER-eligible "
                 f"(sleeve remains closed)."]
        if curr["sleeve_plan"] != "unknown":
            lines.append(f"Plan: {curr['sleeve_plan']}")
        if curr["sleeve_open_cmd"] != "unknown":
            lines.append(f"Open: {curr['sleeve_open_cmd']}")
        blocks.append("\n".join(lines))
        subject_parts.append(f"Sleeve candidate -> {curr['sleeve_candidate']}")

    # Same pattern, for the basket-crash secondary pathway. Shown
    # independently of the extension-gate candidate above -- both can now
    # appear the same day (see MEMORY.md "Basket-crash visibility decoupled
    # from extension-gate priority", 2026-07-30) -- so this uses its OWN
    # scoped Plan/Open fields, not the extension's. Explicitly labeled
    # "secondary" / "backtest-only" so it isn't mistaken for equal-confidence
    # with the extension pathway when both fire together.
    #
    # Muted when the same message carries a crash-plan alert (operator,
    # 2026-11-06): a crash day is exactly when basket-crash candidates appear,
    # and the backtest-only sleeve line only distracts from the crash-plan buy.
    _crash_plan_alerted = any(p.startswith(("Crash trigger ", "Crash plan second half ", "AVGO gap-down trigger"))
                              for p in subject_parts)
    if (not _crash_plan_alerted
            and prev["sleeve_status"] == "CLOSED" and curr["sleeve_status"] == "CLOSED"
            and prev["sleeve_basket_candidate"] in ("none", "unknown")
            and curr["sleeve_basket_candidate"] not in ("none", "unknown")):
        lines = [f"OPPORTUNISTIC SLEEVE BASKET-CRASH CANDIDATE: {curr['sleeve_basket_candidate']} "
                 f"is now eligible (secondary pathway, backtest-only -- sleeve remains closed)."]
        if curr["sleeve_basket_plan"] != "unknown":
            lines.append(f"Plan: {curr['sleeve_basket_plan']}")
        if curr["sleeve_basket_open_cmd"] != "unknown":
            lines.append(f"Open: {curr['sleeve_basket_open_cmd']}")
        blocks.append("\n".join(lines))
        subject_parts.append(f"Sleeve basket-crash candidate -> {curr['sleeve_basket_candidate']}")

    # Crypto trend sleeve tier change -- the whole point of the sleeve's
    # alerting. It switches ~2.2 times a year, so it fails through
    # inattention rather than through being wrong: nothing else in the daily
    # job would surface a change. Each asset is diffed independently because
    # they run the rule independently and routinely disagree.
    for _key, _label, _ticker in (("crypto_btc", "BTC", "Virtune BTC"),
                                  ("crypto_eth", "ETH", "Virtune Staked ETH")):
        _prev, _curr = prev[f"{_key}_exposure"], curr[f"{_key}_exposure"]
        if _prev != _curr and "unknown" not in (_prev, _curr):
            blocks.append(
                f"CRYPTO TREND SLEEVE -- {_label}: {_prev} -> {_curr}\n"
                f"ACTION: set the {_ticker} leg to {curr[f'{_key}_target']}\n"
                f"State-based rule -- act on today's target regardless of how "
                f"far the move has already run."
            )
            subject_parts.append(f"{_label} sleeve -> {_curr}")

    if prev["regime_flip"] != curr["regime_flip"] and curr["regime_flip"] == "FLIP":
        blocks.append(
            "REGIME FLIP confirmed.\n"
            "REVIEW: rotation-sleeve candidates may have changed -- check "
            "status.md's exit-priority table / run_universe_screen.py."
        )
        subject_parts.append("Regime FLIP")

    # Earnings reminders fire once, on the not_due -> DUE transition only --
    # the reverse (DUE -> not_due, once the date passes) isn't actionable.
    if (curr["avgo_earnings_reminder"] == "DUE" and prev["avgo_earnings_reminder"] != "DUE"
            and "unknown" not in (prev["avgo_earnings_reminder"], curr["avgo_earnings_reminder"])):
        blocks.append(
            "AVGO EARNINGS due within the next 7 days.\n"
            "ACTION: after the print, check AI revenue against management's CURRENT guided "
            "pace -- don't assume prior guidance still holds.\n"
            f"SIGHTLINE: record {curr['sightline_avgo_observable']} -- "
            "python record_sightline.py AVGO <FYyyQn> <USD bn>"
        )
        subject_parts.append("AVGO earnings due")

    if (curr["lly_earnings_reminder"] == "DUE" and prev["lly_earnings_reminder"] != "DUE"
            and "unknown" not in (prev["lly_earnings_reminder"], curr["lly_earnings_reminder"])):
        blocks.append(
            "LLY EARNINGS due within the next 7 days.\n"
            "ACTION: after the print, check the growth trajectory against guidance.\n"
            f"SIGHTLINE: record {curr['sightline_lly_observable']} -- "
            "python record_sightline.py LLY <yyyyQn> <USD bn>"
        )
        subject_parts.append("LLY earnings due")

    # A new reported quarter appearing is the actual earnings-day trigger --
    # distinct from the reminder above (which fires *before* the print).
    # Reports what changed (revenue, EPS beat streak, guidance trend) --
    # no "go check X" language; the two items that genuinely need a human
    # reading the release (AI revenue vs. guided pace, contract-timing
    # commentary) aren't restated here every time -- see earnings_verdict.py.
    if (curr["avgo_latest_quarter"] != prev["avgo_latest_quarter"]
            and "unknown" not in (prev["avgo_latest_quarter"], curr["avgo_latest_quarter"])):
        blocks.append(
            f"AVGO EARNINGS JUST REPORTED (quarter: {curr['avgo_latest_quarter']}).\n"
            f"EPS: {curr['avgo_eps_actual_vs_est']}\n"
            f"Revenue: {curr['avgo_revenue_actual']} | Next-qtr consensus: {curr['avgo_revenue_next_q']}\n"
            f"EPS beat streak: {curr['avgo_beat_streak']} | Guidance: {curr['avgo_guidance_trend']}"
        )
        subject_parts.append("AVGO earnings reported")

    if (curr["lly_latest_quarter"] != prev["lly_latest_quarter"]
            and "unknown" not in (prev["lly_latest_quarter"], curr["lly_latest_quarter"])):
        blocks.append(
            f"LLY EARNINGS JUST REPORTED (quarter: {curr['lly_latest_quarter']}).\n"
            f"EPS: {curr['lly_eps_actual_vs_est']}\n"
            f"Revenue: {curr['lly_revenue_actual']} | Next-qtr consensus: {curr['lly_revenue_next_q']}\n"
            f"EPS beat streak: {curr['lly_beat_streak']} | Guidance: {curr['lly_guidance_trend']}"
        )
        subject_parts.append("LLY earnings reported")

    # Sightline auto-read: a new filing was parsed (report the number and
    # the verdict it produced -- the CUT block below adds the action if the
    # state flipped) or couldn't be (the one case that still needs a hand).
    # fetch_failed is transient and deliberately silent.
    for _tkr in ("avgo", "lly", "v"):
        _prev, _curr = prev[f"sightline_{_tkr}_autoread"], curr[f"sightline_{_tkr}_autoread"]
        if _prev == _curr or "unknown" in (_prev, _curr) or _curr.startswith("fetch_failed"):
            continue
        _label = _tkr.upper()
        if _curr.startswith("recorded"):
            if prev[f"sightline_{_tkr}_state"] != curr[f"sightline_{_tkr}_state"]:
                continue  # the state-change block below carries it, with the action
            blocks.append(
                f"SIGHTLINE {_label}: {curr[f'sightline_{_tkr}_latest']} -> "
                f"{curr[f'sightline_{_tkr}_state']}\n"
                f"Observable: {curr[f'sightline_{_tkr}_observable']}"
            )
            subject_parts.append(f"Sightline {_label} {curr[f'sightline_{_tkr}_state']}")
        elif _curr.startswith("parse_failed"):
            blocks.append(
                f"SIGHTLINE {_label}: could not read {curr[f'sightline_{_tkr}_observable']} "
                f"from the new 8-K.\n"
                f"Record manually: python record_sightline.py {_label} <quarter> "
                + ("<YoY %>" if _tkr == "v" else "<USD bn>")
            )
            subject_parts.append(f"Sightline {_label} needs manual reading")

    # Manual-reader entries (Saab): one alert when a report should be out and
    # its quarter is not recorded (OK -> DUE), quoting the line's own command.
    for _tkr in ("saab",):
        _prev, _curr = prev[f"sightline_{_tkr}_reading"], curr[f"sightline_{_tkr}_reading"]
        if (_curr.startswith("DUE") and not _prev.startswith("DUE")
                and "unknown" not in (_prev, _curr)):
            blocks.append(
                f"SIGHTLINE {_tkr.upper()}: reading due -- {_curr.split(' -- ', 1)[-1]}\n"
                f"Observable: {curr[f'sightline_{_tkr}_observable']} (read it from the report)"
            )
            subject_parts.append(f"Sightline {_tkr.upper()} reading due")

    # Sightline: fires on any state change. HOLD -> CUT is the one that
    # matters and is the pre-committed action, so the message quotes it
    # verbatim from config rather than paraphrasing. CUT -> REQUALIFIED
    # only re-opens the entry test -- said explicitly so it can't be read
    # as a buy.
    for _tkr in ("avgo", "lly", "v", "saab"):
        _prev, _curr = prev[f"sightline_{_tkr}_state"], curr[f"sightline_{_tkr}_state"]
        if _prev != _curr and "unknown" not in (_prev, _curr):
            _label = _tkr.upper()
            if _curr == "CUT":
                blocks.append(
                    f"SIGHTLINE {_label}: ERODING -- {curr[f'sightline_{_tkr}_latest']}\n"
                    f"Observable: {curr[f'sightline_{_tkr}_observable']}\n"
                    f"ACTION: {curr[f'sightline_{_tkr}_action']}"
                )
                subject_parts.append(f"Sightline {_label} CUT")
            else:
                blocks.append(
                    f"SIGHTLINE {_label}: {_prev} -> {_curr} -- {curr[f'sightline_{_tkr}_latest']}\n"
                    "No action: this only re-opens the entry test, it is not a buy."
                )
                subject_parts.append(f"Sightline {_label} {_curr}")

    # AVGO Rebalance Check (2026-08-17): fires only on the HOLD -> SELL/BUY
    # transition (an asset NEWLY drifting out of the vol-target band), not on
    # every run while it stays out of band -- same "alert on transition, not
    # on persisting state" convention as every other block above. The
    # reverse (SELL/BUY -> HOLD, the gap closing) isn't actionable, so it's
    # deliberately silent too. Quotes fi_tracker.py's own detail line so the
    # trade size can never drift from what the dashboard says.
    # Iterates whatever positions the block printed, so a target added in
    # config is covered without touching this file. A position present in
    # curr but absent from prev (a renamed row, or the first run after a
    # config change) has no baseline and is skipped rather than alerted on.
    # Recession mode (2026-11-15): alert on OFF <-> ON only (NO_DATA and a
    # missing baseline are silent). The trade is the block's own computed
    # Action line, quoted verbatim.
    _rp, _rc = (prev.get("recession") or {}).get("status"), (curr.get("recession") or {}).get("status")
    _rm_flipped = {_rp, _rc} == {"ON", "OFF"}
    if _rm_flipped:
        _r = curr["recession"]
        blocks.append(
            f"RECESSION MODE {_rc} {_r['detail']}\n"
            f"ACTION: {_r['action']}\n"
            + ("Rule: hold until the trend OR unemployment clears; the crash plan keeps its normal budget."
               if _rc == "ON" else "The buffer goes back into the index now -- this is where the rule earns its keep.")
        )
        subject_parts.append(f"Recession mode {_rc}")

    # Market Watch (2026-11-15): awareness only. Alert when a gauge turns ON
    # and when it clears; persisting states and NO_DATA are silent.
    _pw, _cw = prev.get("watch_rows") or {}, curr.get("watch_rows") or {}
    for _name in _cw:
        _p, _c = _pw.get(_name, {}).get("status"), _cw[_name]["status"]
        if _p == "OFF" and _c == "ON":
            blocks.append(f"MARKET WATCH -- {_name} ON: {_cw[_name]['detail']}\n"
                          "No action: awareness only. The crash plan, the band and recession mode do the acting.")
            subject_parts.append(f"Watch: {_name}")
        elif _p == "ON" and _c == "OFF":
            blocks.append(f"MARKET WATCH -- {_name} cleared: {_cw[_name]['detail']}")
            subject_parts.append(f"Watch cleared: {_name}")

    _prev_rebal, _curr_rebal = prev.get("rebal_rows") or {}, curr.get("rebal_rows") or {}
    for _name in sorted(_curr_rebal):
        _p = _prev_rebal.get(_name, {}).get("status")
        _c = _curr_rebal[_name].get("status")
        # The recession-mode alert above already carries this trade; the band
        # breach it causes on the source/sink rows is the same move, not a
        # second one.
        if _rm_flipped and _name in _recession_legs():
            continue
        if _p == "HOLD" and _c in ("SELL", "BUY"):
            blocks.append(
                f"REBALANCE CHECK: {_name} drifted out of band ({_c}).\n"
                f"ACTION: {_curr_rebal[_name]['detail']}"
            )
            subject_parts.append(f"{_name} rebalance -> {_c}")

    if not blocks:
        return None

    subject = "Asset Universe: " + (", ".join(subject_parts) if subject_parts else "review needed")
    body = "\n\n".join(blocks)
    return subject, body


def build_rebalance_snapshot_message(text: str) -> tuple[str, str] | None:
    """Snapshot (not diff) of the CURRENT AVGO Rebalance Check state -- lists
    every asset presently out of band, regardless of whether today is a
    fresh transition. build_actionable_message() only fires on a HOLD ->
    SELL/BUY transition, so it structurally cannot announce a condition
    that predates the alert existing (yesterday's prev status.md has no
    Rebalance Check section at all -> parses "unknown" -> the unknown
    guard correctly suppresses a diff-based alert with no real baseline).
    This is the deliberate escape hatch for that gap: an on-demand resend
    of whatever is currently out of band, used for bootstrapping this
    alert the day it ships, or any time the operator wants a fresh
    reminder without waiting for a new transition.

    Returns None if every asset is currently HOLD (nothing to resend).
    """
    curr = extract_fingerprint(text)
    blocks: list[str] = []
    for name, row in sorted((curr.get("rebal_rows") or {}).items()):
        if row.get("status") in ("SELL", "BUY"):
            blocks.append(
                f"REBALANCE CHECK: {name} is out of band ({row['status']}).\n"
                f"ACTION: {row['detail']}"
            )

    if not blocks:
        return None

    subject = "Asset Universe: current rebalance state"
    body = "\n\n".join(blocks)
    return subject, body


def main() -> None:
    if len(sys.argv) != 3:
        print("usage: check_signal_changes.py <prev_status.md> <curr_status.md>", file=sys.stderr)
        sys.exit(0)  # fail open -- never block the sync job over this check

    prev_path, curr_path = sys.argv[1], sys.argv[2]
    try:
        with open(prev_path, "r", encoding="utf-8", errors="replace") as f:
            prev = extract_fingerprint(f.read())
        with open(curr_path, "r", encoding="utf-8", errors="replace") as f:
            curr = extract_fingerprint(f.read())
    except FileNotFoundError:
        # No previous snapshot (first run ever) -- nothing to compare against.
        sys.exit(0)

    result = build_actionable_message(prev, curr)
    if result:
        subject, body = result
        print(f"{subject}\n{body}")


if __name__ == "__main__":
    main()
