"""
calculate_indicators.py

WHAT IT DOES : Calculates trend, momentum, price levels, volume, volatility and liquidity.
WHY NEEDED   : Strategies need these measurements.
CHANGE IT    : when you want to add or change an indicator.
BUILD STAGE  : 4 (Analysis)
STATUS       : BUILT (stage 4), tested with made-up prices. Whether any indicator helps to make money is NOT tested.

Every function answers None when there is not enough information. It never guesses.
To avoid using the future, first cut the candles with completed_candles(), then calculate.
Candles must already have passed the data quality check, and prices must not cross an unhandled split or bonus.
"""
from datetime import datetime, time, timedelta
from statistics import median

from ..shared.clock import require_aware

NORMAL_CLOSE = time(15, 30)      # special sessions end at other times: a calendar is still needed


def completed_candles(candles: list, interval_minutes: int | None, as_of: datetime) -> list:
    """Only candles that had FINISHED at `as_of`. interval_minutes None means daily candles."""
    require_aware(as_of)

    def finished_at(candle):
        if interval_minutes is None:
            return datetime.combine(candle.time.date(), NORMAL_CLOSE, candle.time.tzinfo)
        return candle.time + timedelta(minutes=interval_minutes)

    return [c for c in candles if finished_at(c) <= as_of]


def average(values: list, length: int):
    if length < 1 or len(values) < length:
        return None
    return sum(values[-length:]) / length


def exponential_average(values: list, length: int):
    """Starts from the simple average of the first `length` values."""
    if length < 1 or len(values) < length:
        return None
    result, weight = sum(values[:length]) / length, 2 / (length + 1)
    for value in values[length:]:
        result += (value - result) * weight
    return result


def true_ranges(candles: list) -> list:
    return [max(c.high - c.low, abs(c.high - p.close), abs(c.low - p.close)) for p, c in zip(candles, candles[1:])]


def average_true_range(candles: list, length: int = 14):
    """How far the price normally moves in one candle (Wilder's method)."""
    ranges = true_ranges(candles)
    if len(ranges) < length:
        return None
    result = sum(ranges[:length]) / length
    for value in ranges[length:]:
        result = (result * (length - 1) + value) / length
    return result


def relative_strength_index(closes: list, length: int = 14):
    """Momentum from 0 to 100 (Wilder's method). 50 when the price did not move at all."""
    if len(closes) < length + 1:
        return None
    changes = [b - a for a, b in zip(closes, closes[1:])]
    gain = sum(max(c, 0) for c in changes[:length]) / length
    loss = sum(max(-c, 0) for c in changes[:length]) / length
    for change in changes[length:]:
        gain = (gain * (length - 1) + max(change, 0)) / length
        loss = (loss * (length - 1) + max(-change, 0)) / length
    if gain == 0 and loss == 0:
        return 50.0
    return 100.0 if loss == 0 else 100 - 100 / (1 + gain / loss)


def efficiency(values: list, length: int):
    """Net change divided by total movement over the last `length` steps: 1 is a straight line, 0 goes nowhere."""
    if length < 1 or len(values) < length + 1:
        return None
    part = values[-(length + 1):]
    travelled = sum(abs(b - a) for a, b in zip(part, part[1:]))
    return 0.0 if travelled == 0 else abs(part[-1] - part[0]) / travelled


def session_average_price(candles: list):
    """VWAP of the NEWEST day in the list: average traded price weighted by volume."""
    if not candles:
        return None
    day = [c for c in candles if c.time.date() == candles[-1].time.date()]
    volume = sum(c.volume for c in day)
    if volume <= 0:
        return None
    return sum((c.high + c.low + c.close) / 3 * c.volume for c in day) / volume


def previous_high_low(candles: list, length: int):
    """Highest and lowest price of the `length` candles BEFORE the newest one."""
    if len(candles) < length + 1:
        return None
    before = candles[-(length + 1):-1]
    return max(c.high for c in before), min(c.low for c in before)


def volume_ratio(candles: list, length: int):
    """Newest candle's volume compared with the middle volume of the `length` candles before it."""
    if len(candles) < length + 1:
        return None
    usual = median(c.volume for c in candles[-(length + 1):-1])
    return None if usual <= 0 else candles[-1].volume / usual


def volume_so_far_ratio(intraday: list, days: int):
    """Today's volume up to the newest candle, compared with the same clock time on earlier days."""
    if not intraday:
        return None
    today, cut = intraday[-1].time.date(), intraday[-1].time.time()
    totals = {}
    for c in intraday:
        if c.time.time() <= cut:
            totals[c.time.date()] = totals.get(c.time.date(), 0) + c.volume
    earlier = [totals[d] for d in sorted(totals) if d < today][-days:]
    if len(earlier) < days or median(earlier) <= 0:
        return None
    return totals[today] / median(earlier)


def typical_traded_value(candles: list, length: int = 20):
    """Middle value of price x volume: a simple measure of how easy a stock is to trade."""
    if len(candles) < length:
        return None
    return median(c.close * c.volume for c in candles[-length:])


def technical_facts(daily: list) -> dict:
    """One stock's daily facts. Pass only completed candles."""
    closes = [c.close for c in daily]
    atr = average_true_range(daily)
    levels = previous_high_low(daily, 20)
    return {
        "close": closes[-1] if closes else None,
        "average_20_days": average(closes, 20),
        "average_50_days": average(closes, 50),
        "momentum_rsi_14": relative_strength_index(closes),
        "efficiency_20_days": efficiency(closes, 20),
        "normal_daily_movement_atr_14": atr,
        "normal_daily_movement_percent": None if atr is None else atr / closes[-1] * 100,
        "previous_20_day_high": None if levels is None else levels[0],
        "previous_20_day_low": None if levels is None else levels[1],
        "volume_compared_with_usual": volume_ratio(daily, 20),
        "typical_traded_value_20_days": typical_traded_value(daily),
    }
