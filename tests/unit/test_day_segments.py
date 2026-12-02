"""The day segments must use only what was known before each day (or at the open)."""
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import segment_days as seg                                                    # noqa: E402

DAYS = [d for d in (date(2017, 1, 2) + timedelta(i) for i in range(60)) if d.weekday() < 5]
LABELS = [{"day": d.isoformat(), "direction_gaps_not_checked": "sideways", "volatility_gaps_not_checked": "normal"}
          for d in DAYS]
NIFTY = [{"day": d, "open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0} for d in DAYS]


def make(nifty=NIFTY, strength=None, vix=None):
    vix = {d.isoformat(): 15.0 for d in DAYS} if vix is None else vix
    return seg.build_rows(LABELS, nifty, vix, strength or {}, set())


def test_todays_prices_after_the_open_change_nothing_and_the_open_only_the_gap():
    target = DAYS[30]
    ordinary = {r["day"]: r for r in make()}[target.isoformat()]
    wild = [dict(b, high=500.0, low=1.0, close=300.0) if b["day"] >= target else b for b in NIFTY]
    changed = {r["day"]: r for r in make(wild, {target: "broad up"}, {**{d.isoformat(): 15.0 for d in DAYS},
                                                                       target.isoformat(): 90.0})}[target.isoformat()]
    assert changed == ordinary
    opened = [dict(b, open=101.0) if b["day"] == target else b for b in NIFTY]
    moved = {r["day"]: r for r in make(opened)}[target.isoformat()]
    assert moved["opening_gap"] == "gap up" and {k for k in moved if moved[k] != ordinary[k]} == {"opening_gap", "gap_percent"}


def test_time_closed():
    assert seg.closure(date(2024, 1, 2), date(2024, 1, 3)) == "one night"
    assert seg.closure(date(2024, 1, 5), date(2024, 1, 8)) == "normal weekend"
    assert seg.closure(date(2024, 1, 25), date(2024, 1, 29)) == "weekday holiday"


def test_share_strength_uses_the_most_traded_eq_shares():
    def row(n, up, value, series="EQ"):
        return {"symbol": f"S{n}", "series": series, "prevclose": "10", "close": "11" if up else "9", "value": str(value)}

    rows = [row(n, n < 400, 1000) for n in range(500)] + [row(n, False, 1) for n in range(500, 900)]
    rows += [row(n, False, 9999, "BE") for n in range(900, 1000)]
    assert seg.share_strength(rows) == "broad up"
    assert seg.share_strength(rows[:100]) == "unknown"


def test_range_and_stretch():
    flat = [{"high": 101.0, "low": 99.0, "close": 100.0}] * 20
    assert seg.range_state(flat + [{"high": 100.2, "low": 99.8, "close": 100.0}]) == "narrow"
    assert seg.range_state(flat + [{"high": 103.0, "low": 97.0, "close": 100.0}]) == "wide"
    assert seg.range_state(flat + flat[:1]) == "neither" and seg.range_state(flat) == "unknown"
    assert seg.stretch_state(flat) == "neither"
    assert seg.stretch_state(flat[:19] + [{"high": 111.0, "low": 109.0, "close": 110.0}]) == "stretched up"


def test_the_open_check_stops_when_too_many_days_differ():
    days = DAYS[:40]
    index = {d: 1.0 for d in days}
    assert seg.compare_open(index, {d: 1.1 for d in days})["usable"]
    assert not seg.compare_open(index, {d: (0.0 if i < 3 else 1.0) for i, d in enumerate(days)})["usable"]


def test_page_shows_no_outcome():
    page = seg.build_page(make(), seg.compare_open({DAYS[1]: 0.0}, {DAYS[1]: 0.0}))
    assert "No outcome is shown" in page and "closed above" not in page
