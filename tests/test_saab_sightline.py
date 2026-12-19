"""Saab in Sightline (2026-12-19): manual reader, reading-due line and alerts."""
import datetime as dt

import sightline
import sightline_reader as sr
from check_signal_changes import build_actionable_message, extract_fingerprint

D = dt.date


def _entry(readings, lags="30,30,30,45"):
    return {"name": "Saab", "observable": "backlog", "unit": "SEK bn", "eroding": "e",
            "constructive": "c", "cadence": "q", "action": "CUT: sell the full position",
            "reader": "manual", "report_lag_days": lags,
            "readings": [{"quarter": q, "value": v} for q, v in readings]}


def test_reading_due_only_for_manual_entries():
    assert sightline.reading_due({"readings": []}, D(2026, 12, 19)) is None


def test_reading_due_flips_on_the_report_deadline():
    e = _entry([("2025Q3", 200), ("2026Q3", 364)])
    assert sightline.reading_due(e, D(2027, 2, 13))[0] == "OK"      # Q4 + 45 d = 2027-02-14
    status, detail = sightline.reading_due(e, D(2027, 2, 14))
    assert status == "DUE" and "2026Q4" in detail and "2027-02-14" in detail
    assert "record_sightline.py {ticker} 2026Q4 <SEK bn>" in detail
    # Q1 deadline: 2027-03-31 + 30 d
    e2 = _entry([("2026Q4", 380)])
    assert sightline.reading_due(e2, D(2027, 4, 29))[0] == "OK"
    assert sightline.reading_due(e2, D(2027, 4, 30))[0] == "DUE"


def test_empty_history_is_due():
    assert sightline.reading_due(_entry([]), D(2026, 12, 19))[0] == "DUE"


def test_write_round_trips_reader_fields(tmp_path):
    p = tmp_path / "s.toml"
    sightline._write({"SAAB": _entry([("2025Q3", 200), ("2026Q3", 364)])}, p)
    back = sightline.load_config(p)["SAAB"]
    assert back["reader"] == "manual" and back["report_lag_days"] == "30,30,30,45"
    assert sightline.entry_state(back)[0] == "HOLD"


def _panel(q4_value=None, today=D(2026, 12, 19)):
    cfg = sightline.load_config()
    if q4_value is not None:
        cfg["SAAB"]["readings"] = cfg["SAAB"]["readings"] + [{"quarter": "2026Q4", "value": q4_value}]
    return "\n".join(sightline.format_dashboard_lines(cfg, today=today)) + "\n"


def test_saab_cut_alert_quotes_the_action():
    # 2025Q4 = 274.5, so 260 is YoY < 0
    subject, body = build_actionable_message(extract_fingerprint(_panel(300, D(2027, 2, 20))),
                                             extract_fingerprint(_panel(260, D(2027, 2, 20))))
    assert "Sightline SAAB CUT" in subject and "CUT: sell the full position" in body


def test_saab_reading_due_alert_fires_once():
    ok, due = extract_fingerprint(_panel(today=D(2027, 2, 13))), extract_fingerprint(_panel(today=D(2027, 2, 14)))
    assert ok["sightline_saab_reading"].startswith("OK") and due["sightline_saab_reading"].startswith("DUE")
    subject, body = build_actionable_message(ok, due)
    assert "Sightline SAAB reading due" in subject
    assert "python record_sightline.py SAAB 2026Q4 <SEK bn>" in body
    assert build_actionable_message(due, due) is None
    # recording the quarter clears it silently (DUE -> OK is not actionable)
    done = extract_fingerprint(_panel(380, D(2027, 2, 14)))
    assert done["sightline_saab_reading"].startswith("OK")
    assert build_actionable_message(due, done) is None


def test_other_tickers_unaffected_by_saab_block():
    fp = extract_fingerprint(_panel())
    assert fp["sightline_v_state"] == "HOLD" and fp["sightline_avgo_state"] == "HOLD"
    assert fp["sightline_saab_state"] == "HOLD" and "Order backlog" in fp["sightline_saab_observable"]


def test_live_config_has_saab_wired():
    e = sightline.load_config()["SAAB"]
    assert e["reader"] == "manual" and e["unit"] == "SEK bn"
    assert sightline.entry_state(e) == ("HOLD", "2026Q3: 364.2 (+80% YoY)")
    assert "SAAB" not in sr.PARSERS        # no EDGAR reader: the Reading line is the safeguard
