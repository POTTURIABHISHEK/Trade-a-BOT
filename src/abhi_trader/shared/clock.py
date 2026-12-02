"""
clock.py

WHAT IT DOES : Gives the correct India time and lets tests replay a past time.
WHY NEEDED   : Wrong time can mean wrong trades.
CHANGE IT    : when you want to change time checks.
BUILD STAGE  : 2 (Foundation)
STATUS       : BUILT (stage 2). NOT built yet: checking this computer's clock against a time server.
"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

INDIA = ZoneInfo("Asia/Kolkata")


def require_aware(moment: datetime) -> datetime:
    """A time without a time zone is ambiguous, so it is refused."""
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError(f"time has no time zone: {moment!r}")
    return moment


class Clock:
    """The real clock, in India time."""

    def now(self) -> datetime:
        return datetime.now(INDIA)


class ReplayClock(Clock):
    """A clock that tests control, so a past day can be run again."""

    def __init__(self, start: datetime):
        self._now = require_aware(start).astimezone(INDIA)

    def now(self) -> datetime:
        return self._now

    def advance(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("time cannot go backwards")
        self._now += timedelta(seconds=seconds)
