"""Old, missing and bad data must be blocked. All prices here are made up."""
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from abhi_trader.data_quality.check_data import check_candles, check_quote, check_two_sources
from abhi_trader.shared.clock import INDIA
from abhi_trader.shared.message_formats import Status
from abhi_trader.shared.settings import load_settings
from abhi_trader.sources.market_history import (Candle, Quote, SourceError, load_candles, load_nse_daily_file,
                                                load_recorded_quotes)

RULES = load_settings(Path(__file__).resolve().parents[2] / "config").data
DAYS = [date(2026, 1, 1) + timedelta(days=i) for i in range(70)]
LAST = datetime.combine(DAYS[-1], datetime.min.time(), INDIA)
NOW = LAST + timedelta(hours=20)


def daily(days=DAYS):
    return [Candle(datetime.combine(d, datetime.min.time(), INDIA), 100, 102, 99, 101, 1000) for d in days]


def judge(candles, **more):
    return check_candles(candles, RULES, interval_minutes=None, now=NOW, **{"expected_days": DAYS, **more})


def test_good_daily_data_passes():
    verdict = judge(daily())
    assert verdict.status is Status.OK and verdict.may_support_new_entry and verdict.findings == ()


@pytest.mark.parametrize("change, code", [
    (dict(close=0), "price_not_above_zero"), (dict(low=-1), "price_not_above_zero"),
    (dict(high=98), "high_below_low"), (dict(close=103), "open_or_close_outside_range"),
    (dict(open=98), "open_or_close_outside_range"), (dict(volume=-1), "negative_volume"),
])
def test_impossible_prices_are_blocked(change, code):
    candles = daily()
    candles[-3] = candles[-3]._replace(**change)
    verdict = judge(candles)
    assert verdict.status is Status.FAILED and code in verdict.codes


def test_tiny_float_rounding_is_not_called_impossible():
    candles = daily()
    candles[-1] = candles[-1]._replace(close=102.00000001)
    assert judge(candles).may_support_new_entry


@pytest.mark.parametrize("make, code", [
    (lambda: daily()[:-1], "too_old"),
    (lambda: daily(DAYS[:-5] + DAYS[-4:]), "missing_day"),
    (lambda: daily()[:30], "not_enough_history"),
    (lambda: daily()[:-1] + [daily()[-2], daily()[-1]], "repeated_time"),
    (lambda: daily()[:-2] + [daily()[-1], daily()[-2]], "out_of_order"),
    (lambda: [], "no_data"),
])
def test_old_missing_repeated_data_is_blocked(make, code):
    verdict = judge(make())
    assert verdict.status is Status.FAILED and code in verdict.codes


def test_daily_data_cannot_pass_when_freshness_cannot_be_judged():
    assert "freshness_unknown" in judge(daily(), expected_days=None).codes
    assert judge(daily(), expected_days=None, expected_last_day=DAYS[-1]).may_support_new_entry
    assert "too_old" in judge(daily(), expected_days=None, expected_last_day=DAYS[-1] + timedelta(days=1)).codes


def test_unreadable_rows_block():
    assert "unreadable_rows" in judge(daily(), unreadable=[(5, "bad")]).codes


def test_a_split_like_jump_blocks_entries_until_explained():
    candles = daily()
    candles[-1] = Candle(candles[-1].time, 50, 51, 49, 50, 1000)
    verdict = judge(candles)
    assert verdict.status is Status.DEGRADED and not verdict.may_support_new_entry


def test_old_damage_outside_the_window_used_does_not_block():
    candles = daily()
    candles[0] = candles[0]._replace(high=1)
    assert judge(candles).may_support_new_entry
    assert judge(candles, window=70).status is Status.FAILED


def intraday(count=61, start=datetime(2026, 11, 27, 9, 15, tzinfo=INDIA)):
    return [Candle(start + timedelta(minutes=5 * i), 100, 101, 99, 100, 10) for i in range(count)]


def judge_5m(candles, seconds_after_last_close):
    now = candles[-1].time + timedelta(minutes=5, seconds=seconds_after_last_close)
    return check_candles(candles, RULES, interval_minutes=5, now=now)


def test_intraday_freshness_edges():
    assert judge_5m(intraday(), 0).may_support_new_entry
    assert judge_5m(intraday(), 390).may_support_new_entry          # one interval + 90 s allowance
    assert "too_old" in judge_5m(intraday(), 391).codes
    assert "unfinished_or_future_candle" in judge_5m(intraday(), -1).codes


def test_intraday_gap_is_blocked():
    candles = intraday(62)
    del candles[-5]
    assert "missing_candle" in judge_5m(candles, 10).codes


NOW_Q = datetime(2026, 11, 27, 10, 0, 0, tzinfo=INDIA)
GOOD = Quote(NOW_Q, "PRETEND", 100.0, NOW_Q - timedelta(seconds=2), 99.95, 100.05, 1000)


def test_good_quote_passes():
    assert check_quote(GOOD, RULES, NOW_Q).may_support_new_entry


@pytest.mark.parametrize("change, code", [
    (dict(last_price=0), "price_not_above_zero"), (dict(bid=0), "no_buy_or_sell_price"),
    (dict(ask=99.0), "buy_price_above_sell_price"), (dict(ask=101.0), "wide_buy_sell_gap"),
    (dict(exchange_time=None), "freshness_unknown"),
    (dict(exchange_time=NOW_Q - timedelta(seconds=6)), "too_old"),
    (dict(exchange_time=NOW_Q + timedelta(seconds=3)), "from_the_future"),
])
def test_bad_quotes_are_blocked(change, code):
    verdict = check_quote(GOOD._replace(**change), RULES, NOW_Q)
    assert not verdict.may_support_new_entry and code in verdict.codes


def test_no_quote_is_blocked():
    assert check_quote(None, RULES, NOW_Q).status is Status.FAILED


def test_two_sources():
    assert check_two_sources(100.0, 100.9, RULES).may_support_new_entry
    assert not check_two_sources(100.0, 101.2, RULES).may_support_new_entry
    assert not check_two_sources(100.0, None, RULES).may_support_new_entry


def test_blocked_data_makes_a_message_that_cannot_support_an_entry():
    message = judge(daily()[:-1]).to_message("r", LAST, NOW, 60)
    assert not message.may_support_new_entry(NOW) and message.reasons
    assert judge(daily()).to_message("r", LAST, NOW, 60).may_support_new_entry(NOW)


def test_readers_report_bad_rows_and_never_drop_them_silently(tmp_path):
    path = tmp_path / "A.csv"
    path.write_text("datetime,open,high,low,close,volume\n2026-11-27,1,2,1,2,5\n2026-11-28,1,nan,1,2,5\nrubbish\n", encoding="utf-8")
    loaded = load_candles(path)
    assert len(loaded.rows) == 1 and [n for n, _ in loaded.unreadable] == [3, 4]


def test_readers_refuse_wrong_or_missing_files(tmp_path):
    (tmp_path / "x.csv").write_text("symbol,rows\nA,1\n", encoding="utf-8")
    for call in (lambda: load_candles(tmp_path / "x.csv"), lambda: load_candles(tmp_path / "none.csv"),
                 lambda: load_nse_daily_file(tmp_path / "x.csv"), lambda: load_recorded_quotes(tmp_path / "x.csv")):
        with pytest.raises(SourceError):
            call()


def test_nse_and_quote_readers(tmp_path):
    (tmp_path / "20261127.csv").write_text(
        "symbol,series,isin,open,high,low,close,prevclose,qty,value\nA,EQ,X,1,2,1,2,1.5,10,15\n", encoding="utf-8")
    row = load_nse_daily_file(tmp_path / "20261127.csv").rows[0]
    assert row.candle.time.date() == date(2026, 11, 27) and row.previous_close == 1.5
    quote_file = tmp_path / "20261127_quotes.csv"
    stamp = int(datetime(2026, 11, 27, 9, 10, 1, tzinfo=INDIA).timestamp())
    quote_file.write_text("ts,sym,ltp,open,high,low,prev,lstup,bid,bidq,ask,askq,vol\n"
                          f"09:10:01.822,A,10,10,10,10,9,{stamp},9.9,1,10.1,1,5\n", encoding="utf-8")
    quote = load_recorded_quotes(quote_file).rows[0]
    assert quote.exchange_time == datetime(2026, 11, 27, 9, 10, 1, tzinfo=INDIA)
    assert (quote.received - quote.exchange_time).total_seconds() == pytest.approx(0.822)


def test_a_quote_with_a_worded_update_time_is_kept_but_blocked(tmp_path):
    path = tmp_path / "20261123_quotes.csv"
    worded = "Mon Nov 23 2026 05:30:00 GMT+0530 (India Standard Time)"
    lines = ["ts,sym,ltp,open,high,low,prev,lstup,bid,bidq,ask,askq,vol",
             f"10:27:22.316,A,10,10,10,10,10,{worded},0.0,0.0,0.0,0.0,0.0"]
    path.write_text("\n".join(lines), encoding="utf-8")
    loaded = load_recorded_quotes(path)
    assert loaded.unreadable == [] and loaded.rows[0].exchange_time is None
    verdict = check_quote(loaded.rows[0], RULES, loaded.rows[0].received)
    assert verdict.status is Status.FAILED and {"freshness_unknown", "no_buy_or_sell_price"} <= verdict.codes
