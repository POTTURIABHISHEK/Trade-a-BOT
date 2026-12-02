"""
corporate_actions.py

WHAT IT DOES : Reads the saved NSE corporate-action files and works out what each line means for prices.
WHY NEEDED   : An unhandled split or bonus looks like a huge fall; a demerger breaks price comparisons.
CHANGE IT    : when the real files use other column names or wording than expected.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT. Tried on real NSE files 2016-2024 (1 Dec 2026): 9 files read; ex-date price moves checked
               against the NSE daily files (see docs/CORPORATE_ACTIONS_CHECK.md). Dividends are read by
               load_dividends() (2 Dec 2026); Round 1 (swing) ran before that and left dividends out, as its plan says.

It never guesses. A split or bonus line whose ratio cannot be read is returned as unreadable, and the test stops.
"""
import csv
import re
import tomllib
from datetime import date, datetime
from pathlib import Path
from typing import NamedTuple

LAST_ALLOWED = date(2024, 12, 31)
SPLIT, BREAK = "split or bonus", "rights, demerger or similar"
DATE_FORMS = ("%d-%b-%Y", "%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d", "%d-%b-%y", "%d %b %Y")


class Action(NamedTuple):
    symbol: str
    day: date                 # the ex-date: the first day at the new price
    kind: str                 # SPLIT or BREAK
    factor: float             # new price as a share of the old one (SPLIT); 1.0 for BREAK
    text: str


def read_date(text: str):
    for form in DATE_FORMS:
        try:
            return datetime.strptime(text.strip(), form).date()
        except ValueError:
            continue
    return None


def meaning(purpose: str):
    """[(kind, factor)] for one purpose line; None if a split or bonus is named but its ratio cannot be read.
    An empty list means the line does not change how prices compare (for example a dividend)."""
    parts = _parts(purpose)
    return None if parts is None else [(kind, factor) for _, kind, factor in parts]


def _parts(purpose: str):
    """Like meaning(), as [(which, kind, factor)]: `which` says whether a bonus, a split or a break was read."""
    text = " ".join(purpose.lower().split())
    found = []
    if re.search(r"demerger|de-merger|scheme of arrangement|spin.?off|rights|capital reduction|amalgamation", text):
        found.append(("break", BREAK, 1.0))
    # "Bonus - 1 Debenture For 1 Equity Share Held" (Britannia 2019, 2021) hands out a debenture, not shares
    if "bonus" in text and not re.search(r"bonus\W{0,5}(\d+\s+)?(debenture|pref|ncd|ncrps)", text):
        ratio = re.search(r"bonus[^0-9]{0,30}(\d+)\s*:\s*(\d+)", text)
        if not ratio or not int(ratio[1]) or not int(ratio[2]):
            return None
        new, held = int(ratio[1]), int(ratio[2])
        found.append(("bonus", SPLIT, held / (new + held)))
    where = re.search(r"spli?t|sub.?division|consolidation", text)
    if where:
        # read face values only after the split words: "Dividend - Rs 10 Per Share/Face Value Split ... From Rs 10/-
        # To Re 1/-" (DWARKESH 2017) must not take the dividend as the old face value
        amount = r"(?:rs?|re)\s*\.?\s*(\d+(?:\.\d+)?)"
        money = re.findall(amount, text[where.start():])
        if len(money) < 2:                                # "Fv Splt Frm Rs 10 To Re 1 / Split": words come last
            money = re.findall(amount, text)
        if len(money) < 2 or not float(money[0]) or not float(money[1]):
            return None
        found.append(("split", SPLIT, float(money[1]) / float(money[0])))
    return found


_DIVIDEND = re.compile(r"\bdividend")
_NOT_DIVIDEND = re.compile(r"spli?t|sub.?division|consolidation|bonus|rights|buy.?back|demerger|amalgamation")
_RUPEES = re.compile(r"\b(?:rs?|re)\b\s*[.-]?\s*(\d+(?:\.\d+)?)")     # "Rs 2", "Rs. 2", "Rs - 2.40"
_PER_SHARE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:/-)?\s*per\s+share")


def dividend_rupees(purpose: str):
    """Rupees per share paid by one dividend line; 0.0 if the line is not a dividend; None if the amount cannot be
    read. Only the words after 'dividend' and before any split or bonus words are read, so "Dividend Rs 2 / Split
    From Rs 10 To Re 1" pays Rs 2. "Final Dividend Rs 6 Plus Special Dividend Rs 4" pays Rs 10."""
    text = " ".join(purpose.lower().split())
    start = _DIVIDEND.search(text)
    if not start:
        return 0.0
    part = text[start.start():]
    stop = _NOT_DIVIDEND.search(part)
    part = part[:stop.start()] if stop else part
    amounts = _RUPEES.findall(part) or _PER_SHARE.findall(part)
    # "Rs.0125" (GENESYS 2019, price did not move) is probably Rs 0.125: unclear, so not read rather than guessed
    if not amounts or any(re.fullmatch(r"0\d+", a) for a in amounts):
        return None
    return sum(float(a) for a in amounts)


def load_dividends(folder: Path) -> tuple:
    """({(symbol, ex-date): rupees per share}, [unreadable lines]). Two different lines for the same stock and day
    (often a revised notice) are not added together: the larger is kept, so a dividend is never counted twice.
    Dividends are small, so an unreadable one is listed but does not stop a test."""
    paid, unreadable = {}, set()
    for path in sorted(folder.glob("*.csv")):
        with open(path, newline="", encoding="utf-8-sig", errors="replace") as handle:
            rows = csv.reader(handle)
            head = [" ".join(name.lower().split()) for name in next(rows, [])]
            symbol_at = _column(head, "symbol")
            purpose_at = _column(head, "purpose", "subject")
            day_at = _column(head, "ex-date", "ex date", "exdate", "ex_date")
            for row in rows:
                if len(row) <= max(symbol_at, purpose_at, day_at):
                    continue
                symbol, purpose = row[symbol_at].strip().upper(), row[purpose_at].strip()
                rupees = dividend_rupees(purpose)
                if rupees == 0.0:
                    continue
                day = read_date(row[day_at])
                if day is not None and day > LAST_ALLOWED:
                    continue
                if rupees is None or day is None or not symbol:
                    unreadable.add((path.name, symbol, row[day_at], purpose))
                    continue
                paid[(symbol, day)] = max(paid.get((symbol, day), 0.0), rupees)
    return paid, sorted(unreadable)


def _column(head: list, *wanted) -> int:
    for number, name in enumerate(head):
        if any(w in name for w in wanted):
            return number
    raise ValueError(f"no column like '{wanted[0]}' among: {', '.join(head)}")


def load(folder: Path) -> tuple:
    """(actions, unreadable lines, files read). The same line in two files counts once."""
    actions, unreadable, files = set(), set(), sorted(folder.glob("*.csv"))
    for path in files:
        with open(path, newline="", encoding="utf-8-sig", errors="replace") as handle:
            rows = csv.reader(handle)
            head = [" ".join(name.lower().split()) for name in next(rows, [])]
            symbol_at = _column(head, "symbol")
            purpose_at = _column(head, "purpose", "subject")
            day_at = _column(head, "ex-date", "ex date", "exdate", "ex_date")
            for row in rows:
                if len(row) <= max(symbol_at, purpose_at, day_at):
                    continue
                symbol, purpose = row[symbol_at].strip().upper(), row[purpose_at].strip()
                meant = _parts(purpose)
                if meant == []:
                    continue
                day = read_date(row[day_at])
                if day is not None and day > LAST_ALLOWED:
                    continue
                if meant is None or day is None or not symbol:
                    unreadable.add((path.name, symbol, row[day_at], purpose))
                    continue
                actions.update((which, Action(symbol, day, kind, factor, purpose)) for which, kind, factor in meant)
    skip = not_applied(folder)
    actions = {(which, a) for which, a in actions if not (a.kind == SPLIT and (a.symbol, a.day) in skip)}
    unique = {}
    # the same event worded twice must not be applied twice, but a bonus and a split on the same day are two
    # events (360ONE, CGCL, GPIL: "Bonus 1:1" and "Split Rs 2 to Re 1" as two lines, price fell to a quarter)
    for which, action in sorted(actions):
        unique.setdefault((action.symbol, action.day, which, round(action.factor, 6)), action)
    return list(unique.values()), sorted(unreadable), [p.name for p in files]


def not_applied(folder: Path) -> dict:
    """{(symbol, ex-date): reason} from folder/not_applied.toml: splits or bonuses in NSE's file that the real
    prices show did not happen on that date. Each entry is checked by hand and written down with its evidence."""
    path = folder / "not_applied.toml"
    if not path.exists():
        return {}
    with open(path, "rb") as handle:
        entries = tomllib.load(handle).get("not_applied", [])
    return {(e["symbol"].upper(), date.fromisoformat(e["ex_date"])): e["reason"] for e in entries}


def years_covered(actions: list) -> set:
    return {a.day.year for a in actions}
