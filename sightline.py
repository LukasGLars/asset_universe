"""sightline.py

Pure logic for Sightline, the hold-or-cut framework: one disclosed
observable per thesis holding, an eroding trigger (YoY < 0), a
constructive trigger (YoY > 0 for two consecutive quarters after a CUT),
and a pre-committed action. Answers hold-or-cut ONLY -- nothing here
feeds sizing, rebalancing, or contribution routing, by construction.

State is derived from the reading history every time rather than stored,
so the file can never disagree with its own readings. The observable
values are entered by hand after reading the release (no API exposes
segment revenue -- confirmed 2026-07-06, see earnings_verdict.py); this
module is the "compare it against the rule" step, not a data source.

No new dependency: writes plain TOML text by hand, same pattern as
earnings_verdict.py / sync_sheet.py.
"""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

try:
    import tomllib
except ImportError:
    import tomli as tomllib  # type: ignore

CONFIG_PATH = Path(__file__).parent / "config" / "sightline.toml"

HOLD, CUT, REQUALIFIED = "HOLD", "CUT", "REQUALIFIED"
CONSTRUCTIVE_QUARTERS = 2

_QUARTER_RE = re.compile(r"^(FY)?(\d{2}|\d{4})Q([1-4])$")


def load_config(path: Path = CONFIG_PATH) -> dict:
    with open(path, "rb") as f:
        return tomllib.load(f)


def parse_quarter(label: str) -> tuple[str, int, int]:
    """'FY26Q3' -> ('FY', 26, 3); '2026Q2' -> ('', 2026, 2). Raises on junk
    so a typo can't silently become a reading that never finds its YoY pair."""
    m = _QUARTER_RE.match(label.strip().upper())
    if not m:
        raise ValueError(f"bad quarter label {label!r} -- expected e.g. FY26Q3 or 2026Q2")
    prefix, year, q = m.groups()
    return prefix or "", int(year), int(q)


def _sort_key(label: str) -> tuple[int, int]:
    _, year, q = parse_quarter(label)
    return year, q


def prior_year_label(label: str) -> str:
    prefix, year, q = parse_quarter(label)
    width = 2 if year < 100 else 4
    return f"{prefix}{year - 1:0{width}d}Q{q}"


def yoy_series(readings: list[dict], kind: str = "level") -> list[tuple[str, float, float | None]]:
    """Chronological (quarter, value, yoy) -- yoy is None where the
    same quarter a year earlier hasn't been recorded.

    kind="growth" (2026-11-25, Visa): the company discloses the YoY rate
    itself (payments volume growth, constant dollars), so each reading IS
    the YoY in percent and needs no prior-year pair."""
    by_q = {r["quarter"].upper(): float(r["value"]) for r in readings}
    out = []
    for label in sorted(by_q, key=_sort_key):
        if kind == "growth":
            yoy = by_q[label] / 100.0
        else:
            prior = by_q.get(prior_year_label(label))
            yoy = (by_q[label] / prior - 1.0) if prior else None
        out.append((label, by_q[label], yoy))
    return out


def prev_label(label: str) -> str:
    """The quarter before `label`, same prefix and year width (FY27Q1 -> FY26Q4)."""
    prefix, year, q = parse_quarter(label)
    width = len(label) - len(prefix) - 2
    year, q = (year - 1, 4) if q == 1 else (year, q - 1)
    return f"{prefix}{year:0{width}d}Q{q}"


def seq_decline(by_q: dict, label: str, value: float | None = None) -> float | None:
    """Quarter-on-quarter change INTO `label` when it is an unusual decline, else None.

    `value` overrides by_q[label] (used for a guide). Unusual = the same transition
    a year earlier was not a decline (a seasonal dip every year is not a signal);
    with no year-earlier pair recorded the decline counts."""
    prev = by_q.get(prev_label(label))
    v = by_q.get(label) if value is None else value
    if not prev or v is None or v >= prev:
        return None
    ly, ly_prev = by_q.get(prior_year_label(label)), by_q.get(prior_year_label(prev_label(label)))
    if ly is not None and ly_prev and ly < ly_prev:
        return None
    return v / prev - 1.0


def guided_yoy(readings: list[dict], guides: list[dict] | None) -> tuple[str, float, float] | None:
    """(quarter, guided value, guided YoY) for the latest guide whose quarter
    has no actual yet and whose same quarter a year earlier is recorded.
    None when there is nothing forward-looking to judge. Once the actual for
    a guided quarter lands, the guide is ignored -- the actual rules."""
    if not guides:
        return None
    actual = {r["quarter"].upper(): float(r["value"]) for r in readings}
    pending = [g for g in guides if g["quarter"].upper() not in actual]
    if not pending:
        return None
    g = max(pending, key=lambda g: _sort_key(g["quarter"]))
    prior = actual.get(prior_year_label(g["quarter"].upper()))
    if not prior:
        return None
    return g["quarter"].upper(), float(g["value"]), float(g["value"]) / prior - 1.0


def derive_state(readings: list[dict], guides: list[dict] | None = None,
                 kind: str = "level", sequential: bool = False) -> tuple[str, str]:
    """Walks the readings in order and returns (state, detail).

    HOLD until a quarter prints YoY < 0 (eroding -> CUT). From CUT, two
    consecutive YoY > 0 quarters -> REQUALIFIED, which only re-opens the
    entry test; a later YoY < 0 drops it back to CUT. Quarters with no YoY
    pair are skipped, never treated as either sign.

    sequential (2027-01-02, level kind only, opt-in per entry): a quarter that
    prints BELOW the quarter before it (an unusual decline -- see seq_decline)
    is also CUT, and a pending guide below the latest actual is CUT a quarter
    early. Tested: after such a decline fast growers lagged SPY by a median
    4.4pp over 12 months, in all three sub-periods, even with the clock started
    only once the decline was reported (MEMORY.md). Opted in only where the
    observable is revenue (what was tested), not backlog.
    """
    state = HOLD
    streak = 0
    latest = None
    seq_on = sequential and kind == "level"
    by_q = {r["quarter"].upper(): float(r["value"]) for r in readings}
    seq_hit = None
    for label, value, yoy in yoy_series(readings, kind):
        dq = seq_decline(by_q, label) if seq_on else None
        if dq is not None:
            state, streak, seq_hit = CUT, 0, (label, value, dq)
            latest = (label, value, yoy)
            continue
        if yoy is None:
            continue
        latest = (label, value, yoy)
        if yoy < 0:
            state, streak, seq_hit = CUT, 0, None
        elif state == CUT:
            streak += 1
            if streak >= CONSTRUCTIVE_QUARTERS:
                state = REQUALIFIED
    # Forward rule (2026-11-04, validated in MEMORY.md): management guiding
    # the NEXT quarter below the same quarter a year earlier is the same
    # thesis break, a quarter early. A slower-but-positive guide is not.
    fwd = guided_yoy(readings, guides)
    if fwd and fwd[2] < 0 and state != CUT:
        q, v, y = fwd
        return CUT, f"{q} GUIDED: {v:g} ({y:+.0%} YoY) -- forward rule"
    if seq_on and guides and state != CUT:
        pend = [g for g in guides if g["quarter"].upper() not in by_q]
        if pend:
            g = max(pend, key=lambda g: _sort_key(g["quarter"]))
            gq = g["quarter"].upper()
            dq = seq_decline(by_q, gq, float(g["value"]))
            if dq is not None:
                return CUT, f"{gq} GUIDED: {float(g['value']):g} ({dq:+.0%} vs {prev_label(gq)}) -- sequential rule"
    if state == CUT and seq_hit is not None and latest and latest[0] == seq_hit[0]:
        label, value, dq = seq_hit
        return state, f"{label}: {value:g} ({dq:+.0%} vs {prev_label(label)}) -- sequential rule"
    if latest is None:
        return state, "no YoY pair recorded yet"
    label, value, yoy = latest
    if kind == "growth":
        return state, f"{label}: {value:+g}% YoY"
    return state, f"{label}: {value:g} ({yoy:+.0%} YoY)"


def entry_state(entry: dict) -> tuple[str, str]:
    """derive_state for a config entry, honouring its `kind`.

    An entry may carry a SECOND observable (`observable2` / `readings2` /
    `kind2`, 2026-11-28, Visa net revenue next to payments volume): either
    series printing CUT makes the holding CUT -- each guards a different way
    the thesis breaks. The detail shows both."""
    seq = str(entry.get("sequential", "")).lower() == "true"
    s1, d1 = derive_state(entry.get("readings", []), entry.get("guides"), entry.get("kind", "level"), seq)
    if not entry.get("readings2"):
        return s1, d1
    s2, d2 = derive_state(entry["readings2"], None, entry.get("kind2", "level"))
    tag = entry.get("short2", "second")
    detail = f"{d1} | {tag}: {d2}"
    for s in (CUT, REQUALIFIED):
        if s in (s1, s2):
            return s, detail
    return HOLD, detail


def record_reading(ticker: str, quarter: str, value: float,
                   path: Path = CONFIG_PATH, series: str = "readings") -> tuple[str, str]:
    """Appends (or overwrites, same quarter) one reading and rewrites the
    file. Returns the derived (state, detail) so the CLI can print it."""
    parse_quarter(quarter)  # validate before touching the file
    cfg = load_config(path)
    if ticker not in cfg or ticker == "exemptions":
        raise KeyError(f"{ticker} has no Sightline entry in {path}")
    readings = [r for r in cfg[ticker].get(series, [])
                if r["quarter"].upper() != quarter.upper()]
    readings.append({"quarter": quarter.upper(), "value": float(value)})
    cfg[ticker][series] = sorted(readings, key=lambda r: _sort_key(r["quarter"]))
    _write(cfg, path)
    return entry_state(cfg[ticker])


def record_guide(ticker: str, quarter: str, value: float,
                 path: Path = CONFIG_PATH) -> tuple[str, str]:
    """Appends (or overwrites, same quarter) one management guide for a
    future quarter. Same file, same rewrite as record_reading."""
    parse_quarter(quarter)
    cfg = load_config(path)
    if ticker not in cfg or ticker == "exemptions":
        raise KeyError(f"{ticker} has no Sightline entry in {path}")
    guides = [g for g in cfg[ticker].get("guides", []) if g["quarter"].upper() != quarter.upper()]
    guides.append({"quarter": quarter.upper(), "value": float(value)})
    cfg[ticker]["guides"] = sorted(guides, key=lambda g: _sort_key(g["quarter"]))
    _write(cfg, path)
    return entry_state(cfg[ticker])


def save_auto_state(ticker: str, accession: str, status: str,
                    path: Path = CONFIG_PATH) -> None:
    """Persists sightline_reader's last-seen filing + outcome so the daily
    run can skip filings it has already handled."""
    cfg = load_config(path)
    cfg[ticker]["auto_last_accession"] = accession
    cfg[ticker]["auto_last_status"] = status
    _write(cfg, path)


def _escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def _write(cfg: dict, path: Path) -> None:
    # Keep the leading comment block intact -- it's the human-facing spec.
    header = ""
    if path.exists():
        text = path.read_text(encoding="utf-8")
        m = re.search(r"^\[", text, re.M)
        if m and m.start() > 0:
            header = text[: m.start()].rstrip() + "\n"
    lines = [header]
    for ticker, entry in cfg.items():
        if ticker == "exemptions":
            continue
        lines.append(f"[{ticker}]")
        for k in ("name", "observable", "unit", "kind", "eroding",
                  "observable2", "short2", "kind2", "eroding2", "constructive", "cadence", "action",
                  "reader", "report_lag_days", "sequential",
                  "auto_last_accession", "auto_last_status"):
            if k in entry:
                lines.append(f'{k:<12} = "{_escape(entry[k])}"')
        lines.append("")
        for r in entry.get("readings", []):
            lines.append(f"[[{ticker}.readings]]")
            lines.append(f'quarter = "{r["quarter"]}"')
            lines.append(f"value   = {float(r['value']):g}")
            lines.append("")
        for r in entry.get("readings2", []):
            lines.append(f"[[{ticker}.readings2]]")
            lines.append(f'quarter = "{r["quarter"]}"')
            lines.append(f"value   = {float(r['value']):g}")
            lines.append("")
        for g in entry.get("guides", []):
            lines.append(f"[[{ticker}.guides]]")
            lines.append(f'quarter = "{g["quarter"]}"')
            lines.append(f"value   = {float(g['value']):g}")
            lines.append("")
    if "exemptions" in cfg:
        lines.append("# Holdings Sightline does NOT govern. Stated explicitly so an absent entry")
        lines.append("# reads as a decision, not a gap.")
        lines.append("")
        for name, ex in cfg["exemptions"].items():
            lines.append(f"[exemptions.{name}]")
            lines.append(f'reason = "{_escape(ex["reason"])}"')
            lines.append("")
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


# ── Manual readers (2026-12-19, Saab) ────────────────────────────────────────
# An entry with reader = "manual" has no automatic reader (Saab is not on
# EDGAR), so nothing would ever notice a missing quarter. report_lag_days
# ("Q1,Q2,Q3,Q4" days after calendar quarter end by which the report is out)
# turns that into a dated expectation: once a report should be out and its
# quarter is not recorded, the reading is DUE. Calendar quarters only.

def _quarter_end(year: int, q: int) -> dt.date:
    return dt.date(year, 12, 31) if q == 4 else dt.date(year, 3 * q + 1, 1) - dt.timedelta(days=1)


def _step(year: int, q: int, n: int) -> tuple[int, int]:
    i = year * 4 + (q - 1) + n
    return i // 4, i % 4 + 1


def reading_due(entry: dict, today: dt.date | None = None) -> tuple[str, str] | None:
    """(status, detail) for a manual-reader entry, None for any other.

    status is DUE when the latest quarter whose report should be out by
    `today` has no reading, else OK. The detail names the quarter, the date
    its report was expected by and the command to record it."""
    if entry.get("reader") != "manual":
        return None
    today = today or dt.date.today()
    lags = [int(x) for x in str(entry.get("report_lag_days", "30,30,30,45")).split(",")]
    y, q = today.year, (today.month - 1) // 3 + 1
    y, q = _step(y, q, -1)
    while _quarter_end(y, q) + dt.timedelta(days=lags[q - 1]) > today:
        y, q = _step(y, q, -1)
    expected = f"{y}Q{q}"
    have = {r["quarter"].upper() for r in entry.get("readings", [])}
    latest = max(have, key=_sort_key) if have else None
    if latest is None or _sort_key(latest) < (y, q):
        by = _quarter_end(y, q) + dt.timedelta(days=lags[q - 1])
        return "DUE", (f"{expected} report expected by {by.isoformat()}, not recorded -- "
                       f"python record_sightline.py {{ticker}} {expected} <{entry.get('unit', 'value')}>")
    ny, nq = _step(y, q, 1)
    nby = _quarter_end(ny, nq) + dt.timedelta(days=lags[nq - 1])
    return "OK", f"up to date through {expected}; next {ny}Q{nq} report expected by {nby.isoformat()}"


def format_dashboard_lines(cfg: dict | None = None,
                           auto_lines: dict[str, str] | None = None,
                           today: dt.date | None = None) -> list[str]:
    """The block fi_tracker.py prints. Field labels are what
    check_signal_changes.py greps, so keep them stable. `auto_lines` is
    sightline_reader's per-ticker 'Auto-read' text, if it ran."""
    cfg = cfg if cfg is not None else load_config()
    auto_lines = auto_lines or {}
    out = ["  Sightline  [hold-or-cut only -- never resizes]"]
    for ticker, entry in cfg.items():
        if ticker == "exemptions":
            continue
        state, detail = entry_state(entry)
        out.append(f"    {ticker} ({entry.get('name', ticker)})")
        out.append(f"      Observable : {entry['observable']}")
        out.append(f"      Latest     : {detail}")
        out.append(f"      State      : {state}")
        out.append(f"      Eroding    : {entry['eroding']}")
        if entry.get("observable2"):
            out.append(f"      Also       : {entry['observable2']} -- {entry.get('eroding2', '')}")
        out.append(f"      Action     : {entry['action']}")
        due = reading_due(entry, today)
        if due:
            out.append(f"      Reading    : {due[0]} -- {due[1].replace('{ticker}', ticker)}")
        if ticker in auto_lines:
            out.append(f"      Auto-read  : {auto_lines[ticker]}")
    for name, ex in cfg.get("exemptions", {}).items():
        out.append(f"    {name}: EXEMPT -- {ex['reason']}")
    return out
