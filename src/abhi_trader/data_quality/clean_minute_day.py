"""
clean_minute_day.py

WHAT IT DOES : Prepares one stock's 1-minute candles for one day by fixed rules, counting every change.
WHY NEEDED   : The test, and later paper and suggestions, must treat faulty candles in the same stated way.
CHANGE IT    : only with the owner's approval and before seeing results: it changes what the strategy sees.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT (stage 5), tested with made-up prices.

The 9:15 rule (choice A, approved by the owner on 29 Nov 2026): when the ONLY fault of the 9:15 candle is that
its open lies outside high-low, high or low is widened to include the open. Nothing else is corrected.
Saved files are never changed.

Late time stamps (choice A, approved by the owner on 29 Nov 2026): when at least half of a day's downloaded
stocks have a candle stamped 15:30, every time of that day is moved back one minute, before any other rule.
It looks at the whole day only to learn how the times were stamped, never to choose a trade.
"""
from datetime import time, timedelta

FIRST_MINUTE, LAST_MINUTE = time(9, 15), time(15, 29)
LATE_STAMP = time(15, 30)
LATE_SHARE = 0.5


def undo_late_stamps(day_candles: dict):
    """`day_candles` is {symbol: that day's raw candles}. Returns (candles to use, moved or not)."""
    with_candles = [candles for candles in day_candles.values() if candles]
    late = sum(any(c.time.time() == LATE_STAMP for c in candles) for candles in with_candles)
    if not with_candles or late < LATE_SHARE * len(with_candles):
        return day_candles, False
    minute = timedelta(minutes=1)
    return {symbol: [c._replace(time=c.time - minute) for c in candles]
            for symbol, candles in day_candles.items()}, True


def widen_opening_candle(candle):
    """Returns (candle, corrected). Corrects only the approved fault on the 9:15 candle."""
    only_open_is_outside = (
        candle.time.time() == FIRST_MINUTE and candle.open > 0 and candle.low > 0 and candle.volume >= 0
        and candle.low <= candle.close <= candle.high and not candle.low <= candle.open <= candle.high)
    if not only_open_is_outside:
        return candle, False
    return candle._replace(high=max(candle.high, candle.open), low=min(candle.low, candle.open)), True


def clean_day(candles: list, counts: dict):
    """Normal-hours candles, oldest first. Returns None when one time has two different candles.
    `counts` is added to, so every change can be reported."""
    def add(name, number=1):
        if number:
            counts[name] = counts.get(name, 0) + number

    by_time, outside, repeats = {}, 0, 0
    for candle in candles:
        if not FIRST_MINUTE <= candle.time.time() <= LAST_MINUTE or candle.time.second:
            outside += 1
        elif candle.time not in by_time:
            by_time[candle.time] = candle
        elif by_time[candle.time] == candle:
            repeats += 1
        else:
            add("stock-days left out: two different candles for one minute")
            return None
    add("candles outside 9:15 to 3:29 not used", outside)
    add("exact repeat candles used once", repeats)
    ready = [by_time[t] for t in sorted(by_time)]
    if ready:
        ready[0], corrected = widen_opening_candle(ready[0])
        add("9:15 candles widened to include the open", int(corrected))
    return ready
