"""
technical_factors.py

WHAT IT DOES : Works out the 8 technical long-term factors of one share as of one row (trend, 12-month and 3-year
               strength against NIFTY, distance from the 1-year high, price swing, largest fall, traded value,
               exchange restrictions), each with its side and the reason.
WHY NEEDED   : The deciding factors must be measured the same way for every share and every day, and tested.
CHANGE IT    : only by changing docs/LONG_TERM_FACTORS_PLAN.md section 2 first.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT, tested with made-up prices. A readout, not a suggestion.

A factor whose look-back crosses an untrusted price break, or lacks rows, is "not known".
"""
import math
from statistics import median, pstdev

import company_facts as facts

SUPPORTS, AGAINST, NEUTRAL, NOT_KNOWN = "supports", "against", "neutral", "not known"
GROUP = "technical"
SOURCE = "NSE daily prices, adjusted for recorded splits and bonuses; NIFTY 50 closes"

TREND_ROWS, TREND_BAND = 200, 0.02
MOMENTUM_FROM, MOMENTUM_TO, MOMENTUM_BAND = 252, 21, 0.05
STRENGTH_YEARS, STRENGTH_BAND = 3, 0.03
HIGH_ROWS, HIGH_NEAR, HIGH_FAR = 250, -0.15, -0.40
SWING_ROWS, SWING_LOW, SWING_HIGH = 250, 0.30, 0.50
FALL_YEARS, FALL_SMALL, FALL_DEEP = 3, -0.35, -0.60
VALUE_ROWS, VALUE_HIGH, VALUE_LOW = 120, 5e7, 5e6
EQ_ROWS = 250


def factor(key: str, name: str, value, side: str, why: str, shown=None, group: str = GROUP, source: str = SOURCE) -> dict:
    return {"key": key, "group": group, "name": name, "value": value, "shown": shown, "side": side, "why": why,
            "source": source}


def unknown(key: str, name: str, why: str) -> dict:
    return factor(key, name, None, NOT_KNOWN, why)


def side_of(x, good_from, bad_from, higher_is_better: bool = True) -> str:
    if higher_is_better:
        return SUPPORTS if x >= good_from else AGAINST if x <= bad_from else NEUTRAL
    return SUPPORTS if x <= good_from else AGAINST if x >= bad_from else NEUTRAL


def pct(x) -> str:
    return f"{x * 100:+.1f}%"


def _clean_from(h, breaks, start: int, t: int) -> bool:
    return start >= 0 and not facts.spans_untrusted(breaks, start, t)


def trend(h, breaks, t: int) -> dict:
    name = "Long trend (200-day average)"
    start = t - TREND_ROWS + 1
    if not _clean_from(h, breaks, start, t):
        return unknown("trend", name, "fewer than 200 clean trading days")
    x = h.close[t] / (sum(h.close[start:t + 1]) / TREND_ROWS) - 1
    s = side_of(x, TREND_BAND, -TREND_BAND)
    return factor("trend", name, round(x, 5), s, f"close is {pct(x)} against its 200-day average", pct(x))


def momentum(h, breaks, t: int, nifty) -> dict:
    name = "12-month strength against NIFTY"
    a, b = t - MOMENTUM_FROM, t - MOMENTUM_TO
    if not _clean_from(h, breaks, a, t):
        return unknown("momentum", name, "fewer than 252 clean trading days")
    n = nifty.change(h.days[a], h.days[b])
    if n is None:
        return unknown("momentum", name, "NIFTY close missing for those dates")
    own = h.close[b] / h.close[a] - 1
    x = own - n
    return factor("momentum", name, round(x, 5), side_of(x, MOMENTUM_BAND, -MOMENTUM_BAND),
                  f"{pct(own)} from {h.days[a]} to {h.days[b]} against NIFTY {pct(n)}", f"{x * 100:+.1f} pts")


def strength3(h, breaks, t: int, nifty) -> dict:
    name = "3-year strength against NIFTY"
    start = facts.start_row(h, facts.years_before(h.days[t], STRENGTH_YEARS))
    if start is None or start >= t or not _clean_from(h, breaks, start, t):
        return unknown("strength3", name, "3 clean years of prices are not saved")
    span = (h.days[t] - h.days[start]).days / 365.25
    own = facts.per_year(h.close[t] / h.close[start] - 1, span)
    n = facts.per_year(nifty.change(h.days[start], h.days[t]), span)
    if own is None or n is None:
        return unknown("strength3", name, "NIFTY close missing for those dates")
    x = own - n
    return factor("strength3", name, round(x, 5), side_of(x, STRENGTH_BAND, -STRENGTH_BAND),
                  f"{pct(own)} a year since {h.days[start]} against NIFTY {pct(n)} a year", f"{x * 100:+.1f} pts/yr")


def from_high(h, breaks, t: int) -> dict:
    name = "Distance from 1-year high"
    start = t - HIGH_ROWS + 1
    if not _clean_from(h, breaks, start, t):
        return unknown("fromHigh", name, "fewer than 250 clean trading days")
    top = max(range(start, t + 1), key=lambda i: h.close[i])
    x = h.close[t] / h.close[top] - 1
    return factor("fromHigh", name, round(x, 5), side_of(x, HIGH_NEAR, HIGH_FAR),
                  f"close is {pct(x)} from the high close of {h.days[top]}", pct(x))


def swing(h, breaks, t: int) -> dict:
    name = "Price swing (a year)"
    start = t - SWING_ROWS
    if not _clean_from(h, breaks, start, t):
        return unknown("swing", name, "fewer than 250 clean trading days")
    x = pstdev([math.log(h.close[i] / h.close[i - 1]) for i in range(start + 1, t + 1)]) * math.sqrt(facts.YEAR_DAYS)
    return factor("swing", name, round(x, 5), side_of(x, SWING_LOW, SWING_HIGH, higher_is_better=False),
                  f"daily moves over the last 250 trading days come to {x * 100:.0f}% a year", f"{x * 100:.0f}%")


def fall3(h, breaks, t: int) -> dict:
    name = "Largest fall in 3 years"
    start = facts.start_row(h, facts.years_before(h.days[t], FALL_YEARS))
    if start is None or start >= t or not _clean_from(h, breaks, start, t):
        return unknown("fall3", name, "3 clean years of prices are not saved")
    peak, worst, top, low = start, 0.0, start, start
    for i in range(start, t + 1):
        if h.close[i] > h.close[peak]:
            peak = i
        drop = h.close[i] / h.close[peak] - 1
        if drop < worst:
            worst, top, low = drop, peak, i
    s = SUPPORTS if worst > FALL_SMALL else AGAINST if worst <= FALL_DEEP else NEUTRAL
    why = f"fell {-worst * 100:.1f}% from {h.days[top]} to {h.days[low]}" if worst < 0 else "no fall from a high close"
    return factor("fall3", name, round(worst, 5), s, why, pct(worst))


def liquidity(h, t: int) -> dict:
    name = "Traded value a day"
    rows = h.value[max(0, t - VALUE_ROWS + 1):t + 1]
    if len(rows) < VALUE_ROWS // 2:
        return unknown("liquidity", name, "fewer than 60 trading days")
    x = median(rows)
    s = SUPPORTS if x >= VALUE_HIGH else AGAINST if x < VALUE_LOW else NEUTRAL
    return factor("liquidity", name, round(x), s, f"median Rs {x / 1e7:.2f} crore a day over the last "
                  f"{len(rows)} trading days", f"Rs {x / 1e7:.2f} cr")


def restricted(h, t: int) -> dict:
    name = "Exchange restrictions"
    rows = range(max(0, t - EQ_ROWS + 1), t + 1)
    if len(rows) < EQ_ROWS // 2:
        return unknown("restricted", name, "fewer than 125 trading days")
    x = sum(1 for i in rows if not h.eq[i])
    why = "always traded in the normal EQ series" if x == 0 else \
        f"{x} of the last {len(rows)} trading days outside EQ (restricted or warned by the exchange)"
    return factor("restricted", name, x, SUPPORTS if x == 0 else AGAINST, why, f"{x} days")


def all_factors(h, breaks, nifty, t: int | None = None) -> list:
    t = len(h.days) - 1 if t is None else t
    return [trend(h, breaks, t), momentum(h, breaks, t, nifty), strength3(h, breaks, t, nifty),
            from_high(h, breaks, t), swing(h, breaks, t), fall3(h, breaks, t), liquidity(h, t), restricted(h, t)]
