"""
day_check_screen.py

WHAT IT DOES : Answers the dashboard's Day check screen: what is saved, save a finished day's typed prices, make a
               day's call, and the note at the open.
WHY NEEDED   : The screen must follow exactly the same rules and files as "Live Day Check.bat".
CHANGE IT    : when the screen needs another figure. The rules themselves live in live_day_check.py.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8), tested with made-up prices. No order, no suggestion, no connection.
"""
import sys
import threading
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import live_day_check as live                                             # noqa: E402

PRICE_NAMES = {"open": "open", "high": "high", "low": "low", "close": "close", "vixClose": "vix_close"}
SHOWN_DAYS = 10


def next_weekday(day: date) -> date:
    day += timedelta(days=1)
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return day


def number(text: str) -> float:
    try:
        return float(text.replace(",", "").strip())
    except ValueError:
        raise live.Refused("Every price must be a number.") from None


def day_from(text: str) -> date:
    try:
        return date.fromisoformat(text.strip())
    except ValueError:
        raise live.Refused("The date could not be read.") from None


class DayCheckScreen:
    def __init__(self, root: Path, clock=lambda: datetime.now(live.INDIA)):
        self.places, self.clock = live.Places(Path(root)), clock
        self._one_at_a_time = threading.Lock()       # two quick clicks must not save two calls for one day

    def view(self) -> dict | None:
        """Everything the screen shows. None when the saved files cannot be read: unknown, never "fine"."""
        try:
            now = self.clock()
            bars = live.history(self.places)
            calls = live.read_rows(self.places.calls)
            today = now.date()
            saved = {b["day"] for b in bars}
            target = today if today.weekday() < 5 and today.isoformat() not in saved else next_weekday(today)
            earlier = [b for b in bars if b["day"] < target.isoformat()]
            missing = live.weekdays_between(date.fromisoformat(earlier[-1]["day"]), target,
                                            live.holidays(self.places)) if earlier else []
            scored = live.outcomes(self.places)
            judged = live.judge(scored)
            by_day = {c["day"]: c for c in calls}
            return {
                "checkedAt": now.isoformat(timespec="seconds"), "today": today.isoformat(),
                "rulesVersion": live.RULES_VERSION, "pricesEnd": bars[-1]["day"] if bars else None,
                "callDay": target.isoformat(), "missingDays": [d.isoformat() for d in missing],
                "countsIfSavedNow": now < datetime.combine(target, live.OPENS, live.INDIA),
                "call": self._shown(by_day.get(target.isoformat())),
                "todayCall": self._shown(by_day.get(today.isoformat())),
                "record": {"callsSaved": len(calls), "daysScored": judged["days"], "daysNeeded": live.JUDGE_DAYS,
                           "warned": judged["warned"], "warnedBig": judged["hit"], "bigDays": judged["big"],
                           "quietRate": judged["rate_quiet"], "verdict": judged["verdict"]},
                "scored": [{"day": d["day"], "warning": d["size_warning"], "pastTrend": d["past_trend"],
                            "swingPercent": round(d["swing_percent"], 2), "big": d["big"], "ended": d["ended"],
                            "turned": d["turned"]} for d in scored[-SHOWN_DAYS:][::-1]],
            }
        except (OSError, ValueError, KeyError, TypeError):
            return None

    @staticmethod
    def _shown(call: dict | None) -> dict | None:
        if call is None:
            return None
        return {"day": call["day"], "writtenAt": call["written_at"], "counted": call["counted"],
                "warning": call["size_warning"], "reason": call["reason"], "pastTrend": call["past_trend"]}

    def save_prices(self, body: dict) -> str:
        day = day_from(body.get("day", ""))
        values = {saved: number(body.get(sent, "")) for sent, saved in PRICE_NAMES.items()}
        with self._one_at_a_time:
            live.add_prices(self.places, day, values, self.clock())
        return f"Saved the prices for {day}."

    def make_call(self, body: dict) -> str:
        day = day_from(body.get("day", ""))
        with self._one_at_a_time:
            call = live.make_call(self.places, day, self.clock(), body.get("closedConfirmed") == "yes")
        return f"Call saved for {day}. Counted: {call['counted']}."

    def opening_note(self, body: dict) -> str:
        now = self.clock()
        if now.time() < live.OPENS:
            raise live.Refused("The market has not opened yet.")
        call = next((c for c in live.read_rows(self.places.calls) if c["day"] == now.date().isoformat()), None)
        if call is None:
            raise live.Refused("There is no saved call for today.")
        previous = next(b for b in live.history(self.places) if b["day"] == call["prices_end"])
        opened = number(body.get("opened", ""))
        if not 0.8 < opened / previous["close"] < 1.2:
            raise live.Refused("That opening price is far from the previous close. Check it.")
        return live.opening_note(call["past_trend"], previous["close"], opened)
