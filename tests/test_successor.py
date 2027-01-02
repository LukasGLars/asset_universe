import numpy as np, pandas as pd
import successor as s


def _px(rets, start="2021-01-01"):
    idx = pd.bdate_range(start, periods=len(rets))
    return pd.Series(100 * np.cumprod(1 + np.asarray(rets)), index=idx)


def _frame(n=600, seed=0):
    rng = np.random.default_rng(seed)
    ai = rng.normal(.001, .02, n)
    f = pd.DataFrame({"Broadcom": _px(ai), "Visa": _px(rng.normal(.0004, .01, n)),
                      "Eli Lilly": _px(rng.normal(.0005, .012, n))})
    return f, ai, rng


T = {"Broadcom": .3, "Visa": .3, "Eli Lilly": .3, "Reactor Core Cash": .1}


def test_checks_are_not_worse_on_all_three():
    base = {"ret": .5, "mdd": -.2, "corr": .6}
    assert all(s.passes({"ret": .6, "mdd": -.1, "corr": .5}, base).values())
    assert not s.passes({"ret": .6, "mdd": -.1, "corr": .7}, base)["correlation"]
    assert not s.passes({"ret": .4, "mdd": -.1, "corr": .5}, base)["return"]
    assert not s.passes({"ret": .6, "mdd": -.3, "corr": .5}, base)["drawdown"]


def test_broadcom_lookalike_fails_correlation_even_if_it_returns_more():
    f, ai, rng = _frame()
    clone = _px(ai * 1.1 + .0008 + rng.normal(0, .002, len(ai)))      # Broadcom twin, higher return
    res = s.evaluate(f, T, {}, {"Twin": clone}, start="2021-01-01")
    row = res["Visa"]["rows"][0]
    assert row["checks"]["return"] and not row["checks"]["correlation"]
    assert res["Visa"]["successor"] is None


def test_better_uncorrelated_name_is_chosen():
    f, ai, rng = _frame()
    calm = _px(rng.normal(.002, .005, len(ai)))                         # steady, uncorrelated, high return
    res = s.evaluate(f, T, {}, {"Calm": calm}, start="2021-01-01")
    assert res["Visa"]["successor"] == "Calm"


def test_candidate_must_pass_its_own_sightline_and_floor():
    rows = [{"quarter": f"{y}Q{q}", "value": v} for (y, q), v in
            zip([(2024, q) for q in range(1, 5)] + [(2025, q) for q in range(1, 5)], [10, 10, 10, 10, 11, 11, 11, 11])]
    assert s.candidate_ok({"readings": rows, "floor_growth_pct": 5})
    assert not s.candidate_ok({"readings": rows, "floor_growth_pct": 20})     # rolling +10% < floor
    assert not s.candidate_ok({"readings": rows[:-1] + [{"quarter": "2025Q4", "value": 9}]})   # YoY < 0 -> CUT
    assert not s.candidate_ok({})
