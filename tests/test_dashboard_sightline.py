"""Sightline section of the dashboard: the 'must beat' number is the same
quarter a year earlier (YoY < 0 is the CUT rule), and room is measured from
the latest reading."""
import build_dashboard as b


def test_next_label_keeps_prefix_and_rolls_year():
    assert b._next_label("FY26Q4") == "FY27Q1"
    assert b._next_label("2026Q3") == "2026Q4"


def test_level_threshold_is_year_earlier_reading():
    r = [{"quarter": q, "value": v} for q, v in
         [("2025Q3", 202.408), ("2025Q4", 274.532), ("2026Q3", 364.2)]]
    c = b._series_card(r, "level")
    assert c["next_q"] == "2026Q4" and c["threshold"] == 274.532
    assert c["room_pct"] == round((274.532 / 364.2 - 1) * 100, 1)


def test_guide_for_next_quarter_is_shown_against_threshold():
    r = [{"quarter": "FY26Q1", "value": 8.4}, {"quarter": "FY26Q4", "value": 22.3}]
    c = b._series_card(r, "level", [{"quarter": "FY27Q1", "value": 26.0}])
    assert c["threshold"] == 8.4 and c["guide"] == 26.0 and c["guide_yoy"] == 209.5


def test_growth_kind_cuts_below_zero():
    c = b._series_card([{"quarter": "2026Q3", "value": 9.0}], "growth")
    assert c["threshold"] == 0.0 and c["room_pp"] == 9.0


def test_live_cards_cover_every_held_equity_and_are_public_safe():
    cards = {c["ticker"]: c for c in b.sightline_cards()}
    assert {"AVGO", "LLY", "V", "SAAB"} <= set(cards)
    assert all(c["state"] in ("HOLD", "CUT", "REQUALIFIED") for c in cards.values())
    assert cards["SAAB"]["reading"]["status"] in ("OK", "DUE")
    assert "{ticker}" not in cards["SAAB"]["reading"]["detail"]
