"""Checks the opening range test engine on made-up prices. No result here says anything about real markets."""
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from abhi_trader.shared.clock import INDIA
from abhi_trader.sources.market_history import Candle, NseDailyRow
from abhi_trader.strategies.opening_range_breakout import StockDay, pick_setups, setup_for

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backtesting"))

import prepare_test_days as prepare  # noqa: E402
import run_backtest as engine  # noqa: E402
import test_settings as settings_module  # noqa: E402
import trading_costs  # noqa: E402
import unused_data_test as judge  # noqa: E402

S = settings_module.load_test_settings(ROOT / "config" / "orb_test.toml")
DAY = date(2023, 3, 1)


def at(minute):
    return datetime(2023, 3, 1, 9, 15, tzinfo=INDIA) + timedelta(minutes=minute)


def bar(minute, o, h, l, c, v=100):
    return Candle(at(minute), o, h, l, c, v)


def quiet(minute, price):
    return bar(minute, price, price + 0.05, price - 0.05, price)


def stock(symbol="AAA", later=(), up=True, volume=100, usual=500, share=0.02, day_open=1000.0):
    """First 5 minutes run from 1000 to 1004 (or 996). Daily movement 2% so the stop is about Rs 2."""
    if up:
        opening = [bar(i, 1000 + i, 1004 if i == 4 else 1001 + i, 999.5 + i, 1000.8 + i, volume) for i in range(4)]
        opening.append(bar(4, 1003, 1004, 1002.5, 1003.8, volume))
    else:
        opening = [bar(i, 1000 - i, 1000.5 - i, 999 - i, 999.2 - i, volume) for i in range(4)]
        opening.append(bar(4, 997, 997.5, 996, 996.2, volume))
    return StockDay(symbol, share, usual, opening + list(later), day_open)


ENTRY = bar(5, 1003.8, 1004.5, 1003.5, 1004.2)          # reaches 1004; low stays above the stop near 1001.99


def run(*stocks, slippage=0.0):
    return engine.run_day(DAY, list(stocks), S, slippage)


def test_approval_does_not_change_the_fingerprint_but_a_rule_does():
    assert S.model_copy(update={"approved_by_owner": False, "approved_fingerprint": "x"}).fingerprint() == S.fingerprint()
    changed = S.model_copy(update={"limits": S.limits.model_copy(update={"maximum_open": 3})})
    assert changed.fingerprint() != S.fingerprint()


def test_charges_for_thirty_thousand_each_way():
    # brokerage 20, tax 7.5, exchange 1.842, SEBI 0.06, stamp 0.9, GST 18% of 21.902
    assert trading_costs.round_trip_charges(30000, 30000, S.charges) == pytest.approx(34.2444, abs=0.001)
    # Kotak intraday is a flat Rs 10 per order (owner, 1 Dec 2026): a small order still pays Rs 20 + GST
    # brokerage 20, tax 0.25, exchange 0.0614, SEBI 0.002, stamp 0.03, GST 18% of 20.0634
    assert trading_costs.round_trip_charges(1000, 1000, S.charges) == pytest.approx(23.9548, abs=0.001)


def test_a_percentage_brokerage_still_takes_the_lower_amount():
    lower = S.charges.model_copy(update={"brokerage_percent": 0.05})
    assert trading_costs.round_trip_charges(1000, 1000, lower) < 2
    assert trading_costs.round_trip_charges(30000, 30000, lower) == pytest.approx(34.2444, abs=0.001)


def test_slippage_always_goes_against_us():
    assert trading_costs.worse_price(100, True, 0.1) > 100 > trading_costs.worse_price(100, False, 0.1)


def test_buy_and_short_setups_follow_the_first_five_minutes():
    up = setup_for(stock(), S.stocks, S.signal)
    down = setup_for(stock(up=False), S.stocks, S.signal)
    assert (up.buy, up.level) == (True, 1004) and (down.buy, down.level) == (False, 996)
    assert up.stop_distance == pytest.approx(0.10 * 0.02 * 1004)


@pytest.mark.parametrize("bad", [dict(usual=501), dict(share=0.005), dict(usual=0)])
def test_no_setup_without_volume_or_movement(bad):
    assert setup_for(stock(**bad), S.stocks, S.signal) is None


def test_the_price_floor_uses_the_real_price_of_that_day():
    assert setup_for(stock(day_open=99.0), S.stocks, S.signal) is None      # chart near 1000 does not count
    assert setup_for(stock(day_open=None), S.stocks, S.signal) is None
    full = stock()
    lowered = [c._replace(open=c.open / 20, high=c.high / 20, low=c.low / 20, close=c.close / 20)
               for c in full.candles]                                       # chart near 50, real price 1000
    assert setup_for(full._replace(candles=lowered), S.stocks, S.signal) is not None


def test_a_missing_opening_minute_gives_no_setup():
    full = stock()
    assert setup_for(full._replace(candles=full.candles[1:]), S.stocks, S.signal) is None


def test_the_busiest_stocks_come_first():
    many = [stock(f"S{i:02}", volume=100 + i) for i in range(25)]
    picked = pick_setups(many, S.stocks, S.signal)
    assert len(picked) == 20 and picked[0].symbol == "S24" and picked[-1].symbol == "S05"


def test_quantity_respects_cap_and_risk_with_costs():
    capped = engine.trade_quantity(1004, 2.0, 60000, S.limits, S.charges, 0.05)
    assert 0 < capped <= 30000 // 1004
    wide = engine.trade_quantity(1004, 30.0, 60000, S.limits, S.charges, 0.05)
    loss = wide * (30 + 2 * 1004 * 0.0005) + trading_costs.round_trip_charges(1004 * wide, 1004 * wide, S.charges)
    assert 0 < wide < capped and loss <= 150
    assert engine.trade_quantity(1004, 200.0, 60000, S.limits, S.charges, 0.05) == 0
    assert engine.trade_quantity(1004, 2.0, 500, S.limits, S.charges, 0.05) == 0     # no borrowing


def test_a_winning_buy_is_closed_at_the_closing_time():
    trades = run(stock(later=[ENTRY, quiet(100, 1020), bar(355, 1030, 1031, 1029, 1030)]))
    assert len(trades) == 1
    t = trades[0]
    assert (t.exit_reason, t.exit_price, t.entry_price) == ("time_close", 1030, 1004)
    assert t.profit == pytest.approx(26 * t.quantity - t.charges) and not t.order_unknown


def test_slippage_lowers_the_result():
    later = [ENTRY, bar(355, 1030, 1031, 1029, 1030)]
    assert run(stock(later=later), slippage=0.1)[0].profit < run(stock(later=later))[0].profit


def test_the_short_side_wins_when_price_falls():
    entry = bar(5, 996.2, 996.5, 995.5, 995.8)
    t = run(stock(up=False, later=[entry, bar(355, 970, 971, 969, 970)]))[0]
    assert not t.buy and t.exit_price == 970 and t.profit > 0


def test_entry_and_stop_in_one_candle_is_counted_as_a_loss_and_marked():
    both = bar(5, 1003.5, 1010, 1001, 1009)                      # the stop may have come after the entry
    t = run(stock(later=[both, quiet(355, 1030)]))[0]
    assert t.exit_reason == "stop" and t.order_unknown and t.profit < 0


def test_when_the_candle_opens_past_the_level_the_order_is_known():
    t = run(stock(later=[bar(5, 1004.5, 1005, 1001, 1002)]))[0]
    assert t.exit_reason == "stop" and not t.order_unknown


def test_a_gap_through_the_stop_exits_at_the_worse_price():
    t = run(stock(later=[ENTRY, bar(6, 990, 991, 989, 990)]))[0]
    assert t.exit_price == 990


def test_a_large_jump_past_the_level_is_skipped_and_not_retried():
    assert run(stock(later=[bar(5, 1006, 1007, 1005.5, 1006.5), bar(6, 1004, 1004.5, 1003.8, 1004)])) == []


def test_no_entry_from_the_last_entry_time():
    assert run(stock(later=[bar(330, 1003.8, 1004.5, 1003.5, 1004.2)])) == []          # 14:45
    assert len(run(stock(later=[bar(329, 1003.8, 1004.5, 1003.5, 1004.2)]))) == 1


def test_data_that_ends_early_is_marked():
    t = run(stock(later=[ENTRY, quiet(20, 1006)]))[0]
    assert t.exit_reason == "data_ended" and t.order_unknown


def test_only_two_positions_are_open_and_the_busiest_win_a_tie():
    later = [ENTRY, quiet(355, 1010)]
    trades = run(stock("LOW", later, volume=101), stock("MID", later, volume=102), stock("TOP", later, volume=103))
    assert sorted(t.symbol for t in trades) == ["MID", "TOP"]


def test_a_place_freed_in_a_minute_is_used_only_afterwards():
    hold = [ENTRY, quiet(355, 1010)]
    leaves = [ENTRY, bar(10, 1003, 1003, 1000, 1001)]
    same_minute = [bar(10, 1003.8, 1004.5, 1003.5, 1004.2), quiet(355, 1010)]
    next_minute = [bar(11, 1003.8, 1004.5, 1003.5, 1004.2), quiet(355, 1010)]
    trades = run(stock("AAA", hold, volume=104), stock("BBB", leaves, volume=103),
                 stock("CCC", same_minute, volume=102), stock("DDD", next_minute, volume=101))
    assert sorted(t.symbol for t in trades) == ["AAA", "BBB", "DDD"]


def test_two_losses_stop_new_trades_for_the_day():
    def loser(name, minute):
        return stock(name, [bar(minute, 1003.8, 1004.5, 1003.5, 1004.2), bar(minute + 1, 1003, 1003, 1000, 1001)])
    assert len(run(loser("AAA", 5), loser("BBB", 20), loser("CCC", 40))) == 2


def test_no_more_than_three_new_trades():
    def winner_that_leaves(name, minute):
        return stock(name, [bar(minute, 1004.1, 1004.5, 1003.5, 1004.2), bar(minute + 1, 1001, 1001, 1000, 1001)])
    loose = S.model_copy(update={"limits": S.limits.model_copy(update={"losing_trades_before_pause": 10})})
    stocks = [winner_that_leaves(n, m) for n, m in (("A", 5), ("B", 20), ("C", 40), ("D", 60))]
    assert len(engine.run_day(DAY, stocks, loose, 0.0)) == 3


def test_cash_is_not_reused_within_the_minute_it_was_spent():
    small = S.model_copy(update={"limits": S.limits.model_copy(update={"capital_rupees": 31000})})
    stopped_at_once = stock("AAA", [bar(5, 1003.5, 1004.5, 1001, 1003)], volume=102)
    same_minute = stock("BBB", [ENTRY, quiet(355, 1010)], volume=101)
    trades = {t.symbol: t.quantity for t in engine.run_day(DAY, [stopped_at_once, same_minute], small, 0.0)}
    assert (31000 - trades["AAA"] * 1004) // 1004 >= trades.get("BBB", 0)


@pytest.mark.parametrize("stocks", [[stock(later=[ENTRY, ENTRY])], [stock(), stock()]])
def test_repeated_data_stops_the_test(stocks):
    with pytest.raises(ValueError, match="repeated"):
        run(*stocks)


def test_days_must_be_in_order():
    with pytest.raises(ValueError):
        engine.run_days([(DAY, []), (DAY, [])], S, 0.0)


# ---------- no looking ahead ----------
def daily(day, close=1000.0, volume=1000.0):
    return Candle(datetime(day.year, day.month, day.day, tzinfo=INDIA), close, close + 10, close - 10, close, volume)


SESSIONS = [DAY - timedelta(30 - i) for i in range(31)]            # 30 earlier days, then DAY


def nse(**stocks):
    def rows():
        for day in SESSIONS:
            yield day, [NseDailyRow(s, "EQ", "INE000A01000", c, c.close)
                        for s, candles in stocks.items() for c in candles if c.time.date() == day]
    return prepare.build_nse_history(rows())


def test_the_stock_list_uses_only_earlier_days():
    steady = [daily(d) for d in SESSIONS]
    spikes_today = [daily(d, volume=1) for d in SESSIONS[:-1]] + [daily(DAY, volume=10**9)]
    assert prepare.choose_universe(nse(STEADY=steady, SPIKE=spikes_today), DAY, 1, 20) == ["STEADY"]


def test_a_stock_missing_one_earlier_day_is_not_listed():
    gap = [daily(d, volume=10**9) for d in SESSIONS if d != SESSIONS[-3]]
    history = nse(STEADY=[daily(d) for d in SESSIONS], GAP=gap)
    assert prepare.choose_universe(history, DAY, 2, 20) == ["STEADY"]


def test_prepared_facts_ignore_todays_daily_candle_and_report_what_was_skipped():
    history = nse(AAA=[daily(d) for d in SESSIONS[:-1]] + [daily(DAY, close=5000)], BBB=[daily(d) for d in SESSIONS])
    volumes = {"AAA": {d: 500 for d in SESSIONS[-15:-1]}}
    ready, skipped = prepare.prepare_day(DAY, history, ["AAA", "BBB"], SESSIONS,
                                         {"AAA": stock().candles, "BBB": stock().candles}, volumes, S)
    assert [(r.symbol, r.usual_opening_volume) for r in ready] == [("AAA", 500)]
    assert ready[0].daily_movement_share == pytest.approx(0.02) and ready[0].day_open == 5000
    assert skipped == {"earlier opening volume missing": 1}


def test_opening_volume_needs_every_minute():
    assert prepare.opening_volume(stock().candles, 5) == 500
    assert prepare.opening_volume(stock().candles[1:], 5) is None


# ---------- pass marks ----------
def made(day, profit):
    return engine.Trade(day, "X", True, 1, at(5), 1.0, at(6), 1.0, "stop", 0.0, profit, False)


def test_largest_fall_and_removing_the_best_trades():
    assert judge.largest_fall([100, -30, -40, 10, -5]) == 70
    assert judge.profit_without_best([made(DAY, p) for p in (500, -10, -10, 20)], 0.05) == 0


def test_the_final_period_stays_shut_after_a_failure():
    first = judge.judge_first_period([made(DAY, -1)], [made(DAY, -2)], S)
    assert not first.passed
    with pytest.raises(ValueError, match="unopened"):
        judge.judge_both_periods(first, [], [], [], [], S)


def test_all_pass_marks_are_needed_and_periods_cannot_mix():
    old = [made(DAY, 10) for _ in range(160)]
    new = [made(date(2025, 3, 3), 10) for _ in range(60)]
    first = judge.judge_first_period(old, old, S)
    assert judge.judge_both_periods(first, old, old, new, new, S).passed
    assert not judge.judge_both_periods(first, old, old, new[:30], new[:30], S).passed
    with pytest.raises(ValueError, match="outside"):
        judge.judge_both_periods(first, old, old, old, old, S)
