"""The live checker must not use later prices, must not change a call and must not count a late one."""
import csv
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import live_day_check as live                                                 # noqa: E402


def weekdays(count: int, end: date) -> list:
    found, day = [], end
    while len(found) < count:
        if day.weekday() < 5:
            found.append(day)
        day -= timedelta(days=1)
    return found[::-1]


@pytest.fixture
def places(tmp_path):
    p = live.Places(tmp_path)
    p.nifty.parent.mkdir(parents=True)
    (tmp_path / "docs").mkdir()
    days = weekdays(80, date(2026, 11, 30))                      # Monday
    for path, value in ((p.nifty, lambda i: 20000 + i), (p.vix, lambda i: 15.0)):
        with open(path, "w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["datetime", "open", "high", "low", "close", "volume"])
            for i, d in enumerate(days):
                v = value(i)
                writer.writerow([d.isoformat(), v, v, v, v, 0])
    return p


def at(day: int, hour: int, minute: int = 0, month: int = 12) -> datetime:
    return datetime(2026, month, day, hour, minute, tzinfo=live.INDIA)


GOOD = {"open": 20080.0, "high": 20500.0, "low": 20050.0, "close": 20400.0, "vix_close": 18.0}


def test_a_call_before_the_open_counts_and_never_names_a_direction(places):
    call = live.make_call(places, date(2026, 12, 1), at(1, 8))
    assert call["counted"] == "yes" and call["size_warning"] == "none" and call["direction_today"] == "not known"
    with pytest.raises(live.Refused):
        live.make_call(places, date(2026, 12, 1), at(1, 8, 30))
    assert len(live.read_rows(places.calls)) == 1


def test_a_late_call_is_not_counted_and_a_past_day_is_refused(places):
    assert live.make_call(places, date(2026, 12, 1), at(1, 9, 15))["counted"].startswith("no")
    with pytest.raises(live.Refused):
        live.make_call(places, date(2026, 11, 30), at(1, 8))


def test_missing_days_stop_the_call_until_confirmed(places):
    with pytest.raises(live.Refused, match="Missing weekdays: 2026-12-01"):
        live.make_call(places, date(2026, 12, 2), at(2, 8))
    call = live.make_call(places, date(2026, 12, 2), at(2, 8), closed_confirmed=True)
    assert call["closed_days_confirmed"] == "2026-12-01"


def test_typed_days_are_checked_and_not_replaced(places):
    with pytest.raises(live.Refused, match="not finished"):
        live.add_prices(places, date(2026, 12, 1), GOOD, at(1, 11))
    with pytest.raises(live.Refused, match="do not fit"):
        live.add_prices(places, date(2026, 12, 1), {**GOOD, "high": 20000.0}, at(1, 16))
    with pytest.raises(live.Refused, match="15%"):
        live.add_prices(places, date(2026, 12, 1), {k: v * 2 for k, v in GOOD.items()}, at(1, 16))
    live.add_prices(places, date(2026, 12, 1), GOOD, at(1, 16))
    with pytest.raises(live.Refused, match="already saved"):
        live.add_prices(places, date(2026, 12, 1), GOOD, at(1, 17))


def test_the_warning_uses_only_earlier_days_and_scoring_comes_after(places):
    before = live.make_call(places, date(2026, 12, 1), at(1, 8))
    assert live.outcomes(places) == []
    live.add_prices(places, date(2026, 12, 1), GOOD, at(1, 16))
    scored = live.outcomes(places)
    assert len(scored) == 1 and scored[0]["big"] and scored[0]["size_warning"] == before["size_warning"] == "none"
    following = live.make_call(places, date(2026, 12, 2), at(2, 8))
    assert following["size_warning"] == "strong"              # VIX 15 to 18 is up 20%
    assert "too early to judge" in live.build_page(scored, live.read_rows(places.calls))


def test_levels_and_opening_note():
    bars = [{"day": str(i), "close": 100.0, "vix": 15.0} for i in range(70)]
    assert live.work_out(bars)["size_warning"] == "none"
    assert live.work_out(bars[:-1] + [{**bars[-1], "close": 98.9}])["size_warning"] == "take care"
    assert live.work_out(bars[:-1] + [{**bars[-1], "vix": 25.0}])["size_warning"] == "strong"
    with pytest.raises(live.Refused):
        live.work_out(bars[:-1] + [{**bars[-1], "vix": None}])
    assert "WEAK START" in live.opening_note("bullish", 100, 99.4)
    assert "WEAK START" not in live.opening_note("sideways", 100, 99.0)


def test_the_pass_mark_waits_for_enough_days_and_then_decides():
    def made(count, warned_big, quiet_big):
        return [{"size_warning": "strong" if i % 3 == 0 else "none",
                 "big": (i % 30 < warned_big * 30) if i % 3 == 0 else (i % 10 < quiet_big * 10)} for i in range(count)]
    assert live.judge(made(90, 0.9, 0.1))["verdict"] == "too early to judge"
    assert live.judge(made(150, 0.9, 0.1), shuffles=200)["verdict"] == "PASSED"
    same = [{"size_warning": "strong" if i % 3 == 0 else "none", "big": i % 4 == 0} for i in range(150)]
    assert live.judge(same, shuffles=200)["verdict"] == "FAILED"
