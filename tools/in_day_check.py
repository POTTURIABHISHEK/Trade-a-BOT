"""
in_day_check.py

WHAT IT DOES : The live in-day day-nature check. At hourly checkpoints the owner types the real NIFTY 50 value; the
               tool says WAIT or makes one final call (bullish / bearish / sideways) and saves it. After the day's
               prices are typed, it scores the calls. Saves to data/live_day_check/in_day_checks.csv.
WHY NEEDED   : The 95% test used a 48-share copy of NIFTY; only live days with the real index can show 95%.
CHANGE IT    : the rules are fixed in docs/IN_DAY_CHECK_PLAN.md. A change needs a new RULES_VERSION there and here.
BUILD STAGE  : 4 (Analysis)
STATUS       : BUILT, tested with made-up prices. A checker only: no suggestion, no order, no connection.
RUN          : "Live Day Check.bat", options 6 and 7
"""
import math
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import live_day_check as live                                             # noqa: E402
import score_day_labels as card                                           # noqa: E402

RULES_VERSION = "in-day-1"
BAND, SPREAD, FLOOR, LEVEL_FACTOR = 0.25, 0.2, 0.001, 3.4965
CLOSE_MINUTE = 15 * 60 + 30
CHECKPOINTS = (time(10, 15), time(11, 15), time(12, 15), time(13, 15), time(14, 15), time(15, 15))
WINDOW = timedelta(minutes=10)
JUDGE_CALLS, PASS_RIGHT, MIN_CALLED_SHARE = 100, 95, 0.30
FIELDS = ("day", "checkpoint", "typed_at", "counted", "rules_version", "previous_close", "nifty", "move_percent",
          "result")


def checks_file(places: live.Places) -> Path:
    return places.calls.parent / "in_day_checks.csv"


def need(checkpoint: time) -> float:
    left = (CLOSE_MINUTE - (checkpoint.hour * 60 + checkpoint.minute)) / 375.0
    return LEVEL_FACTOR * (SPREAD * math.sqrt(max(left, 0.0)) + FLOOR)


def decide(move: float, checkpoint: time) -> str:
    n = need(checkpoint)
    if move >= BAND + n:
        return "bullish"
    if move <= -BAND - n:
        return "bearish"
    if abs(move) <= BAND - n:
        return "sideways"
    return "wait"


def which_checkpoint(now: datetime):
    """(checkpoint, counted): the latest checkpoint already reached today; counted if within 10 minutes of it."""
    reached = [c for c in CHECKPOINTS if now.time() >= c]
    if not reached:
        return None, False
    cp = reached[-1]
    start = datetime.combine(now.date(), cp, now.tzinfo)
    return cp, now - start <= WINDOW


def todays_rows(places: live.Places, day: date) -> list:
    return [r for r in live.read_rows(checks_file(places)) if r["day"] == day.isoformat()]


def record(places: live.Places, nifty: float, now: datetime) -> dict:
    day = now.date()
    if day.weekday() >= 5:
        raise live.Refused("The market is closed at weekends.")
    if not math.isfinite(nifty) or nifty <= 0:
        raise live.Refused("That is not a NIFTY value.")
    cp, counted = which_checkpoint(now)
    if cp is None:
        raise live.Refused("The first check is at 10:15.")
    if now.time() >= time(15, 30):
        raise live.Refused("The market has closed. Type the day's prices with option 1 instead.")
    rows = todays_rows(places, day)
    if any(r["counted"] == "yes" and r["result"] != "wait" and r["rules_version"] == RULES_VERSION for r in rows):
        raise live.Refused("Today's call is already made. It is final.")
    if any(r["checkpoint"] == cp.strftime("%H:%M") and r["counted"] == "yes" for r in rows):
        raise live.Refused(f"The {cp:%H:%M} check is already saved.")
    bars = [b for b in live.history(places) if b["day"] < day.isoformat()]
    if not bars:
        raise live.Refused("No earlier prices saved.")
    missing = live.weekdays_between(date.fromisoformat(bars[-1]["day"]), day, live.holidays(places))
    if missing:
        raise live.Refused(f"Prices end on {bars[-1]['day']}. Type the missing days first (option 1): "
                           f"{', '.join(map(str, missing))}.")
    previous = bars[-1]["close"]
    move = (nifty / previous - 1) * 100
    if abs(move) > 15:
        raise live.Refused("That is more than 15% from the previous close. Is it NIFTY 50?")
    row = {"day": day.isoformat(), "checkpoint": cp.strftime("%H:%M"), "typed_at": now.isoformat(timespec="seconds"),
           "counted": "yes" if counted else "no (outside the 10 minutes after the checkpoint)",
           "rules_version": RULES_VERSION, "previous_close": previous, "nifty": nifty,
           "move_percent": round(move, 4), "result": decide(move, cp)}
    live.append_row(checks_file(places), FIELDS, row)
    return row


def outcomes(places: live.Places) -> dict:
    """First counted call per day (this version) against the day's real nature, once its prices are saved."""
    closes = {b["day"]: b["close"] for b in live.history(places)}
    by_day = {}
    for r in live.read_rows(checks_file(places)):
        if r["counted"] != "yes" or r["rules_version"] != RULES_VERSION:
            continue
        by_day.setdefault(r["day"], []).append(r)
    scored, checked_days = [], 0
    for day, rows in sorted(by_day.items()):
        if day not in closes:
            continue
        checked_days += 1
        call = next((r for r in rows if r["result"] != "wait"), None)
        if call is None:
            continue
        real = card.real_direction((closes[day] / float(call["previous_close"]) - 1) * 100)
        scored.append({**call, "real": real, "right": real == call["result"]})
    return {"scored": scored, "checked_days": checked_days}


def judge(found: dict) -> dict:
    calls = found["scored"]
    right = sum(c["right"] for c in calls)
    share = len(calls) / found["checked_days"] if found["checked_days"] else 0.0
    out = {"calls": len(calls), "right": right, "days": found["checked_days"], "called_share": share,
           "verdict": "too early to judge"}
    if len(calls) >= JUDGE_CALLS:
        first = calls[:JUDGE_CALLS]
        ok = sum(c["right"] for c in first) >= PASS_RIGHT and share >= MIN_CALLED_SHARE
        out["verdict"] = "PASSED" if ok else "FAILED"
    return out


def page_section(places: live.Places) -> str:
    found = outcomes(places)
    j = judge(found)
    rate = f"{j['right'] / j['calls']:.0%}" if j["calls"] else "-"
    out = ["", "## In-day check (rules in-day-1, `IN_DAY_CHECK_PLAN.md`)", "",
           f"**{j['verdict']}** (judged at {JUDGE_CALLS} counted calls: {PASS_RIGHT}+ right and calls on "
           f"{MIN_CALLED_SHARE:.0%}+ of checked days).", "",
           f"Days with a counted check and saved prices: {j['days']}. Calls: {j['calls']} "
           f"({j['called_share']:.0%} of those days). Right: {j['right']} ({rate}).", "",
           "| Day | Call | At | Move then | Day really was | Right? |", "|---|---|---|---|---|---|"]
    out += [f"| {c['day']} | {c['result']} | {c['checkpoint']} | {float(c['move_percent']):+.2f}% | {c['real']} | "
            f"{'yes' if c['right'] else 'NO'} |" for c in found["scored"]]
    return "\n".join(out) + "\n"


def explain(row: dict) -> str:
    cp = time.fromisoformat(row["checkpoint"])
    n = need(cp)
    head = (f"{row['checkpoint']}  NIFTY {float(row['nifty']):,.2f}  move {float(row['move_percent']):+.2f}% "
            f"(counted: {row['counted']})")
    if row["result"] == "wait":
        return (f"{head}\n  WAIT. A call needs +{BAND + n:.2f}% or more, -{BAND + n:.2f}% or less"
                + (f", or within ±{BAND - n:.2f}%." if BAND - n > 0 else "."))
    return (f"{head}\n  CALL: {row['result'].upper()} (final for today). Past tests: about 93% of such calls were right."
            "\n  This is the day's nature, NOT a trade by itself. Trades: only the situation check (option 8, 15:00-15:25).")
