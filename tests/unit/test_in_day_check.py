"""In-day check (docs/IN_DAY_CHECK_PLAN.md): fixed thresholds, counted only near a checkpoint, first call final."""
import csv
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import in_day_check as inday                                                  # noqa: E402
import live_day_check as live                                                 # noqa: E402

PREVIOUS = 20079.0                                    # last saved close (30 Nov 2026) in the fixture


@pytest.fixture
def places(tmp_path):
    p = live.Places(tmp_path)
    p.nifty.parent.mkdir(parents=True)
    days, day = [], date(2026, 11, 30)
    while len(days) < 80:
        if day.weekday() < 5:
            days.append(day)
        day -= timedelta(days=1)
    for path, value in ((p.nifty, lambda i: 20000 + i), (p.vix, lambda i: 15.0)):
        with open(path, "w", newline="") as handle:
            w = csv.writer(handle)
            w.writerow(["datetime", "open", "high", "low", "close", "volume"])
            for i, d in enumerate(days[::-1]):
                v = value(i)
                w.writerow([d.isoformat(), v, v, v, v, 0])
    return p


def at(hour, minute, day=1):
    return datetime(2026, 12, day, hour, minute, tzinfo=live.INDIA)


def price(move_percent):
    return PREVIOUS * (1 + move_percent / 100)


def test_thresholds_match_the_written_table():
    table = {"10:15": 0.89, "11:15": 0.83, "12:15": 0.76, "13:15": 0.67, "14:15": 0.57, "15:15": 0.39}
    for cp, bull in table.items():
        assert round(inday.BAND + inday.need(time.fromisoformat(cp)), 2) == bull
    assert round(inday.BAND - inday.need(time(15, 15)), 2) == 0.11
    assert inday.decide(0.90, time(10, 15)) == "bullish"
    assert inday.decide(-0.90, time(10, 15)) == "bearish"
    assert inday.decide(0.80, time(10, 15)) == "wait"
    assert inday.decide(0.0, time(14, 15)) == "wait"          # sideways only possible at 15:15
    assert inday.decide(0.05, time(15, 15)) == "sideways"


def test_counted_only_within_ten_minutes_and_not_before_first_checkpoint(places):
    with pytest.raises(live.Refused):
        inday.record(places, price(1.0), at(10, 0))
    late = inday.record(places, price(0.1), at(10, 40))
    assert late["checkpoint"] == "10:15" and late["counted"].startswith("no")
    ok = inday.record(places, price(0.1), at(11, 20))
    assert ok["checkpoint"] == "11:15" and ok["counted"] == "yes" and ok["result"] == "wait"
    with pytest.raises(live.Refused):
        inday.record(places, price(0.1), at(11, 22))           # same checkpoint twice
    with pytest.raises(live.Refused):
        inday.record(places, price(0.1), at(15, 31))           # market closed


def test_first_call_is_final_and_scored_against_the_close(places):
    call = inday.record(places, price(1.0), at(12, 16))
    assert call["result"] == "bullish"
    with pytest.raises(live.Refused):
        inday.record(places, price(-2.0), at(13, 16))
    assert inday.outcomes(places)["scored"] == []               # day's prices not saved yet
    live.add_prices(places, date(2026, 12, 1), {"open": 20100.0, "high": 20400.0, "low": 20090.0,
                                                "close": price(0.6), "vix_close": 15.0}, at(16, 0))
    found = inday.outcomes(places)
    assert len(found["scored"]) == 1 and found["scored"][0]["right"] and found["checked_days"] == 1
    assert "too early" in inday.judge(found)["verdict"]


def test_missing_previous_day_stops_the_check(places):
    with pytest.raises(live.Refused, match="missing days"):
        inday.record(places, price(1.0), at(10, 16, day=2))     # 1 Dec not typed


def test_pass_mark_needs_100_calls_and_95_right():
    make = lambda right: {"scored": [{"right": i < right} for i in range(100)], "checked_days": 200}
    assert inday.judge(make(95))["verdict"] == "PASSED"
    assert inday.judge(make(94))["verdict"] == "FAILED"
    assert inday.judge({"scored": [{"right": True}] * 100, "checked_days": 400})["verdict"] == "FAILED"  # 25% called
