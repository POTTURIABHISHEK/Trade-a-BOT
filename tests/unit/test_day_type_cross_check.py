"""Checks the day-type cross-check's definitions with made-up days."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import cross_check_day_types as cross                                         # noqa: E402


def test_second_working_of_the_direction_rules():
    assert cross.direction_again([100 + i for i in range(70)]) == "bullish"
    assert cross.direction_again([200 - i for i in range(70)]) == "bearish"
    assert cross.direction_again([100 + (i % 2) for i in range(70)]) == "sideways"
    assert cross.direction_again([100.0] * 59) == "unclear"
    assert cross.direction_again([100.0] * 69 + [130.0]) == "unclear"        # one day made the whole move


def test_held_and_reversed():
    assert [cross.ending(x) for x in (0.25, 0.24, -0.25)] == ["up", "flat", "down"]
    assert cross.verdict("bullish", "down", 1, 1) == "reversed" and cross.verdict("bearish", "down", 1, 1) == "held"
    assert cross.verdict("bullish", "flat", 1, 1) == "flat" and cross.verdict("sideways", "flat", 1, 1) == "held"
    assert cross.verdict("high volatility", "up", 2.0, 1.0) == "held"
    assert cross.verdict("high volatility", "up", 0.5, 1.0) == "did not hold"
    assert cross.verdict("unclear", "up", 1, 1) == "no expectation"


def rows(on_reversed: float, on_held: float, per_group: int = 100):
    out = []
    for year in ("2018", "2023"):
        for turned, share in ((True, on_reversed), (False, on_held)):
            out += [(year, turned, {"f": i < round(share * per_group)}) for i in range(per_group)]
    return out


def test_a_fact_equally_common_on_both_is_not_a_reason():
    assert not cross.compare(rows(0.80, 0.80), "f", shuffles=200)["accepted"]


def test_a_clear_repeated_difference_is_accepted_and_small_groups_are_not():
    assert cross.compare(rows(0.60, 0.20), "f", shuffles=200)["accepted"]
    small = cross.compare(rows(0.90, 0.10, per_group=20), "f", shuffles=200)
    assert not small["accepted"] and not small["enough"]


def test_a_difference_that_flips_between_periods_is_not_accepted():
    mixed = [r for r in rows(0.60, 0.20) if r[0] == "2018"] + [r for r in rows(0.20, 0.60) if r[0] == "2023"]
    assert not cross.compare(mixed, "f", shuffles=200)["accepted"]
