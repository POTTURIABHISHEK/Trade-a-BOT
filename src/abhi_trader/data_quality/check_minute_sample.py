"""
check_minute_sample.py

WHAT IT DOES : Checks 1-minute candles for gaps and impossible values, compares each day with the NSE daily
               figures, and counts how often one candle cannot show whether entry or stop came first.
WHY NEEDED   : New data must be shown to be usable before a large download or any strategy test.
CHANGE IT    : when you want another check on new price data.
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT (stage 3), tested with made-up prices. It does NOT test whether any strategy makes money.

Nothing is repaired or dropped. It reports numbers; it does not declare the data good.
"""
from datetime import time, timedelta
from statistics import median

FIRST_MINUTE, LAST_MINUTE = time(9, 15), time(15, 29)     # normal day; special sessions are only reported
FULL_DAY_MINUTES = 375


def _broken(c) -> bool:
    return not (c.low > 0 and c.low <= min(c.open, c.close) and c.high >= max(c.open, c.close) and c.volume >= 0)


def by_day(candles) -> dict:
    days = {}
    for candle in candles:
        days.setdefault(candle.time.date(), []).append(candle)
    return days


def check_against_nse(candles, nse: dict, tolerance_percent: float) -> dict:
    """`nse` maps day -> NSE daily candle for the same stock, for every day that should be present."""
    days = by_day(candles)
    result = {"nse_days": len(nse), "days_received": len(days),
              "days_missing": sorted(set(nse) - set(days)), "days_not_in_nse": sorted(set(days) - set(nse)),
              "candles": len(candles), "broken_candles": sum(map(_broken, candles)),
              "repeated_times": len(candles) - len({c.time for c in candles}),
              "outside_normal_hours": 0, "missing_minutes": 0, "days_with_missing_minutes": 0,
              "largest_missing_in_a_day": 0, "differences": [], "volume_ratios": []}
    for day, bars in sorted(days.items()):
        normal = {c.time.time() for c in bars
                  if FIRST_MINUTE <= c.time.time() <= LAST_MINUTE and c.time.second == 0}
        result["outside_normal_hours"] += sum(not FIRST_MINUTE <= c.time.time() <= LAST_MINUTE for c in bars)
        if day not in nse:
            continue
        missing = FULL_DAY_MINUTES - len(normal)
        if missing:
            result["missing_minutes"] += missing
            result["days_with_missing_minutes"] += 1
            result["largest_missing_in_a_day"] = max(result["largest_missing_in_a_day"], missing)
        official = nse[day]
        for name, ours, theirs in (("open", bars[0].open, official.open),
                                   ("high", max(c.high for c in bars), official.high),
                                   ("low", min(c.low for c in bars), official.low)):
            if theirs <= 0 or abs(ours / theirs - 1) * 100 > tolerance_percent:
                result["differences"].append((day, name, ours, theirs))
        if official.volume > 0:
            result["volume_ratios"].append(sum(c.volume for c in bars) / official.volume)
    ratios = result.pop("volume_ratios")
    result["middle_volume_ratio"] = median(ratios) if ratios else None
    result["differing_days"] = len({d[0] for d in result["differences"]})
    return result


def daily_atr_before(nse_days: list, day, length: int = 14):
    """Average true range from the NSE days BEFORE `day`. None if short, or if a move over 20% (possible split)
    sits inside the window."""
    before = [c for c in nse_days if c.time.date() < day][-(length + 1):]
    if len(before) < length + 1:
        return None
    ranges = []
    for previous, c in zip(before, before[1:]):
        if previous.close <= 0 or abs(c.close / previous.close - 1) > 0.20:
            return None
        ranges.append(max(c.high - c.low, abs(c.high - previous.close), abs(c.low - previous.close)))
    return sum(ranges) / length


def count_unknown_order(candles, nse_days: list, *, candle_minutes: int = 1, range_minutes: int = 5,
                        stop_share_of_atr: float = 0.10) -> dict:
    """For the paper's opening range entry: on how many entries could the stop level also have been
    reached in the entry candle, in an order the candle cannot show? No volume filter. No profit is calculated."""
    counts = {"days_measured": 0, "days_skipped": 0, "entries": 0, "order_unknown": 0}
    for day, bars in sorted(by_day(candles).items()):
        atr = daily_atr_before(nse_days, day)
        start = bars[0].time.replace(hour=9, minute=15, second=0, microsecond=0)
        opening = [c for c in bars if start <= c.time < start + timedelta(minutes=range_minutes)]
        needed = range_minutes // candle_minutes                 # every candle of the opening range must be there
        if not atr or len({c.time for c in opening}) != needed or any(map(_broken, bars)):
            counts["days_skipped"] += 1
            continue
        counts["days_measured"] += 1
        if opening[-1].close == opening[0].open:
            continue
        up = opening[-1].close > opening[0].open
        level = max(c.high for c in opening) if up else min(c.low for c in opening)
        distance = stop_share_of_atr * atr
        for c in bars:
            if c.time < start + timedelta(minutes=range_minutes):
                continue
            if (c.high >= level) if up else (c.low <= level):
                counts["entries"] += 1
                opened_beyond = c.open >= level if up else c.open <= level      # entry came first: order is known
                reached = c.low <= level - distance if up else c.high >= level + distance
                counts["order_unknown"] += (not opened_beyond) and reached
                break
    return counts
