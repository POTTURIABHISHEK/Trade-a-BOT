"""Checks the day-label scorecard with made-up days."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import score_day_labels as card                                               # noqa: E402


def day(label, real, big=False, reversal=False):
    return {"day": "2022-01-03", "label": label, "real": real, "big": big, "reversal": reversal,
            "why": "other" if label == "unclear" else ""}


def test_real_nature():
    assert [card.real_direction(x) for x in (0.25, 0.1, -0.25)] == ["bullish", "sideways", "bearish"]
    assert card.real_reversal({"open": 100, "high": 100.2, "low": 99.0, "close": 100.1})
    assert card.real_reversal({"open": 100, "high": 101.0, "low": 99.9, "close": 99.95})
    assert not card.real_reversal({"open": 100, "high": 101.0, "low": 99.9, "close": 100.5})


def test_right_missed_and_guessing():
    days = [day("bullish", "bullish"), day("bullish", "bearish"), day("sideways", "bullish"), day("bearish", "bearish"),
            day("unclear", "bullish"), day("high volatility", "bearish", big=True)]
    s = card.score(days)
    assert (s["called"], s["right"]) == (4, 2)
    # labels given: 2 bullish, 1 sideways, 1 bearish; real on those days: 2 bullish, 2 bearish
    assert abs(s["guess"] - (2 * 2 + 1 * 2) / 16) < 1e-9
    assert s["per"]["bullish"]["really"] == 3 and s["per"]["bullish"]["found"] == 1
    assert s["per"]["bullish"]["went_to"]["unclear"] == 1
    page = card.build_page(days)
    assert "Right: 2 of 4 (50%)" in page and "profit" in page


def test_why_unclear():
    assert card.why_unclear([100.0] * 10) == "not enough price history yet"
    assert card.why_unclear([100.0] * 69 + [130.0]) == "one single day made most of the move"
