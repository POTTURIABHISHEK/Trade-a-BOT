"""
market_history.py

WHAT IT DOES : Reads the saved past prices and recorded live quotes in data/.
WHY NEEDED   : Testing and indicators need history.
CHANGE IT    : when you want to add or replace a history provider.
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : PARTLY BUILT (stage 3): reading saved files only. A small Upstox sample download is in
               upstox_history.py and tools/download_sample.py; a full download is not built.

Nothing is repaired, filled in or silently dropped here. A row that cannot be read is reported, and the
data quality gate decides what happens. Prices are returned exactly as saved: NOT adjusted for splits or bonuses.
Prices here are floats for analysis. Convert through text before using one in money or order calculations.
"""
import csv
import math
from datetime import date, datetime
from pathlib import Path
from typing import NamedTuple

from ..shared.clock import INDIA

CANDLE_COLUMNS = ["datetime", "open", "high", "low", "close", "volume"]
NSE_DAILY_COLUMNS = ["symbol", "series", "isin", "open", "high", "low", "close", "prevclose", "qty", "value"]
QUOTE_COLUMNS = ["ts", "sym", "ltp", "open", "high", "low", "prev", "lstup", "bid", "bidq", "ask", "askq", "vol"]


class SourceError(Exception):
    """The file is missing or is not the expected kind of file."""


class Candle(NamedTuple):
    time: datetime          # start of the candle, India time (midnight for daily candles)
    open: float
    high: float
    low: float
    close: float
    volume: float


class Loaded(NamedTuple):
    rows: list
    unreadable: list        # (line number, reason)


def _number(text: str) -> float:
    value = float(text)
    if not math.isfinite(value):
        raise ValueError(f"not a real number: {text!r}")
    return value


def _rows(path: Path, columns: list):
    try:
        handle = open(path, newline="", encoding="utf-8")
    except OSError as error:
        raise SourceError(f"cannot open {path}: {type(error).__name__}") from error
    with handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if header != columns:
            raise SourceError(f"{Path(path).name}: unexpected columns {header}")
        for number, row in enumerate(reader, start=2):
            yield number, row


def load_candles(path: Path) -> Loaded:
    """A per-symbol file with columns datetime,open,high,low,close,volume (daily, hourly or 15-minute)."""
    rows, unreadable = [], []
    for number, row in _rows(path, CANDLE_COLUMNS):
        try:
            when, o, h, l, c, v = row
            rows.append(Candle(datetime.fromisoformat(when).replace(tzinfo=INDIA),
                               _number(o), _number(h), _number(l), _number(c), _number(v)))
        except ValueError as error:
            unreadable.append((number, str(error)))
    return Loaded(rows, unreadable)


class NseDailyRow(NamedTuple):
    symbol: str
    series: str
    isin: str
    candle: Candle
    previous_close: float


def load_nse_daily_file(path: Path) -> Loaded:
    """One NSE file holding every stock for one day. The day comes from the file name YYYYMMDD.csv."""
    try:
        day = datetime.strptime(Path(path).stem, "%Y%m%d").replace(tzinfo=INDIA)
    except ValueError as error:
        raise SourceError(f"file name is not a date: {Path(path).name}") from error
    rows, unreadable = [], []
    for number, row in _rows(path, NSE_DAILY_COLUMNS):
        try:
            symbol, series, isin, o, h, l, c, previous, quantity, _value = row
            candle = Candle(day, _number(o), _number(h), _number(l), _number(c), _number(quantity))
            rows.append(NseDailyRow(symbol, series, isin, candle, _number(previous)))
        except ValueError as error:
            unreadable.append((number, str(error)))
    return Loaded(rows, unreadable)


def nse_trading_days(folder: Path) -> list:
    """Days that have a saved NSE file. This cannot show a day whose file is missing."""
    days = []
    for path in Path(folder).glob("*.csv"):
        try:
            days.append(datetime.strptime(path.stem, "%Y%m%d").date())
        except ValueError:
            pass
    return sorted(days)


def is_weekend_special_session(day) -> bool:
    """A Saturday or Sunday NSE session (Budget day, Diwali special session, Saturday trial session)."""
    return day.weekday() >= 5


def index_trading_days(folder: Path) -> list:
    """
    Days that NIFTY and India VIX daily files must contain: NSE days without weekend special sessions.
    Owner decision, 1 Dec 2026: weekend special sessions are short sessions that index files often leave out,
    so they may be skipped. Weekday NSE days are still required.
    """
    return [d for d in nse_trading_days(folder) if not is_weekend_special_session(d)]


class Quote(NamedTuple):
    received: datetime              # when the old recorder saved the snapshot
    symbol: str
    last_price: float
    exchange_time: datetime | None  # last update time sent with the quote
    bid: float                      # best buying price offered (0 if absent)
    ask: float                      # best selling price offered (0 if absent)
    volume: float


def _update_time(text: str) -> datetime | None:
    """The update time in seconds. Some old days saved a date in words instead: that is kept as UNKNOWN,
    so the quote stays visible and the data gate blocks it."""
    try:
        seconds = float(text)
        return datetime.fromtimestamp(int(seconds), INDIA) if seconds > 0 else None
    except (ValueError, OverflowError, OSError):
        return None


def load_recorded_quotes(path: Path) -> Loaded:
    """One day of quotes saved by the old tool. File name starts with YYYYMMDD."""
    try:
        day: date = datetime.strptime(Path(path).name[:8], "%Y%m%d").date()
    except ValueError as error:
        raise SourceError(f"file name does not start with a date: {Path(path).name}") from error
    rows, unreadable, clock_cache = [], [], {}
    for number, row in _rows(path, QUOTE_COLUMNS):
        try:
            values = dict(zip(QUOTE_COLUMNS, row, strict=True))
            received = clock_cache.get(values["ts"])
            if received is None:
                moment = datetime.strptime(values["ts"], "%H:%M:%S.%f").time()
                received = clock_cache[values["ts"]] = datetime.combine(day, moment, INDIA)
            exchange_time = _update_time(values["lstup"])
            rows.append(Quote(received, values["sym"], _number(values["ltp"]), exchange_time,
                              _number(values["bid"] or "0"), _number(values["ask"] or "0"), _number(values["vol"] or "0")))
        except (ValueError, OverflowError, OSError) as error:
            unreadable.append((number, str(error)))
    return Loaded(rows, unreadable)
