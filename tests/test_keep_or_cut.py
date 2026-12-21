import build_dashboard as bd


def test_status_needs_two_warnings_at_both_reads_to_trim():
    assert bd.kc_status(2, 2) == "Trim"
    assert bd.kc_status(3, 2) == "Trim"
    assert bd.kc_status(2, 1) == "Watch"      # first quarter with two warnings is only a watch
    assert bd.kc_status(1, 0) == "Watch"
    assert bd.kc_status(0, 3) == "Keep"       # cleared now
    assert bd.kc_status(0, 0) == "Keep"


def test_warning_levels_are_the_documented_ones():
    assert (bd.KC_CORR, bd.KC_CAPTURE) == (0.5, 0.5)
