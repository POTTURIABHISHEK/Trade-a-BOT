"""Checks the NIFTY price check with made-up prices."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import check_index_prices as prices                                           # noqa: E402


def test_broken_rows():
    good = {"open": 100, "high": 101, "low": 99, "close": 100.5}
    assert not prices.broken(good)
    assert prices.broken({**good, "high": 100.2}) and prices.broken({**good, "low": 100.2})
    assert prices.broken({**good, "open": 0})


def test_call_put_level_uses_the_closest_pair():
    pairs = {100.0: {"CE": 7, "PE": 2}, 105.0: {"CE": 4, "PE": 4.5}, 110.0: {"CE": 1}}
    assert prices.parity(pairs) == 104.5 and prices.parity({100.0: {"CE": 1}}) is None


def test_a_wrong_close_is_found_and_no_days_is_not_a_pass():
    closes = {f"d{i}": 100.0 for i in range(200)}
    readings = dict(closes)
    assert prices.compare(closes, readings, 0.1)["passed"]
    readings.update({f"d{i}": 103.0 for i in range(3)})
    result = prices.compare(closes, readings, 0.1)
    assert not result["passed"] and len(result["outside"]) == 3
    assert not prices.compare(closes, {}, 0.1)["passed"]
