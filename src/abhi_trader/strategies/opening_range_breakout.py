"""
opening_range_breakout.py

WHAT IT DOES : Turns each stock's first minutes into a buy or short setup and keeps the busiest ones.
WHY NEEDED   : The test, and later paper and suggestions, must use the same decision code.
CHANGE IT    : when you want a new version of this idea (numbers are in config/orb_test.toml).
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT (stage 5, first part), tested with made-up prices. NOT APPROVED and NOT shown to make money.

Uses only the opening candles and facts known from earlier days.
"""
from datetime import timedelta
from typing import NamedTuple


class StockDay(NamedTuple):
    symbol: str
    daily_movement_share: float       # 14-day ATR divided by the previous close, from earlier days only
    usual_opening_volume: float       # average opening volume of the earlier sessions
    candles: list                     # today's 1-minute candles, oldest first
    # NSE's official opening price of today. Used for the price floor, because saved older prices are lowered after
    # later splits and bonuses (fix approved by the owner on 29 Nov 2026, before any result)
    day_open: float | None = None


class Setup(NamedTuple):
    symbol: str
    buy: bool                         # False means short
    level: float                      # enter when the price reaches this
    stop_distance: float              # rupees per share
    relative_volume: float


def opening_candles(candles: list, minutes: int):
    """The candles of the first `minutes` from 9:15, or None unless every one is present and possible."""
    if not candles:
        return None
    start = candles[0].time.replace(hour=9, minute=15, second=0, microsecond=0)
    wanted = [start + timedelta(minutes=i) for i in range(minutes)]
    found = [c for c in candles if start <= c.time < start + timedelta(minutes=minutes)]
    if [c.time for c in found] != wanted or any(is_impossible(c) for c in found):
        return None
    return found


def is_impossible(c) -> bool:
    return not (c.low > 0 and c.low <= min(c.open, c.close) and c.high >= max(c.open, c.close) and c.volume >= 0)


def setup_for(stock: StockDay, stocks_rules, signal_rules):
    opening = opening_candles(stock.candles, signal_rules.opening_minutes)
    if opening is None or stock.usual_opening_volume <= 0:
        return None
    first, last = opening[0].open, opening[-1].close
    if stock.day_open is None or stock.day_open < stocks_rules.minimum_price or last == first:
        return None
    if stock.daily_movement_share * 100 < stocks_rules.minimum_daily_movement_percent:
        return None
    relative = sum(c.volume for c in opening) / stock.usual_opening_volume
    if relative < signal_rules.minimum_relative_volume:
        return None
    buy = last > first
    level = max(c.high for c in opening) if buy else min(c.low for c in opening)
    distance = signal_rules.stop_share_of_daily_movement * stock.daily_movement_share * level
    return Setup(stock.symbol, buy, level, distance, relative)


def pick_setups(day: list, stocks_rules, signal_rules) -> list:
    """The highest relative volume first. Ties are ordered by name so a test always repeats exactly."""
    found = [s for s in (setup_for(stock, stocks_rules, signal_rules) for stock in day) if s]
    return sorted(found, key=lambda s: (-s.relative_volume, s.symbol))[:signal_rules.top_stocks]
