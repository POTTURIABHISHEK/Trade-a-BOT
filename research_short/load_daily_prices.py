"""
load_daily_prices.py

WHAT IT DOES : Reads the NSE daily files into one price history per share, adjusts it for splits and bonuses,
               and chooses each day's share list and market index from earlier days only.
WHY NEEDED   : Swing rules need long, comparable price histories, including shares that later stopped trading.
CHANGE IT    : only by changing docs/SHORT_TERM_TEST_PLAN.md first.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT, tested with made-up files.

It never opens a file dated 2025 or later.
"""
from array import array
from bisect import bisect_left
from statistics import median

import check_daily_data as files
import corporate_actions as corporate

UNIVERSE_SIZE, UNIVERSE_DAYS, UNIVERSE_FEWEST, UNIVERSE_EVERY, RECENT_DAYS = 200, 120, 60, 21, 5
SMALLEST_PRICE = 100.0
INDEX_AVERAGE = 200
RECORD_ROOM = 0.25
FIELDS = ("open", "high", "low", "close", "volume", "value")


class Share:
    def __init__(self, name):
        self.name = name
        self.isin = ""                             # last ISIN seen (information only; used by the long-term screen)
        self.days = array("i")                     # positions in the list of trading days
        self.eq = array("b")                       # 1 when traded in series EQ that day
        for field in FIELDS:
            setattr(self, field, array("d"))
        self.real_close = array("d")               # before any adjustment
        self.real_open = array("d")
        self.blocked = []                          # day positions of rights and demergers (announced in advance)
        self.unclear = []                          # record and price disagree: known only from that day's price

    def at(self, day: int):
        """Position of `day` in this share's own rows, or None."""
        i = bisect_left(self.days, day)
        return i if i < len(self.days) and self.days[i] == day else None


def build(paths: list, say=lambda text: None) -> tuple:
    """(trading days, {name: Share}, {every symbol ever seen: share name})."""
    sessions, shares, known_as, code_of = [], {}, {}, {}
    for number, path in enumerate(paths):
        rows = [r for r in files.read_day(path) if r[3] is not None]
        sessions.append(files.day_of(path))
        present = {r[0] for r in rows}
        done = {}
        for symbol, series, isin, open_, high, low, close, _prev, qty, value in rows:
            if min(open_, high, low, close) <= 0:
                continue
            name = known_as.get(symbol)
            if name is None:
                old = code_of.get(isin)
                renamed = old is not None and not any(s in present for s, n in known_as.items() if n == old)
                name = old if renamed else symbol
                known_as[symbol] = name
            code_of[isin] = name
            if name in done and not (series == "EQ" and done[name] != "EQ"):
                continue
            share = shares.get(name) or shares.setdefault(name, Share(name))
            if name in done:                       # an EQ row replaces a BE or BZ row of the same day
                for field in (*FIELDS, "real_close", "real_open", "days", "eq"):
                    getattr(share, field).pop()
            done[name] = series
            share.isin = isin
            share.days.append(number)
            share.eq.append(series == "EQ")
            for field, v in zip(FIELDS, (open_, high, low, close, qty, value)):
                getattr(share, field).append(v)
            share.real_close.append(close)
            share.real_open.append(open_)
        if number % 250 == 0:
            say(f"read {number + 1} of {len(paths)} daily files ...")
    return sessions, shares, known_as


def adjust(sessions: list, shares: dict, known_as: dict, actions: list) -> list:
    """Adjusts prices before each split or bonus. Returns the cases where record and price disagree."""
    disagree, grouped = [], {}
    for action in actions:
        name = known_as.get(action.symbol)
        if name is not None:
            grouped.setdefault((name, action.day), []).append(action)
    for (name, day), todays in sorted(grouped.items()):
        share = shares[name]
        position = bisect_left(sessions, day)
        i = bisect_left(share.days, position)                  # first row on or after the ex-date
        if any(a.kind == corporate.BREAK for a in todays) and position < len(sessions):
            share.blocked.append(position)
        factor = 1.0
        for a in todays:
            if a.kind == corporate.SPLIT:
                factor *= a.factor
        if factor == 1.0 or i == 0 or i >= len(share.days):
            continue
        seen = share.real_open[i] / share.real_close[i - 1]
        if abs(seen / factor - 1) > RECORD_ROOM and not any(a.kind == corporate.BREAK for a in todays):
            disagree.append((name, day.isoformat(), round(factor, 4), round(seen, 4)))
            share.unclear.append(position)
            factor = max(factor, 1.0)               # whichever of adjusted or not is WORSE for a holder
            if factor == 1.0:
                continue
        for field in ("open", "high", "low", "close"):
            column = getattr(share, field)
            for k in range(i):
                column[k] *= factor
        for k in range(i):
            share.volume[k] /= factor
    for share in shares.values():
        share.blocked.sort()
        share.unclear.sort()
    return disagree


def universes(sessions: list, shares: dict) -> list:
    """For each day, the share list in force at that day's close, chosen from EARLIER days only."""
    result, current = [], []
    recent = {}                                            # name -> [(day, value)] of EQ rows, oldest first
    by_day = [[] for _ in sessions]
    for share in shares.values():
        for k, day in enumerate(share.days):
            if share.eq[k]:
                by_day[day].append((share, k))
    for day in range(len(sessions)):
        if day >= UNIVERSE_FEWEST and (day - UNIVERSE_FEWEST) % UNIVERSE_EVERY == 0:
            ranked = []
            for name, entries in recent.items():
                window = [v for d, v, _k in entries if d >= day - UNIVERSE_DAYS]
                if len(window) >= UNIVERSE_FEWEST and entries[-1][0] >= day - RECENT_DAYS:
                    share = shares[name]
                    if share.real_close[entries[-1][2]] >= SMALLEST_PRICE:
                        ranked.append((-median(window), name))
            current = [name for _v, name in sorted(ranked)[:UNIVERSE_SIZE]]
        result.append(current)
        for share, k in by_day[day]:                       # today is added only after today's list is fixed
            entries = recent.setdefault(share.name, [])
            entries.append((day, share.value[k], k))
            if len(entries) > UNIVERSE_DAYS:
                del entries[0]
    return result


def market_filter(sessions: list, shares: dict, lists: list) -> list:
    """For each day: True when the equal-weight index is above its 200-day average; False when not or unknown."""
    index, history, result = 100.0, [], []
    for day in range(len(sessions)):
        moves = []
        for name in lists[day]:
            share = shares[name]
            i = share.at(day)
            if i and share.days[i - 1] == day - 1 and not _blocked_on(share, day):
                move = share.close[i] / share.close[i - 1] - 1
                if -0.5 < move < 1.0:                       # a larger "move" is an unrecorded company change
                    moves.append(move)
        if moves:
            index *= 1 + sum(moves) / len(moves)
            history.append(index)
        known = bool(moves) and len(history) >= INDEX_AVERAGE
        result.append(known and index > sum(history[-INDEX_AVERAGE:]) / INDEX_AVERAGE)
    return result


def _blocked_on(share, day: int) -> bool:
    return day in share.blocked or day in share.unclear
