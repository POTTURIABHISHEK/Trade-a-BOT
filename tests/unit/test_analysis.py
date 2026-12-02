"""Checks indicators and the market description. All prices are made up."""
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from abhi_trader.analysis import calculate_indicators as ind
from abhi_trader.analysis.detect_market_condition import MarketInputs, detect_market_condition
from abhi_trader.shared.clock import INDIA
from abhi_trader.shared.message_formats import Status
from abhi_trader.shared.settings import load_settings
from abhi_trader.sources.market_history import Candle

SETTINGS = load_settings(Path(__file__).resolve().parents[2] / "config")


def at(day, hour=0, minute=0):
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=INDIA)


def daily(closes, start=date(2025, 1, 1)):
    return [Candle(at(start + timedelta(i)), c, c + 1, c - 1, c, 1000) for i, c in enumerate(closes)]


# ---------- indicators ----------
def test_averages_by_hand():
    assert ind.average([1, 2, 3, 4], 2) == 3.5
    assert ind.average([1], 2) is None
    assert ind.exponential_average([1, 2, 3, 4], 3) == 3.0          # start 2, then 2 + (4-2)*0.5


def test_true_range_and_atr_by_hand():
    candles = [Candle(at(date(2025, 1, 1 + i)), 10, h, l, c, 1) for i, (h, l, c) in
               enumerate([(11, 9, 10), (13, 12, 12.5), (12.6, 11, 11)])]
    assert ind.true_ranges(candles) == [3, pytest.approx(1.6)]      # a gap counts from the previous close
    assert ind.average_true_range(candles, 2) == pytest.approx(2.3)
    assert ind.average_true_range(candles, 3) is None


def test_rsi_limits():
    assert ind.relative_strength_index(list(range(1, 30))) == 100.0
    assert ind.relative_strength_index(list(range(30, 1, -1))) == 0.0
    assert ind.relative_strength_index([5] * 20) == 50.0
    assert ind.relative_strength_index([1, 2], 14) is None
    assert ind.relative_strength_index([1, 2, 1], 2) == 50.0


def test_efficiency_levels_volume_and_vwap():
    assert ind.efficiency([1, 2, 3], 2) == 1.0
    assert ind.efficiency([1, 2, 1], 2) == 0.0
    candles = daily([10, 20, 15, 99])
    assert ind.previous_high_low(candles, 3) == (21, 9)             # the newest candle is left out
    assert ind.volume_ratio(candles[:-1] + [candles[-1]._replace(volume=3000)], 3) == 3.0
    day = at(date(2025, 1, 2), 9, 15)
    two = [Candle(day - timedelta(days=1), 1, 1, 1, 1, 100), Candle(day, 10, 12, 9, 9, 1),
           Candle(day + timedelta(minutes=5), 20, 21, 19, 20, 3)]
    assert ind.session_average_price(two) == pytest.approx((10 * 1 + 20 * 3) / 4)


def test_volume_so_far_uses_the_same_clock_time():
    bars = []
    for i, (first, second) in enumerate([(100, 900), (100, 900), (300, 0)]):
        start = at(date(2025, 1, 1 + i), 9, 15)
        bars.append(Candle(start, 1, 1, 1, 1, first))
        if i < 2:
            bars.append(Candle(start + timedelta(minutes=5), 1, 1, 1, 1, second))
    assert ind.volume_so_far_ratio(bars, 2) == 3.0                  # not diluted by later volume
    assert ind.volume_so_far_ratio(bars, 3) is None


def test_unfinished_candles_are_left_out():
    candles = daily([1, 2, 3], start=date(2025, 1, 1))
    assert len(ind.completed_candles(candles, None, at(date(2025, 1, 3), 15, 29))) == 2
    assert len(ind.completed_candles(candles, None, at(date(2025, 1, 3), 15, 30))) == 3
    five = [Candle(at(date(2025, 1, 1), 9, 15), 1, 1, 1, 1, 1)]
    assert ind.completed_candles(five, 5, at(date(2025, 1, 1), 9, 19)) == []
    assert ind.completed_candles(five, 5, at(date(2025, 1, 1), 9, 20)) == five


def test_technical_facts_say_none_when_history_is_short():
    facts = ind.technical_facts(daily([100] * 5))
    assert facts["average_20_days"] is None and facts["momentum_rsi_14"] is None and facts["close"] == 100


# ---------- market condition ----------
COUNT = 300
FIRST = date(2025, 1, 1)
DAYS = [FIRST + timedelta(i) for i in range(COUNT)]
TODAY = FIRST + timedelta(COUNT)
RISING = daily([20000 + 20 * i for i in range(COUNT)])
FALLING = daily([30000 - 20 * i for i in range(COUNT)])
FLAT = daily([20000 + (15 if i % 2 else -15) for i in range(COUNT)])
VIX = daily([12 + (i % 10) * 0.5 for i in range(COUNT)])           # 12.0 to 16.5, newest 16.5


def inputs(index=RISING, vix=VIX, when=None, **more):
    return MarketInputs(as_of=when or at(TODAY, 8, 30), index_daily=index, vix_daily=vix,
                        expected_days=DAYS + [TODAY], **more)


def detect(**more):
    return detect_market_condition(inputs(**more), SETTINGS)


@pytest.mark.parametrize("series, expected", [(RISING, "bullish"), (FALLING, "bearish"), (FLAT, "sideways")])
def test_direction(series, expected):
    assert detect(index=series).value("direction") == expected


def test_a_trend_built_over_many_days_is_still_called_a_trend():
    assert detect(index=RISING).factors["direction"].numbers["largest_one_day_share"] < 0.1


def test_conflicting_signals_are_unclear_not_sideways():
    jumped = daily([20000] * (COUNT - 1) + [21500])
    result = detect(index=jumped)
    assert result.value("direction") == "unclear" and not result.allows_new_trades


def test_missing_or_old_daily_data_makes_it_unclear():
    assert detect(index=RISING[:-1]).value("direction") == "unclear"                   # old
    assert detect(index=RISING[:-10] + RISING[-9:]).value("direction") == "unclear"    # a hole
    assert detect(index=RISING[:30]).value("direction") == "unclear"                   # too short
    assert detect(vix=VIX[:-1]).value("volatility") == "unknown"
    nothing_expected = MarketInputs(as_of=at(TODAY, 8, 30), index_daily=RISING, vix_daily=VIX)
    assert detect_market_condition(nothing_expected, SETTINGS).value("direction") == "unclear"


def test_after_the_close_a_missing_row_for_today_counts_as_old():
    after_close = inputs(when=at(TODAY, 15, 30))            # RISING ends yesterday
    assert detect_market_condition(after_close, SETTINGS).value("direction") == "unclear"
    before_close = inputs(when=at(TODAY, 15, 29))
    assert detect_market_condition(before_close, SETTINGS).value("direction") == "bullish"


@pytest.mark.parametrize("newest, expected", [(5.0, "calm"), (13.5, "normal"), (16.4, "high"), (40.0, "extreme")])
def test_volatility(newest, expected):
    assert detect(vix=VIX[:-1] + [VIX[-1]._replace(open=newest, high=newest, low=newest, close=newest)]).value("volatility") == expected


def test_a_large_vix_jump_is_not_mistaken_for_bad_data():
    assert detect(vix=VIX[:-1] + [VIX[-1]._replace(open=40, high=41, low=39, close=40, volume=0)]).value("volatility") == "extreme"


def test_the_answer_never_changes_when_future_data_is_added():
    future_index = RISING + daily([100, 90000, 5], start=TODAY)
    future_vix = VIX + daily([90, 91, 92], start=TODAY)
    before, after = detect(), detect_market_condition(inputs(index=future_index, vix=future_vix), SETTINGS)
    assert before == after


def test_same_input_gives_the_same_output():
    assert detect() == detect()


def test_pre_open_is_only_an_early_view():
    result = detect(events_today=[])
    assert result.view == "pre_open" and not result.allows_new_trades
    assert result.blockers == ("this is an early view: the market has not opened",)


PREVIOUS = RISING[-1].close


def bars(closes, start_price=PREVIOUS):
    result, previous = [], start_price
    for i, close in enumerate(closes):
        result.append(Candle(at(TODAY, 9, 15) + timedelta(minutes=5 * i), previous, max(previous, close) + 1,
                             min(previous, close) - 1, close, 100))
        previous = close
    return result


def live(closes, **more):
    candles = bars(closes)
    when = candles[-1].time + timedelta(minutes=5, seconds=5)
    values = dict(index_today=candles, when=when, today_open=PREVIOUS, today_open_time=at(TODAY, 9, 15),
                  events_today=[], trading_halt=False, volume_ratio_now=1.0, advancers=140, decliners=60)
    values.update(more)
    return detect(**values)


STEADY = [PREVIOUS + 12 * i for i in range(1, 15)]


def test_a_complete_calm_trending_day_allows_new_trades():
    result = live(STEADY)
    assert result.blockers == ()
    assert [result.value(k) for k in ("direction", "opening", "movement", "events", "participation", "stress")] == \
        ["bullish", "flat", "trending", "normal", "broad_up", "normal"]
    message = result.to_message("r", result.as_of, 60)
    assert message.status is Status.OK and message.may_support_new_entry(result.as_of)


@pytest.mark.parametrize("opening, expected", [(1.01, "gap_up"), (0.99, "gap_down"), (1.001, "flat")])
def test_opening_gap(opening, expected):
    assert live(STEADY, today_open=PREVIOUS * opening).value("opening") == expected


def test_an_opening_price_from_the_future_is_not_used():
    assert detect(today_open=PREVIOUS, today_open_time=at(TODAY, 9, 15)).value("opening") == "unknown"


def test_range_bound_choppy_and_reversing():
    narrow = [PREVIOUS + (10 if i % 2 else -10) for i in range(16)]
    wide = [PREVIOUS + (160 if i % 2 else -160) for i in range(16)]
    up_then_back = [PREVIOUS + v for v in (40, 80, 120, 160, 200, 170, 140, 110, 80, 50, 30, 10)]
    assert live(narrow).value("movement") == "range_bound"
    assert live(wide).value("movement") == "choppy"
    rise_then_below = [PREVIOUS + v for v in (60, 120, 180, 200, 150, 90, 40, -20, -60, -90, -110, -120)]
    assert live(rise_then_below).value("movement") == "reversing"
    assert live(up_then_back).value("movement") == "reversing"


def test_breakout_after_a_quiet_stretch():
    quiet = [PREVIOUS + (8 if i % 2 else -8) for i in range(15)]
    assert live(quiet + [PREVIOUS + 70]).value("movement") == "breaking_out"


def test_too_early_in_the_day_is_unclear():
    result = live(STEADY[:5])
    assert result.value("movement") == "unclear" and result.rule_values()["market.movement"] is None
    # it no longer blocks every rule: only rules that need it cannot match
    assert result.blockers == ()


def test_stale_or_gappy_intraday_candles_block():
    candles = bars(STEADY)
    late = live(STEADY, when=candles[-1].time + timedelta(minutes=30))
    assert late.value("movement") == "unknown" and not late.allows_new_trades
    holed = live(STEADY, index_today=candles[:5] + candles[6:])
    assert holed.value("movement") == "unknown" and not holed.allows_new_trades
    headless = live(STEADY, index_today=candles[1:])
    assert headless.value("movement") == "unknown"


@pytest.mark.parametrize("change, expected", [
    (dict(trading_halt=True), "trading_halt"), (dict(volume_ratio_now=0.2), "low_liquidity"),
    (dict(trading_halt=None), "unknown"), (dict(volume_ratio_now=None), "unknown"),
])
def test_stress_blocks_when_present_or_unknown(change, expected):
    result = live(STEADY, **change)
    assert result.value("stress") == expected and not result.allows_new_trades


def test_a_crash_is_stress():
    result = live([PREVIOUS * (1 - 0.002 * i) for i in range(1, 15)])
    assert result.value("stress") == "sudden_crash_or_spike" and not result.allows_new_trades


def test_events_unknown_blocks_and_event_day_is_named():
    assert not live(STEADY, events_today=None).allows_new_trades
    assert live(STEADY, events_today=["RBI policy"]).value("events") == "event_day"


def test_participation_narrow_and_unknown():
    assert live(STEADY, advancers=60, decliners=140).value("participation") == "driven_by_few"
    assert live(STEADY, advancers=5, decliners=5).value("participation") == "unknown"
