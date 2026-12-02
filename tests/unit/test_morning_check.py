"""The 9:45 check must use only earlier minutes for its facts and only later minutes for its answer."""
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / name) for name in ("src", "backtesting", "tools", "research_day_types")]

import run_morning_check as morning                                           # noqa: E402

INDIA = timezone(timedelta(hours=5, minutes=30))


class Candle(NamedTuple):
    time: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


def day_of(early_step: float, late_step: float, start: float = 100.0) -> list:
    """Minutes from 9:15 to 15:20: a steady step before 9:45, another after."""
    price, found = start, []
    first = datetime(2022, 3, 1, 9, 15, tzinfo=INDIA)
    for n in range(366):
        step = early_step if n < 30 else late_step
        found.append(Candle(first + timedelta(minutes=n), price, price + abs(step), price - abs(step), price + step, 1000))
        price += step
    return found


def test_facts_ignore_everything_from_945_on():
    one, other = day_of(0.05, 0.01), day_of(0.05, -0.09)
    assert morning.share_before(one, 0.01, 2.0) == morning.share_before(other, 0.01, 2.0)
    assert morning.share_after(one) > 0 > morning.share_after(other)


def test_the_answer_ignores_everything_before_945():
    base = day_of(0.05, 0.01)
    changed = [c._replace(open=500, high=600, low=400, close=550) if c.time.time() < morning.KNOWN_AT else c for c in base]
    assert morning.share_after(changed) == morning.share_after(base)
    assert abs(morning.share_after(base) - (base[360].open / base[30].open - 1) * 100) < 1e-9


def test_a_rising_morning_says_up_on_each_matching_fact():
    shares = [SimpleNamespace(candles=day_of(0.05, -0.01), gap=0.01, volume_ratio=2.0) for _ in range(160)]
    record = morning.day_record(shares)
    said = morning.signals(record)
    assert all(said[k] == "up" for k in ("A", "B", "C", "D", "E1", "F", "G", "H")) and said["E2"] is None
    assert morning.answer(record["rest"]) == "down"
    assert morning.day_record(shares[:149]) is None


def test_gap_that_turned_and_a_quiet_morning():
    record = {"above_open": 0.5, "above_previous": 0.5, "above_vwap": 0.5, "move": -0.4, "place": 0.5, "gap": 0.6,
              "volume": 1.0, "rest": 0.0}
    said = morning.signals(record)
    assert said["E2"] == "down" and said["E1"] is None and said["C"] == "down"
    assert said["D"] is None and said["G"] is None and said["H"] is None and said["A"] is None


def made(follow: float, check_follow: float):
    """Rows where "A says up" comes on every third day and the answer is up with the given chance on those days."""
    rows = []
    for year, chance in (("2022", follow), ("2023", follow), ("2024", check_follow)):
        said = 0
        for n in range(240):
            day = (date(int(year), 1, 1) + timedelta(days=n)).isoformat()
            signal = (n * 7) % 11 < 4
            if signal:
                said += 1
                up = (said * chance) % 1 >= 1 - chance - 1e-9
            else:
                up = n % 3 == 0
            rows.append((day, {c: ("up" if signal and c == "A" else None) for c in morning.NAMES}, 0.8 if up else -0.8))
    return rows


def test_a_real_repeating_link_passes_and_a_vanishing_one_fails_the_check():
    good = morning.judge(made(0.9, 0.9), "A", "up", shuffles=200)
    assert good["passed_find"] and good["passed"] and good["find"]["difference"] > 0.2
    gone = morning.judge(made(0.9, 0.33), "A", "up", shuffles=200)
    assert gone["passed_find"] and not gone["passed"]


def test_no_link_does_not_pass_and_the_page_says_so():
    rows = made(0.34, 0.34)
    result = morning.judge(rows, "A", "up", shuffles=200)
    assert not result["passed_find"] and result["check"] is None
    page = morning.build_page(rows, [result])
    assert "0 of 1 questions passed" in page and "Not used: nothing passed" in page
