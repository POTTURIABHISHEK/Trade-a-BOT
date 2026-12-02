"""
prepare_test_days.py

WHAT IT DOES : For one past day, chooses the stock list and the earlier-day facts the strategy may know.
WHY NEEDED   : A test that uses today's stock list or later prices would look better than real life.
CHANGE IT    : when you want to change how test stocks are chosen.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT (stage 5), tested with made-up prices. Symbol renames are not joined in the NSE history.

The stock list is the busiest stocks by money traded on EARLIER days. It is not the NIFTY 200.
"""
from bisect import bisect_left
from datetime import date
from statistics import median
from typing import NamedTuple

from abhi_trader.data_quality.check_minute_sample import daily_atr_before
from abhi_trader.sources.market_history import load_nse_daily_file
from abhi_trader.strategies.opening_range_breakout import StockDay, opening_candles

ATR_HISTORY_DAYS = 40


class NseHistory(NamedTuple):
    sessions: list           # every day with an NSE file, oldest first
    money: dict              # day -> {symbol: close price x shares}
    candles: dict            # symbol -> its daily candles, oldest first
    days: dict               # symbol -> the dates of those candles
    isins: dict              # symbol -> every ISIN seen for it, newest last


def build_nse_history(rows_by_day) -> NseHistory:
    """`rows_by_day` yields (day, NSE daily rows) in date order. Only series EQ is used."""
    history = NseHistory([], {}, {}, {}, {})
    for day, rows in rows_by_day:
        history.sessions.append(day)
        today = history.money[day] = {}
        for row in rows:
            if row.series != "EQ":
                continue
            today[row.symbol] = row.candle.close * row.candle.volume
            history.candles.setdefault(row.symbol, []).append(row.candle)
            history.days.setdefault(row.symbol, []).append(day)
            seen = history.isins.setdefault(row.symbol, [])
            if row.isin in seen:
                seen.remove(row.isin)
            seen.append(row.isin)
    return history


def load_nse_history(folder, first: date, last: date, earlier_files: int = 60) -> NseHistory:
    files = sorted(p for p in folder.glob("*.csv") if p.stem.isdigit())
    start, end = first.strftime("%Y%m%d"), last.strftime("%Y%m%d")
    before = [p for p in files if p.stem < start]
    # [-0:] would mean "everything", so zero is handled on its own
    chosen = (before[-earlier_files:] if earlier_files else []) + [p for p in files if start <= p.stem <= end]

    def rows():
        for path in chosen:
            loaded = load_nse_daily_file(path).rows
            if loaded:
                yield loaded[0].candle.time.date(), loaded
    return build_nse_history(rows())


def newest_isins(folder, files: int = 60) -> dict:
    """{symbol: ISINs in the NEWEST NSE files}. Used only to recognise a stock in Kotak's list of today, because
    an ISIN can change (for example after a share split). It is never used to choose or trade stocks."""
    found = {}
    for path in sorted(p for p in folder.glob("*.csv") if p.stem.isdigit())[-files:]:
        for row in load_nse_daily_file(path).rows:
            if row.series == "EQ":
                seen = found.setdefault(row.symbol, [])
                if row.isin not in seen:
                    seen.append(row.isin)
    return found


def choose_universe(history: NseHistory, day, size: int, lookback: int) -> list:
    """A stock must have traded on every one of the earlier days. Today's figures are never read."""
    end = bisect_left(history.sessions, day)
    if end < lookback:
        return []
    window = [history.money[d] for d in history.sessions[end - lookback:end]]
    common = set(window[0]).intersection(*window[1:])
    return sorted(common, key=lambda s: (-median(values[s] for values in window), s))[:size]


def prepare_day(day, history: NseHistory, chosen: list, volume_sessions: list, minute_today: dict,
                opening_volumes: dict, settings):
    """Returns (stock days, skipped {reason: count}).
    `volume_sessions` are the earlier NORMAL sessions, oldest first.
    `minute_today` maps symbol -> today's cleaned 1-minute candles.
    `opening_volumes` maps symbol -> {earlier day: opening volume}; see opening_volume()."""
    days_needed = settings.signal.volume_average_days
    earlier = [d for d in volume_sessions if d < day][-days_needed:]
    ready, skipped = [], {}

    def skip(reason):
        skipped[reason] = skipped.get(reason, 0) + 1

    for symbol in chosen:
        candles = minute_today.get(symbol)
        if not candles:
            skip("no minute data today")
            continue
        days = history.days.get(symbol, [])
        end = bisect_left(days, day)
        if end >= len(days) or days[end] != day:
            skip("no NSE price for today")
            continue
        day_open = history.candles[symbol][end].open
        before = history.candles.get(symbol, [])[max(0, end - ATR_HISTORY_DAYS):end]
        atr = daily_atr_before(before, day)
        if atr is None:
            skip("daily history short or has a move over 20% (possible split)")
            continue
        volumes = opening_volumes.get(symbol, {})
        if len(earlier) < days_needed or any(d not in volumes for d in earlier):
            skip("earlier opening volume missing")
            continue
        usual = sum(volumes[d] for d in earlier) / days_needed
        # a share of price, so it still fits if the minute prices are adjusted differently from NSE's daily files
        ready.append(StockDay(symbol, atr / before[-1].close, usual, candles, day_open))
    return ready, skipped


def opening_volume(candles: list, minutes: int):
    """Opening volume of one finished day, or None if any opening candle is missing."""
    opening = opening_candles(candles, minutes)
    return None if opening is None else sum(c.volume for c in opening)
