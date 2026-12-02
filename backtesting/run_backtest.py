"""
run_backtest.py

WHAT IT DOES : Replays past days minute by minute with the strategy's decision code, limits and costs.
WHY NEEDED   : A strategy must be proven before approval.
CHANGE IT    : when you want to change how a test is run.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : PARTLY BUILT (stage 5, first part): the engine for the opening range idea, tested with made-up
               prices only. It has NOT been run on real history, because the full history is not downloaded
               and loading it is not built.

Choices that lean against the strategy:
 - If one candle reaches both the entry and the stop and the order cannot be known, the trade is stopped out.
 - If price opens past the stop, the exit is that worse opening price.
 - A place freed by an exit can be used only from the next minute.
Not modelled: circuit limits, whether shorting was allowed, unfilled or partly filled orders, your delay in
placing a suggested order, one trade per sector (no dated sector list).
"""
import math
from typing import NamedTuple

from abhi_trader.strategies.opening_range_breakout import is_impossible, pick_setups
from trading_costs import round_trip_charges, worse_price


class Trade(NamedTuple):
    day: object
    symbol: str
    buy: bool
    quantity: int
    entry_time: object
    entry_price: float
    exit_time: object
    exit_price: float
    exit_reason: str              # stop, time_close, data_ended or bad_candle
    charges: float
    profit: float                 # after charges and slippage
    order_unknown: bool           # True: the stop-first choice decided this trade


def trade_quantity(price: float, stop_distance: float, cash_free: float, limits, charges, slippage: float) -> int:
    """Largest whole quantity whose planned loss, with charges and slippage, stays within the risk limit,
    within the per-stock cap and the free cash. No borrowed buying power."""
    money = min(limits.maximum_rupees_per_stock, cash_free)
    per_share = stop_distance + 2 * price * slippage / 100
    quantity = min(math.floor(money / worse_price(price, True, slippage)),
                   math.floor(limits.risk_per_trade_rupees / per_share))
    while quantity > 0:
        fees = round_trip_charges(price * quantity, price * quantity, charges)
        if quantity * per_share + fees <= limits.risk_per_trade_rupees:
            return quantity
        quantity -= 1
    return 0


class _Open:
    def __init__(self, setup, quantity, time, price, stop, planned_loss, unknown):
        self.setup, self.quantity, self.time, self.price = setup, quantity, time, price
        self.stop, self.planned_loss, self.unknown = stop, planned_loss, unknown
        self.last = None


def _close(day, position, when, raw_price, reason, settings, slippage, unknown=False) -> Trade:
    setup, quantity = position.setup, position.quantity
    exit_price = worse_price(raw_price, not setup.buy, slippage)
    entry_value, exit_value = position.price * quantity, exit_price * quantity
    buy_value, sell_value = (entry_value, exit_value) if setup.buy else (exit_value, entry_value)
    fees = round_trip_charges(buy_value, sell_value, settings.charges)
    return Trade(day, setup.symbol, setup.buy, quantity, position.time, position.price, when, exit_price, reason,
                 fees, sell_value - buy_value - fees, position.unknown or unknown)


def run_day(day, stock_days: list, settings, slippage: float) -> list:
    """Trades for one day, in the order they closed."""
    signal, limits = settings.signal, settings.limits
    setups = pick_setups(stock_days, settings.stocks, signal)                # ordered by relative volume
    bars = {s.symbol: {c.time: c for c in s.candles} for s in stock_days}
    if len(bars) != len(stock_days) or any(len(bars[s.symbol]) != len(s.candles) for s in stock_days):
        raise ValueError(f"{day}: a stock or a candle time is repeated: check the data before testing")
    times = sorted({t for s in setups for t in bars[s.symbol]})
    if not times:
        return []
    start = times[0].replace(hour=9, minute=15, second=0, microsecond=0)
    waiting = {s.symbol: s for s in setups}
    open_positions, closed = {}, []
    taken = 0

    for now in times:
        if (now - start).total_seconds() < signal.opening_minutes * 60:
            continue
        held_at_start = len(open_positions)
        cash_used_at_start = sum(p.price * p.quantity for p in open_positions.values())
        freed = []

        # 1. exits of positions held before this minute
        for symbol, position in list(open_positions.items()):
            c = bars[symbol].get(now)
            if c is None:
                continue
            buy = position.setup.buy
            if is_impossible(c):
                closed.append(_close(day, position, now, position.stop, "bad_candle", settings, slippage, True))
            elif (c.open <= position.stop) if buy else (c.open >= position.stop):
                closed.append(_close(day, position, now, c.open, "stop", settings, slippage))
            elif now.time() >= signal.close_from:
                closed.append(_close(day, position, now, c.open, "time_close", settings, slippage))
            elif (c.low <= position.stop) if buy else (c.high >= position.stop):
                closed.append(_close(day, position, now, position.stop, "stop", settings, slippage))
            else:
                position.last = c
                continue
            freed.append(open_positions.pop(symbol))

        # 2. new entries, busiest stock first
        if now.time() >= signal.last_entry_before:
            continue
        places_used = held_at_start
        for symbol in [s for s in waiting]:
            setup, c = waiting[symbol], bars[symbol].get(now)
            if c is None:
                continue
            if is_impossible(c):
                del waiting[symbol]                                # this stock's data is no longer trusted today
                continue
            if not ((c.high >= setup.level) if setup.buy else (c.low <= setup.level)):
                continue
            del waiting[symbol]                                    # only the first breakout counts, taken or not
            opened_past = c.open >= setup.level if setup.buy else c.open <= setup.level
            raw = c.open if opened_past else setup.level
            if abs(raw - setup.level) > signal.maximum_entry_jump_in_stops * setup.stop_distance:
                continue

            before = [t for t in closed if t.exit_time < now]      # only results known before this minute
            if places_used >= limits.maximum_open or taken >= limits.maximum_new_trades_per_day:
                continue
            if sum(t.profit < 0 for t in before) >= limits.losing_trades_before_pause:
                continue
            lost_today = max(0.0, -sum(t.profit for t in before))
            at_risk = sum(p.planned_loss for p in open_positions.values()) + sum(
                p.planned_loss for p in freed)                     # their results are not yet known
            if lost_today + at_risk + limits.risk_per_trade_rupees > limits.stop_new_trades_at_daily_loss_rupees:
                continue
            opened_now = [p for p in list(open_positions.values()) + freed if p.time == now]
            committed = cash_used_at_start + sum(p.price * p.quantity for p in opened_now)
            quantity = trade_quantity(raw, setup.stop_distance, limits.capital_rupees - committed, limits,
                                      settings.charges, slippage)
            if quantity < 1:
                continue
            price = worse_price(raw, setup.buy, slippage)
            stop = raw - setup.stop_distance if setup.buy else raw + setup.stop_distance
            planned = quantity * (setup.stop_distance + 2 * raw * slippage / 100) + round_trip_charges(
                raw * quantity, raw * quantity, settings.charges)
            position = _Open(setup, quantity, now, price, stop, planned, False)
            position.last = c
            taken += 1
            places_used += 1
            if (c.low <= stop) if setup.buy else (c.high >= stop):
                # the same candle reaches the stop; if it did not open past the level, the order cannot be known
                done = _close(day, position, now, stop, "stop", settings, slippage, unknown=not opened_past)
                closed.append(done)
                freed.append(position)
            else:
                open_positions[symbol] = position

    # 3. anything still open had no candle from the closing time on
    for symbol, position in open_positions.items():
        closed.append(_close(day, position, position.last.time, position.last.close, "data_ended", settings, slippage, True))
    return closed


def run_days(days, settings, slippage: float) -> list:
    """`days` yields (day, stock days) in date order, so a long history need not be held in memory."""
    trades, previous = [], None
    for day, stock_days in days:
        if previous is not None and day <= previous:
            raise ValueError("days must be in date order with no repeats")
        previous = day
        trades.extend(run_day(day, stock_days, settings, slippage))
    return trades


if __name__ == "__main__":
    print("The test engine is ready for made-up data only. Real history is not downloaded or loaded yet.")
    print("Plan and pass marks: docs/ORB_TEST_PLAN.md")
