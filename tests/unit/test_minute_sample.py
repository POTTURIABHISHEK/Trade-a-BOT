"""Checks the Upstox downloader and sample checks. All replies and prices are made up; nothing is connected."""
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from abhi_trader.data_quality import check_minute_sample as sample
from abhi_trader.shared.clock import INDIA
from abhi_trader.sources import upstox_history as upstox
from abhi_trader.sources.market_history import Candle, SourceError

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import download_sample as tool  # noqa: E402

FAKE = "made-up-token-for-tests"
ISIN = "INE000A01000"
DAY = date(2026, 9, 1)


def reply(candles):
    return json.dumps({"status": "success", "data": {"candles": candles}}).encode()


def item(when, o=100.0, h=101.0, l=99.0, c=100.0, v=10):
    return [when, o, h, l, c, v, 0]


def minute(day, i, o=100.0, h=100.5, l=99.5, c=100.0, v=10):
    return Candle(datetime(day.year, day.month, day.day, 9, 15, tzinfo=INDIA) + timedelta(minutes=i), o, h, l, c, v)


def full_day(day):
    return [minute(day, i) for i in range(375)]


def official(day, o=100.0, h=100.5, l=99.5, c=100.0, v=3750):
    return Candle(datetime(day.year, day.month, day.day, tzinfo=INDIA), o, h, l, c, v)


# ---------- the request ----------
def test_the_address_puts_the_later_date_first_and_encodes_the_key():
    assert upstox.history_url(ISIN, 1, date(2026, 9, 1), date(2026, 9, 30)) == \
        f"https://api.upstox.com/v3/historical-candle/NSE_EQ%7C{ISIN}/minutes/1/2026-09-30/2026-09-01"


@pytest.mark.parametrize("isin", ["", "../orders", "INE000A0100/", "US0378331005"])
def test_a_strange_isin_is_refused(isin):
    with pytest.raises(SourceError):
        upstox.history_url(isin, 1, DAY, DAY)


def test_dates_are_split_by_month_without_gaps_or_overlap():
    assert upstox.month_ranges(date(2026, 9, 15), date(2026, 11, 27)) == [
        (date(2026, 9, 15), date(2026, 9, 30)), (date(2026, 10, 1), date(2026, 10, 31)),
        (date(2026, 11, 1), date(2026, 11, 27))]
    for first, last in ((date(2021, 12, 1), DAY), (DAY, DAY - timedelta(1))):
        with pytest.raises(SourceError):
            upstox.month_ranges(first, last)


# ---------- the reply ----------
def test_reply_is_read_oldest_first():
    body = reply([item("2026-09-01T09:16:00+05:30"), item("2026-09-01T09:15:00+05:30", o=99.5)])
    loaded = upstox.read_reply(body)
    assert [c.time.minute for c in loaded.rows] == [15, 16] and loaded.rows[0].open == 99.5 and loaded.unreadable == []


@pytest.mark.parametrize("bad", [
    item("2026-09-01T09:15:00+00:00"), item("2026-09-01T09:15:00"), item(1788234300), item("2026-09-01T09:15:00+05:30", o="100"),
    item("2026-09-01T09:15:00+05:30", v=True), ["2026-09-01T09:15:00+05:30", 1, 2],
])
def test_a_bad_candle_is_reported_not_guessed(bad):
    loaded = upstox.read_reply(reply([bad]))
    assert loaded.rows == [] and len(loaded.unreadable) == 1


@pytest.mark.parametrize("body", [b"<html>", b"[]", b'{"status":"error"}', b'{"status":"success","data":{}}',
                                  b'{"status":"success","data":{"candles":{}}}'])
def test_an_unexpected_reply_stops(body):
    with pytest.raises(SourceError):
        upstox.read_reply(body)


# ---------- the checks ----------
def test_a_complete_matching_day_has_no_findings():
    result = sample.check_against_nse(full_day(DAY), {DAY: official(DAY)}, 0.5)
    assert (result["missing_minutes"], result["broken_candles"], result["differing_days"], result["days_missing"]) == (0, 0, 0, [])
    assert result["middle_volume_ratio"] == 1.0


def test_gaps_bad_rows_repeats_missing_days_and_differences_are_counted():
    bars = full_day(DAY)
    del bars[10:13]
    bars[0] = bars[0]._replace(low=101)                       # impossible: low above open
    bars.append(bars[-1])
    bars.append(minute(DAY, 400))
    next_day = DAY + timedelta(1)
    result = sample.check_against_nse(bars, {DAY: official(DAY, h=102.0), next_day: official(next_day)}, 0.5)
    assert result["missing_minutes"] == 3 and result["broken_candles"] == 1 and result["repeated_times"] == 1
    assert result["outside_normal_hours"] == 1 and result["days_missing"] == [next_day]
    assert [d[1] for d in result["differences"]] == ["high"]


def history(day, count=20, move=2.0):
    return [official(day - timedelta(count - i), o=100, h=100 + move / 2, l=100 - move / 2) for i in range(count)]


def test_daily_movement_uses_only_earlier_days_and_skips_a_possible_split():
    days = history(DAY)
    assert sample.daily_atr_before(days + [official(DAY, h=500)], DAY) == pytest.approx(2.0)
    assert sample.daily_atr_before(days[-10:], DAY) is None
    jumped = days[:-1] + [days[-1]._replace(close=50)]
    assert sample.daily_atr_before(jumped, DAY) is None


def opening_up():                                             # first five minutes rise; range high is 101
    return [minute(DAY, i, o=100, h=101, l=99.9, c=100.5) for i in range(5)]


@pytest.mark.parametrize("entry_candle, unknown", [
    (dict(o=100.9, h=101.2, l=100.6, c=101.0), 1),            # stop level 100.8 also touched: order unknown
    (dict(o=100.9, h=101.2, l=100.85, c=101.0), 0),           # stop level not touched
    (dict(o=101.1, h=101.3, l=100.5, c=101.0), 0),            # opened beyond the level: entry came first
])
def test_unknown_order_is_counted_only_when_the_candle_cannot_show_it(entry_candle, unknown):
    bars = opening_up() + [minute(DAY, 5, **entry_candle)]
    result = sample.count_unknown_order(bars, history(DAY))   # ATR 2, so the stop is 0.2 from entry
    assert (result["entries"], result["order_unknown"]) == (1, unknown)


def test_short_side_and_missing_opening_candles():
    down = [minute(DAY, i, o=100, h=100.1, l=99, c=99.5) for i in range(5)]
    bars = down + [minute(DAY, 5, o=99.1, h=99.4, l=98.9, c=99.0)]
    assert sample.count_unknown_order(bars, history(DAY))["order_unknown"] == 1
    for gone in range(5):                                     # any missing opening minute skips the day
        assert sample.count_unknown_order(bars[:gone] + bars[gone + 1:], history(DAY))["days_skipped"] == 1


# ---------- the whole tool, with a pretend Upstox ----------
def pretend_nse(plan):
    days = [DAY - timedelta(20 - i) for i in range(20)] + [DAY]
    return {s: {"days": [official(d) for d in days], "isins": [(d, ISIN) for d in days]} for s in plan["stocks"]}


def pretend_send(url, headers, timeout):
    assert headers["Authorization"] == f"Bearer {FAKE}"
    return 200, reply([item(c.time.isoformat(), c.open, c.high, c.low, c.close, c.volume) for c in full_day(DAY)])


PLAN = {"stocks": ["AAA"], "first_day": DAY, "last_day": DAY, "candle_minutes": 1, "price_tolerance_percent": 0.5}


def test_download_then_report_and_the_token_is_nowhere_on_disk(tmp_path):
    said = []
    run = tool.download(PLAN, pretend_nse(PLAN), upstox.AccessToken(FAKE), tmp_path, send=pretend_send,
                        wait=lambda s: None, say=said.append)
    text = tool.build_report(PLAN, pretend_nse(PLAN), run)
    assert "| AAA | 1 | 0 | 375 | 0 | 0 | 0 | 0 | 0 | 0 |" in text and "does not test any strategy" in text
    for path in run.iterdir():
        data = path.read_bytes()
        if path.suffix == ".gz":
            import gzip
            data = gzip.decompress(data)
        assert FAKE.encode() not in data
    assert FAKE not in text and FAKE not in " ".join(said)


def test_a_failed_download_is_not_reported_as_complete(tmp_path):
    with pytest.raises(SourceError):
        tool.download(PLAN, pretend_nse(PLAN), upstox.AccessToken(FAKE), tmp_path,
                      send=lambda *a: (200, b"not json"), wait=lambda s: None, say=lambda s: None)
    with pytest.raises(SourceError, match="not a complete download"):
        tool.build_report(PLAN, pretend_nse(PLAN), tool.newest_run(tmp_path))


def test_a_saved_file_that_changed_is_refused(tmp_path):
    import gzip
    run = tool.download(PLAN, pretend_nse(PLAN), upstox.AccessToken(FAKE), tmp_path, send=pretend_send,
                        wait=lambda s: None, say=lambda s: None)
    next(run.glob("*.gz")).write_bytes(gzip.compress(reply([])))
    with pytest.raises(SourceError, match="changed"):
        tool.read_saved(run)


def test_the_real_plan_is_small():
    plan = tool.load_plan(Path(__file__).resolve().parents[2] / "config" / "sample_download.toml")
    assert len(plan["stocks"]) == 5 and plan["candle_minutes"] == 1
    assert len(upstox.month_ranges(plan["first_day"], plan["last_day"])) * 5 == 15
