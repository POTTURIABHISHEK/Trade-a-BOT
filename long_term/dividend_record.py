"""
dividend_record.py

WHAT IT DOES : Reads the dividends (rupees per share and ex-date) from the saved NSE corporate-action files.
WHY NEEDED   : A long-term holder is paid dividends; the price alone understates what holding earned.
CHANGE IT    : when NSE words a dividend line in a way this does not read (see the unreadable count).
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT, tested with made-up lines. Real files cover 2016-2024 only.

It never guesses: a line that names a dividend without a readable rupee amount is counted as unreadable.
"""
import csv
import re
from datetime import date
from pathlib import Path
from typing import NamedTuple

SHARE_SERIES = ("EQ", "BE", "BZ", "SM", "ST")
AMOUNT = re.compile(r"dividend\s*[-:]?\s*(?:of\s*)?(?:rs|re|inr)\.?\s*(\d+(?:\.\d+)?)", re.I)
# NSE sometimes leaves out "Rs" or adds stray marks: "Dividend - 1.40 Per Share", "Dividend Rs - 2.40/ Per Share".
# Only a number followed by "per share" is read this way, so a year or a percentage is never taken as rupees.
LOOSE_AMOUNT = re.compile(r"dividend[^0-9.]{0,20}?(\d+(?:\.\d+)?)\s*(?:/-|/)?\s*per\s*sh", re.I)


class Dividend(NamedTuple):
    symbol: str
    day: date                # ex-date
    rupees: float            # per share, at the face value of that time
    text: str


def amounts(purpose: str):
    """Rupee amounts in one purpose line; [] when no dividend is named; None when named but unreadable."""
    text = " ".join(purpose.split())
    if "dividend" not in text.lower():
        return []
    found = [float(a) for a in AMOUNT.findall(text)] or [float(a) for a in LOOSE_AMOUNT.findall(text)]
    return [a for a in found if a > 0] or None


def load(folder: Path, read_date) -> tuple:
    """(dividends, unreadable lines). The same line in two files counts once."""
    found, unreadable = set(), {}
    for path in sorted(Path(folder).glob("*.csv")):
        with open(path, newline="", encoding="utf-8-sig", errors="replace") as handle:
            rows = csv.reader(handle)
            head = [" ".join(name.lower().split()) for name in next(rows, [])]
            at = {key: _column(head, *words) for key, words in
                  (("symbol", ("symbol",)), ("purpose", ("purpose", "subject")), ("series", ("series",)),
                   ("day", ("ex-date", "ex date", "exdate", "ex_date")))}
            for row in rows:
                if len(row) <= max(at.values()):
                    continue
                if row[at["series"]].strip().upper() not in SHARE_SERIES:
                    continue
                symbol, purpose = row[at["symbol"]].strip().upper(), row[at["purpose"]].strip()
                money = amounts(purpose)
                if money == []:
                    continue
                day = read_date(row[at["day"]])
                if money is None or day is None or not symbol:
                    unreadable.setdefault((symbol, row[at["day"]], purpose), path.name)
                    continue
                for number, rupees in enumerate(money):        # two equal amounts in one line are two payments
                    found.add(Dividend(symbol, day, rupees, purpose if number == 0 else f"{purpose} (part {number + 1})"))
    return sorted(found), sorted((name, *line) for line, name in unreadable.items())


def _column(head: list, *wanted) -> int:
    for number, name in enumerate(head):
        if any(w in name for w in wanted):
            return number
    raise ValueError(f"no column like '{wanted[0]}' among: {', '.join(head)}")
