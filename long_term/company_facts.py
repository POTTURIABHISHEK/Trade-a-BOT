"""
company_facts.py

WHAT IT DOES : Works out the long-term facts of one share from its adjusted daily prices: returns over 1 to 10
               years beside NIFTY, year by year with dividends, largest fall, price swing, traded value, chart points.
WHY NEEDED   : The long-term screen must show measured facts only, and "not known" wherever the data cannot support one.
CHANGE IT    : only by changing docs/LONG_TERM_PLAN.md section 3 first.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT, tested with made-up prices. Information only: no score, rank or suggestion.

A figure that spans an untrusted price break (an unrecorded split, a demerger, a record that disagrees with the
price) is None, never estimated.
"""
import math
from bisect import bisect_left, bisect_right
from datetime import date, timedelta
from statistics import median, pstdev
from typing import NamedTuple

BREAK_DOWN, BREAK_UP = 0.76, 1.32       # same limits as the short-term data check
WINDOW_YEARS = (1, 3, 5, 10)
START_ROOM_DAYS = 10                    # the first saved day may be this late after a window's start
NIFTY_ROOM_DAYS = 7
SWING_DAYS, VALUE_DAYS, YEAR_DAYS = 250, 120, 250
FEWEST_SWING_MOVES = 60
SHORT_YEAR_DAYS = 20                    # a year that ends this many days before its last market day is "part year"

RECORDED_BREAK = "recorded demerger, scheme of arrangement or similar"
RECORDED_RIGHTS = "recorded rights issue"
SMALL_RIGHTS = "recorded rights issue, small effect (prices not adjusted for it)"
RIGHTS_SMALL_FROM = 0.90                # a rights issue whose ex-date open stays above this share of the day before
RECORD_DISAGREES = "split or bonus record disagrees with the price"
LOOKS_LIKE_SPLIT = "looks like a split or bonus with no record"
LARGE_MOVE = "large overnight move"


class History(NamedTuple):
    days: list            # dates, oldest first
    open: list            # adjusted for recorded splits and bonuses
    high: list
    low: list
    close: list
    real_close: list      # as traded
    value: list           # rupees traded that day
    eq: list              # True when traded in the normal EQ series


class Break(NamedTuple):
    row: int              # first row at the new price
    day: date
    ratio: float          # open / previous adjusted close
    kind: str
    untrusted: bool


def find_breaks(h: History, recorded: dict, split_name) -> list:
    """recorded: {row: RECORDED_BREAK, RECORDED_RIGHTS or RECORD_DISAGREES}. split_name(ratio) names a common split ratio or None."""
    found = []
    for i in range(1, len(h.days)):
        ratio = h.open[i] / h.close[i - 1]
        if i in recorded and recorded[i] == RECORDED_RIGHTS and ratio > RIGHTS_SMALL_FROM:
            found.append(Break(i, h.days[i], ratio, SMALL_RIGHTS, False))
        elif i in recorded:
            found.append(Break(i, h.days[i], ratio, recorded[i], True))
        elif ratio <= BREAK_DOWN or ratio >= BREAK_UP:
            named = split_name(ratio)
            found.append(Break(i, h.days[i], ratio, LOOKS_LIKE_SPLIT if named else LARGE_MOVE, bool(named)))
    return found


def trusted_from(breaks: list) -> int:
    """First row after the last untrusted break (0 when there is none)."""
    return max((b.row for b in breaks if b.untrusted), default=0)


def spans_untrusted(breaks: list, start: int, end: int) -> bool:
    return any(b.untrusted and start < b.row <= end for b in breaks)


def years_before(day: date, years: int) -> date:
    try:
        return day.replace(year=day.year - years)
    except ValueError:                                     # 29 February
        return day.replace(year=day.year - years, day=28)


def start_row(h: History, target: date):
    """First row on or after `target`, if it is within START_ROOM_DAYS of it."""
    i = bisect_left(h.days, target)
    if i >= len(h.days) or h.days[i] > target + timedelta(days=START_ROOM_DAYS):
        return None
    return i


def per_year(change, years: float):
    if change is None or years <= 0 or change <= -1:
        return None
    return (1 + change) ** (1 / years) - 1


class Nifty:
    def __init__(self, closes: dict):
        self.days = sorted(closes)
        self.closes = closes

    def at(self, day: date):
        i = bisect_right(self.days, day) - 1
        if i < 0 or (day - self.days[i]).days > NIFTY_ROOM_DAYS:
            return None
        return self.closes[self.days[i]]

    def change(self, start: date, end: date):
        a, b = self.at(start), self.at(end)
        return None if a is None or b is None else b / a - 1


def windows(h: History, breaks: list, nifty: Nifty) -> list:
    last = len(h.days) - 1
    out = []
    for years in WINDOW_YEARS:
        target = years_before(h.days[last], years)
        i = start_row(h, target)
        row = {"years": years, "from": None, "to": h.days[last].isoformat(), "change": None, "perYear": None,
               "niftyChange": None, "niftyPerYear": None, "notKnownBecause": None}
        if i is None:
            row["notKnownBecause"] = "not enough saved history"
        else:
            row["from"] = h.days[i].isoformat()
            span = (h.days[last] - h.days[i]).days / 365.25
            n = nifty.change(h.days[i], h.days[last])
            row["niftyChange"], row["niftyPerYear"] = _r(n), _r(per_year(n, span) if years > 1 else None)
            if spans_untrusted(breaks, i, last):
                row["notKnownBecause"] = "an untrusted price break falls inside"
            else:
                c = h.close[last] / h.close[i] - 1
                row["change"], row["perYear"] = _r(c), _r(per_year(c, span) if years > 1 else None)
        out.append(row)
    return out


def year_by_year(h: History, breaks: list, nifty: Nifty, dividends: list, last_market_day: dict) -> list:
    """dividends: [(day, rupees, yield or None)]. last_market_day: {year: last market day saved in that year}."""
    out = []
    for year in sorted({d.year for d in h.days}):
        rows = [i for i, d in enumerate(h.days) if d.year == year]
        first, end = rows[0], rows[-1]
        start = first - 1 if first > 0 and h.days[first - 1].year == year - 1 else first
        part = start == first or (last_market_day[year] - h.days[end]).days > SHORT_YEAR_DAYS
        paid = [(r, y) for d, r, y in dividends if d.year == year]
        change = None if spans_untrusted(breaks, start, end) or start == end else h.close[end] / h.close[start] - 1
        out.append({
            "year": year, "from": h.days[start].isoformat(), "to": h.days[end].isoformat(), "partYear": part,
            "change": _r(change), "niftyChange": _r(nifty.change(h.days[start], h.days[end])),
            "dividendRupees": round(sum(r for r, _ in paid), 4) if paid else 0.0,
            "dividendYield": _r(sum(y for _, y in paid)) if paid and all(y is not None for _, y in paid) else
            (0.0 if not paid else None),
        })
    return out


def largest_fall(h: History, start: int) -> dict:
    peak, best = start, (0.0, start, start)
    for i in range(start, len(h.close)):
        if h.close[i] > h.close[peak]:
            peak = i
        fall = h.close[i] / h.close[peak] - 1
        if fall < best[0]:
            best = (fall, peak, i)
    fall, top, low = best
    back = next((i for i in range(low + 1, len(h.close)) if h.close[i] >= h.close[top]), None)
    return {"fall": _r(fall), "highDay": h.days[top].isoformat(), "lowDay": h.days[low].isoformat(),
            "backToHighDay": h.days[back].isoformat() if back is not None and fall < 0 else None,
            "since": h.days[start].isoformat()}


def price_swing(h: History, start: int):
    first = max(start + 1, len(h.close) - SWING_DAYS)
    moves = [math.log(h.close[i] / h.close[i - 1]) for i in range(first, len(h.close))]
    return _r(pstdev(moves) * math.sqrt(YEAR_DAYS)) if len(moves) >= FEWEST_SWING_MOVES else None


def trading(h: History, sessions: list) -> dict:
    recent = sessions[-YEAR_DAYS:]
    since = recent[0] if recent else date.min
    rows = [i for i in range(len(h.days)) if h.days[i] >= since]
    values = list(h.value[-VALUE_DAYS:])
    return {"medianValue": round(median(values)) if values else None, "daysTraded": len(rows),
            "marketDays": len(recent), "daysOutsideEq": sum(1 for i in rows if not h.eq[i])}


def year_range(h: History, start: int, sessions: list) -> dict:
    since = sessions[-YEAR_DAYS] if len(sessions) >= YEAR_DAYS else sessions[0]
    rows = [i for i in range(start, len(h.days)) if h.days[i] >= since]
    if not rows:
        return {"high": None, "low": None, "since": None}
    return {"high": round(max(h.high[i] for i in rows), 2), "low": round(min(h.low[i] for i in rows), 2),
            "since": h.days[rows[0]].isoformat()}


def chart(h: History, start: int, nifty: Nifty) -> list:
    """Month-end points since `start`, share and NIFTY both 100 at the first point."""
    points, base, nifty_base = [], h.close[start], nifty.at(h.days[start])
    for i in range(start, len(h.days)):
        last_of_month = i == len(h.days) - 1 or h.days[i + 1].month != h.days[i].month
        if i == start or last_of_month:
            n = nifty.at(h.days[i])
            points.append([h.days[i].isoformat(), round(h.close[i] / base * 100, 2),
                           round(n / nifty_base * 100, 2) if n is not None and nifty_base else None])
    return points


def dividend_rows(h: History, paid: list) -> list:
    """paid: [Dividend]. Adds the yield on the real close of the day before the ex-date."""
    out = []
    for d in paid:
        i = bisect_left(h.days, d.day)
        before = h.real_close[i - 1] if 0 < i <= len(h.days) else None
        out.append({"day": d.day.isoformat(), "rupees": d.rupees, "text": d.text,
                    "yield": _r(d.rupees / before) if before else None})
    return out


def _r(x, places: int = 5):
    return None if x is None else round(x, places)
