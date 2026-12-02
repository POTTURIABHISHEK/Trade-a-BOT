"""The day list must use only what was known before each day opened."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import list_day_types as day_types                                            # noqa: E402


def label(day, kind):
    return {"day": day, "direction_gaps_not_checked": kind, "direction_strict": "unclear"}


LABELS = [label("2021-12-31", "bullish"), label("2022-01-03", "bearish"), label("2022-01-04", "sideways")]
NIFTY = {"2021-12-31": (99.0, 100.0), "2022-01-03": (101.0, 99.0), "2022-01-04": (99.0, 105.0)}


def test_each_day_takes_the_previous_days_label():
    rows = day_types.label_days(LABELS, NIFTY, 0.5)
    assert [(r["day"], r["type_before_open"]) for r in rows] == [("2022-01-03", "bullish"), ("2022-01-04", "bearish")]


def test_todays_close_changes_nothing_known_before_entry():
    changed = dict(NIFTY, **{"2022-01-04": (99.0, 50.0)})
    first, second = (day_types.label_days(LABELS, prices, 0.5)[1] for prices in (NIFTY, changed))
    for name in ("type_before_open", "strict_type_before_open", "opening", "gap_percent"):
        assert first[name] == second[name]
    assert first["after_close_open_to_close_percent"] != second["after_close_open_to_close_percent"]


def test_opening_gap_and_missing_price():
    rows = day_types.label_days(LABELS, NIFTY, 0.5)
    assert [r["opening"] for r in rows] == ["gap up", "flat"]
    without = {k: v for k, v in NIFTY.items() if k != "2022-01-03"}
    assert [r["opening"] for r in day_types.label_days(LABELS, without, 0.5)] == ["unknown", "unknown"]


def test_page_lists_days_without_any_strategy_result():
    page = day_types.build_page(day_types.label_days(LABELS, NIFTY, 0.5))
    assert "| 2022-01 | 3 |" in page and "No strategy result is used here." in page


def test_high_volatility_uses_only_earlier_vix_and_comes_first():
    vix = {"2021-12-31": 15.0, "2022-01-03": 17.0, "2022-01-04": 40.0}      # 3 Jan rose 13%
    rows = day_types.label_days(LABELS, NIFTY, 0.5, vix)
    assert [r["type_before_open"] for r in rows] == ["bullish", "high volatility"]   # 4 Jan's own 40 is not used
    assert rows[0]["vix_figures_missing"] and not rows[1]["vix_figures_missing"]
    assert rows[1]["trend_before_open"] == "bearish"
    assert day_types.high_volatility({"b": 25.0}, "b", None) is True


def test_reversal_is_marked_only_on_bullish_days_that_fell_enough():
    fell = {"2022-01-03": 100.0, "2022-01-04": 90.0}                        # the opens were 101 and 99
    rows = day_types.label_days(LABELS, NIFTY, 0.5, lows=fell)
    assert [r["reversed_during_day"] for r in rows] == [True, False]
    assert not day_types.label_days(LABELS, NIFTY, 0.5, lows={"2022-01-03": 100.9})[0]["reversed_during_day"]
