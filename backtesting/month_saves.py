"""
month_saves.py

WHAT IT DOES : Saves a long test run's results after each finished month, and reads them back after a stop.
WHY NEEDED   : A stopped run must not lose all its work (it happened on 30 Nov 2026: low memory).
CHANGE IT    : when a long run needs to keep something else.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT, tested with made-up prices.

A saved month is reused only when the code, settings, data, versions and period are all exactly the same.
The saved files are written and read only by this program.
"""
import hashlib
import os
import pickle
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def months_of(sessions, first, last) -> list:
    """The months ("2023-04") that have a trading day from `first` to `last`."""
    return sorted({f"{day:%Y-%m}" for day in sessions if first <= day <= last})


def run_key(*parts) -> str:
    """A fingerprint of the project's test code and of everything given in `parts`."""
    digest = hashlib.sha256()
    for folder in ("src", "backtesting", "tools"):
        for path in sorted((ROOT / folder).rglob("*.py")):
            digest.update(path.relative_to(ROOT).as_posix().encode())
            digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
    for part in parts:
        digest.update(b"\x00" + (part if isinstance(part, bytes) else repr(part).encode()))
    return digest.hexdigest()[:20]


class MonthSaves:
    def __init__(self, folder: Path, key: str):
        self.folder = folder / key

    def all_of(self, months: list) -> list | None:
        """Every one of these months, oldest first, or None if any is missing."""
        if not months or any(not (self.folder / f"{m}.pickle").exists() for m in months):
            return None
        return [self.load(m) for m in months]

    def load(self, month: str):
        path = self.folder / f"{month}.pickle"
        if not path.exists():
            return None
        with open(path, "rb") as handle:
            return pickle.load(handle)

    def save(self, month: str, results) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        part = self.folder / f"{month}.part"
        with open(part, "wb") as handle:
            pickle.dump(results, handle)
        os.replace(part, self.folder / f"{month}.pickle")          # a half-written month is never read
