"""Sequential rule (2027-01-02): a quarter below the one before it is CUT,
unless the same transition a year earlier was also a dip (seasonal)."""
import sightline as sl


def R(pairs):
    return [{"quarter": q, "value": v} for q, v in pairs]


GROW = [("FY25Q1", 4.1), ("FY25Q2", 4.4), ("FY25Q3", 5.2), ("FY25Q4", 6.5),
        ("FY26Q1", 8.4), ("FY26Q2", 10.8), ("FY26Q3", 16.7), ("FY26Q4", 22.3)]


def test_prev_label():
    assert sl.prev_label("FY27Q1") == "FY26Q4"
    assert sl.prev_label("2026Q3") == "2026Q2"


def test_off_by_default_and_growth_holds():
    assert sl.derive_state(R(GROW), None, "level", True)[0] == sl.HOLD
    dip = GROW + [("FY27Q1", 21.0)]                     # +150% YoY but below FY26Q4
    assert sl.derive_state(R(dip), None, "level")[0] == sl.HOLD
    st, det = sl.derive_state(R(dip), None, "level", True)
    assert st == sl.CUT and "sequential" in det and "FY26Q4" in det


def test_seasonal_dip_is_not_a_signal():
    r = R([("2024Q4", 10), ("2025Q1", 9), ("2025Q2", 11), ("2025Q3", 12),
           ("2025Q4", 13), ("2026Q1", 12)])              # Q4->Q1 dipped last year too
    by_q = {x["quarter"]: x["value"] for x in r}
    assert sl.seq_decline(by_q, "2026Q1") is None        # seasonal: skipped
    assert sl.seq_decline(by_q, "2025Q1") is not None    # no year-earlier pair: counts
    assert sl.derive_state(r, None, "level", True)[0] != sl.CUT


def test_guide_below_latest_is_cut_a_quarter_early():
    g = [{"quarter": "FY27Q1", "value": 21.5}]
    st, det = sl.derive_state(R(GROW), g, "level", True)
    assert st == sl.CUT and "GUIDED" in det and "sequential" in det
    assert sl.derive_state(R(GROW), [{"quarter": "FY27Q1", "value": 26}], "level", True)[0] == sl.HOLD


def test_two_clean_quarters_requalify():
    r = GROW + [("FY27Q1", 21.0), ("FY27Q2", 23.0), ("FY27Q3", 25.0)]
    assert sl.derive_state(R(r), None, "level", True)[0] == sl.REQUALIFIED


def test_live_config_opt_in_is_revenue_only():
    cfg = sl.load_config()
    assert cfg["AVGO"].get("sequential") == "true" and cfg["LLY"].get("sequential") == "true"
    assert "sequential" not in cfg["SAAB"]               # backlog was not tested
    assert all(sl.entry_state(cfg[t])[0] == sl.HOLD for t in ("AVGO", "LLY", "V", "SAAB"))


def test_write_round_trip_keeps_flag(tmp_path):
    cfg = sl.load_config()
    p = tmp_path / "s.toml"
    sl._write(cfg, p)
    assert sl.load_config(p)["AVGO"]["sequential"] == "true"
