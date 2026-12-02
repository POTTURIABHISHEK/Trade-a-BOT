"""
live_day_check.py

WHAT IT DOES : Records, before the market opens, what can be said about the day's nature; later scores it against what
               happened. Prices are typed by the owner. Saves to data/live_day_check/ and writes
               docs/LIVE_DAY_CHECK_RESULT.md.
WHY NEEDED   : A check on days that had not happened when the rules were fixed is the only unseen test of them.
CHANGE IT    : the rules are fixed in docs/LIVE_DAY_CHECK_PLAN.md. A change needs a new RULES_VERSION there and here.
BUILD STAGE  : 4 (Analysis)
STATUS       : BUILT, tested with made-up prices. A checker only: no suggestion, no order, no connection.
RUN          : double-click "Live Day Check.bat" (options 6-7: the in-day check, tools/in_day_check.py;
               options 8-9: the situation check, tools/situation_check.py)
"""
import csv
import math
import random
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import cross_check_day_types as cross                                     # noqa: E402
import score_day_labels as card                                           # noqa: E402

INDIA = timezone(timedelta(hours=5, minutes=30))
RULES_VERSION = "1"
OPENS, DAY_DONE = time(9, 15), time(15, 45)
VIX_HIGH, VIX_JUMP, BIG_MOVE, BIG_SWING, WEAK_GAP = 25.0, 10.0, 1.0, 1.304, -0.5
JUDGE_DAYS, JUDGE_WARNED, JUDGE_BIG, JUDGE_POINTS, SHUFFLES, MUST_BEAT = 120, 25, 10, 0.10, 1000, 990
PRICE_FIELDS = ("day", "open", "high", "low", "close", "vix_close", "typed_at")
CALL_FIELDS = ("day", "written_at", "counted", "rules_version", "prices_end", "closed_days_confirmed", "past_trend",
               "size_warning", "reason", "direction_today")


class Places:
    def __init__(self, root: Path = ROOT):
        index = root / "data" / "daily_prices" / "index_sector_and_vix"
        self.nifty, self.vix = index / "NIFTY.csv", index / "INDIA_VIX.csv"
        folder = root / "data" / "live_day_check"
        self.typed, self.calls = folder / "typed_prices.csv", folder / "calls.csv"
        self.page = root / "docs" / "LIVE_DAY_CHECK_RESULT.md"


class Refused(Exception):
    pass


def read_rows(path: Path) -> list:
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def append_row(path: Path, fields: tuple, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        if new:
            writer.writeheader()
        writer.writerow(row)


def history(places: Places) -> list:
    """Weekday bars with the VIX close, oldest first. The project's saved files, then the owner's typed days."""
    vix = {r["datetime"][:10]: float(r["close"]) for r in read_rows(places.vix)}
    days = {}
    for r in read_rows(places.nifty):
        days[r["datetime"][:10]] = {**{k: float(r[k]) for k in ("open", "high", "low", "close")},
                                    "vix": vix.get(r["datetime"][:10])}
    for r in read_rows(places.typed):
        if r["day"] not in days:
            days[r["day"]] = {**{k: float(r[k]) for k in ("open", "high", "low", "close")}, "vix": float(r["vix_close"])}
    return [{"day": d, **v} for d, v in sorted(days.items()) if date.fromisoformat(d).weekday() < 5]


HOLIDAY_FIELDS = ("day", "found_by", "recorded_at")


def holidays_file(places: Places) -> Path:
    return places.calls.parent / "market_holidays.csv"


def holidays(places: Places) -> set:
    """Weekdays the market was closed, as found from Kotak's previous close (tools/live_paper_day.py)."""
    return {date.fromisoformat(r["day"]) for r in read_rows(holidays_file(places))}


def record_holiday(places: Places, day: date, found_by: str, now: datetime) -> None:
    if day not in holidays(places):
        append_row(holidays_file(places), HOLIDAY_FIELDS,
                   {"day": day.isoformat(), "found_by": found_by, "recorded_at": now.isoformat(timespec="seconds")})


def weekdays_between(last: date, target: date, closed=()) -> list:
    """Weekdays after `last` and before `target`, leaving out recorded market holidays (`closed`)."""
    return [last + timedelta(days=n) for n in range(1, (target - last).days)
            if (last + timedelta(days=n)).weekday() < 5 and last + timedelta(days=n) not in closed]


def add_prices(places: Places, day: date, values: dict, now: datetime) -> None:
    """One finished day typed by the owner: open, high, low, close, vix_close."""
    if day.weekday() >= 5:
        raise Refused("That is a weekend day. Weekend special sessions are not used.")
    if day > now.date() or (day == now.date() and now.time() < DAY_DONE):
        raise Refused("That day is not finished. Type it after 3:45 PM India time.")
    known = history(places)
    if any(b["day"] == day.isoformat() for b in known):
        raise Refused(f"Prices for {day} are already saved; they are not replaced.")
    if not all(math.isfinite(v) for v in values.values()) or cross_broken(values) or not values["vix_close"] > 0:
        raise Refused("Those prices do not fit: check high, low, open, close and VIX.")
    before = [b for b in known if b["day"] < day.isoformat()]
    if before and abs(values["close"] / before[-1]["close"] - 1) > 0.15:
        raise Refused("The close differs by more than 15% from the day before. Check it (is it NIFTY 50?).")
    append_row(places.typed, PRICE_FIELDS, {"day": day.isoformat(), **values,
                                            "typed_at": now.isoformat(timespec="seconds")})


def cross_broken(bar: dict) -> bool:
    o, h, l, c = (bar[k] for k in ("open", "high", "low", "close"))
    return min(o, h, l, c) <= 0 or h < max(o, c, l) or l > min(o, c)


def work_out(bars: list) -> dict:
    """bars: finished days before the target, oldest first. Uses nothing else."""
    if len(bars) < 70:
        raise Refused("Not enough earlier prices.")
    last, before = bars[-1], bars[-2]
    if last["vix"] is None or before["vix"] is None:
        raise Refused(f"India VIX is missing for {last['day']} or {before['day']}.")
    move = (last["close"] / before["close"] - 1) * 100
    vix_change = (last["vix"] / before["vix"] - 1) * 100
    if last["vix"] >= VIX_HIGH or vix_change >= VIX_JUMP - 1e-9:
        warning = "strong"
    else:
        warning = "take care" if abs(move) >= BIG_MOVE else "none"
    return {"past_trend": cross.direction_again([b["close"] for b in bars[-70:]]), "size_warning": warning,
            "reason": f"VIX {last['vix']:.2f} ({vix_change:+.1f}%); NIFTY previous day {move:+.2f}%",
            "direction_today": "not known"}


def make_call(places: Places, target: date, now: datetime, closed_confirmed: bool = False) -> dict:
    if target.weekday() >= 5:
        raise Refused("That is a weekend day.")
    if target < now.date():
        raise Refused("A call cannot be made for a day that has passed.")
    if any(r["day"] == target.isoformat() for r in read_rows(places.calls)):
        raise Refused(f"A call for {target} is already saved. It is not changed.")
    bars = [b for b in history(places) if b["day"] < target.isoformat()]
    if not bars:
        raise Refused("No earlier prices.")
    gaps = weekdays_between(date.fromisoformat(bars[-1]["day"]), target, holidays(places))
    if gaps and not closed_confirmed:
        raise Refused(f"Prices end on {bars[-1]['day']}. Missing weekdays: {', '.join(map(str, gaps))}. Add each "
                      "day the market traded; confirm only if it was closed on all of them.")
    if any(d > now.date() or (d == now.date() and now.time() < DAY_DONE) for d in gaps):
        raise Refused("A day that is not finished cannot be confirmed as closed. Make this call later.")
    counted = now < datetime.combine(target, OPENS, INDIA)
    call = {"day": target.isoformat(), "written_at": now.isoformat(timespec="seconds"),
            "counted": "yes" if counted else "no (written after 9:15)", "rules_version": RULES_VERSION,
            "prices_end": bars[-1]["day"], "closed_days_confirmed": " ".join(map(str, gaps)), **work_out(bars)}
    append_row(places.calls, CALL_FIELDS, call)
    return call


def opening_note(past_trend: str, previous_close: float, opened: float) -> str:
    gap = (opened / previous_close - 1) * 100
    if past_trend == "bullish" and gap <= WEAK_GAP:
        return (f"Opening gap {gap:+.2f}%: WEAK START. Such days often ended below the previous close, but did not "
                "fall more than usual after the open. Direction from here is not known.")
    return f"Opening gap {gap:+.2f}%: nothing tested adds information. Direction is not known."


def outcomes(places: Places) -> list:
    """Counted calls of this rules version whose day has prices."""
    bars = history(places)
    position = {b["day"]: i for i, b in enumerate(bars)}
    found = []
    for call in read_rows(places.calls):
        i = position.get(call["day"])
        if call["counted"] != "yes" or call["rules_version"] != RULES_VERSION or i is None or i == 0:
            continue
        bar, previous = bars[i], bars[i - 1]["close"]
        if bars[i - 1]["day"] != call["prices_end"]:
            continue                                   # a day between was added later: previous close differs
        swing = (bar["high"] - bar["low"]) / previous * 100
        found.append({**call, "swing_percent": swing, "big": swing >= BIG_SWING,
                      "ended": card.real_direction((bar["close"] / previous - 1) * 100),
                      "turned": card.real_reversal(bar)})
    return found


def judge(days: list, shuffles: int = SHUFFLES, seed: int = 1) -> dict:
    warned = [d["big"] for d in days if d["size_warning"] != "none"]
    quiet = [d["big"] for d in days if d["size_warning"] == "none"]
    big = sum(d["big"] for d in days)
    rate = lambda v: sum(v) / len(v) if v else None
    result = {"days": len(days), "warned": len(warned), "big": big, "hit": sum(warned),
              "rate_warned": rate(warned), "rate_quiet": rate(quiet), "verdict": "too early to judge"}
    if len(days) < JUDGE_DAYS or len(warned) < JUDGE_WARNED or big < JUDGE_BIG or not quiet:
        return result
    real = rate(warned) - rate(quiet)
    flags, pick, beaten = [d["big"] for d in days], random.Random(seed), 0
    for _ in range(shuffles):
        pick.shuffle(flags)
        beaten += real > rate(flags[:len(warned)]) - rate(flags[len(warned):])
    ok = real >= JUDGE_POINTS - 1e-9 and beaten >= MUST_BEAT * shuffles / SHUFFLES
    result.update(verdict="PASSED" if ok else "FAILED", beaten=beaten)
    return result


def build_page(days: list, calls: list) -> str:
    j = judge(days)
    pct = lambda v: "-" if v is None else f"{v:.0%}"
    out = ["# Live day-nature check: record so far", "",
           f"Rules version {RULES_VERSION} (`LIVE_DAY_CHECK_PLAN.md`). A checker only: no suggestion, no profit figure.",
           "", f"Calls saved: {len(calls)}. Counted and scored: **{j['days']}**.", "",
           "## Size warning", "", f"**{j['verdict']}** (judged at {JUDGE_DAYS} days with {JUDGE_WARNED}+ warned and "
           f"{JUDGE_BIG}+ big-swing days).", "", "| | |", "|---|---|",
           f"| Big-swing days | {j['big']} |", f"| Days warned | {j['warned']} |",
           f"| Warned days that had a big swing | {j['hit']} ({pct(j['rate_warned'])}) |",
           f"| Days with no warning that had a big swing | {pct(j['rate_quiet'])} |",
           f"| Big-swing days caught | {j['hit']} of {j['big']} |", "",
           "## Every scored day", "",
           "| Day | Past trend (not a call) | Warning | Swing | Big? | Ended | Turned? |", "|---|---|---|---|---|---|---|"]
    ended = {"bullish": "up", "bearish": "down", "sideways": "flat"}
    out += [f"| {d['day']} | {d['past_trend']} | {d['size_warning']} | {d['swing_percent']:.2f}% | "
            f"{'yes' if d['big'] else 'no'} | {ended[d['ended']]} | {'yes' if d['turned'] else 'no'} |" for d in days]
    return "\n".join(out) + "\n"


def ask_number(question: str, ask) -> float:
    return float(ask(question).replace(",", "").strip())


def ask_day(question: str, default: date, ask) -> date:
    text = ask(f"{question} (YYYY-MM-DD, Enter for {default}): ").strip()
    return date.fromisoformat(text) if text else default


def menu(places: Places = None, ask=input, say=print, clock=lambda: datetime.now(INDIA)) -> None:
    places = places or Places()
    while True:
        known = history(places)
        say(f"\nLIVE DAY CHECK (no orders, no connection). India time {clock():%d %b %H:%M}. "
            f"Prices saved up to {known[-1]['day'] if known else 'nothing'}.")
        say("  1  Type a finished day's prices\n  2  Make the call for a day (before 9:15)\n"
            "  3  Note at the open\n  4  Score the saved calls\n  5  Close\n"
            "  6  In-day check: type NIFTY now (10:15, 11:15, 12:15, 13:15, 14:15, 15:15)\n"
            "  7  Score the in-day calls\n"
            "  8  Situation check: which tested setup fits now\n  9  Score the paper situations\n"
            "  10 News now (shown and recorded only)\n  11 News -> stock check (watch only)")
        choice = ask("Choose 1-11: ").strip()
        now = clock()
        try:
            if choice == "1":
                day = ask_day("Which day", now.date(), ask)
                say("From NSE's website, NIFTY 50 and India VIX for that day:")
                values = {k: ask_number(f"  NIFTY {k}: ", ask) for k in ("open", "high", "low", "close")}
                values["vix_close"] = ask_number("  India VIX close: ", ask)
                if ask(f"Save {day} {values}? Type yes: ").strip().lower() == "yes":
                    add_prices(places, day, values, now)
                    say("Saved.")
            elif choice == "2":
                target = ask_day("Call for which day", now.date(), ask)
                before = [b for b in history(places) if b["day"] < target.isoformat()]
                gaps = weekdays_between(date.fromisoformat(before[-1]["day"]), target, holidays(places)) if before else []
                confirmed = bool(gaps) and ask(
                    f"No prices for: {', '.join(map(str, gaps))}. Was the market CLOSED on every one of these days? "
                    "Type yes only if sure: ").strip().lower() == "yes"
                call = make_call(places, target, now, confirmed)
                say(f"\nDAY {call['day']}  (counted: {call['counted']})\n  Size warning : {call['size_warning'].upper()}"
                    f"\n  Why          : {call['reason']}\n  Past trend   : {call['past_trend']} (earlier days only)"
                    "\n  Direction    : NOT KNOWN\n  Turn in day  : not known")
                if call["size_warning"] == "none":
                    say("  'None' does not mean quiet: over half of past big swings had no warning.")
            elif choice == "3":
                today = now.date().isoformat()
                call = next((r for r in read_rows(places.calls) if r["day"] == today), None)
                if call is None:
                    raise Refused("There is no saved call for today.")
                previous = next(b for b in history(places) if b["day"] == call["prices_end"])
                say(opening_note(call["past_trend"], previous["close"], ask_number("Today's NIFTY open: ", ask)))
            elif choice in ("4", "7"):
                import in_day_check
                page = build_page(outcomes(places), read_rows(places.calls)) + in_day_check.page_section(places)
                places.page.write_text(page, encoding="utf-8", newline="\n")
                say(page)
            elif choice == "5":
                return
            elif choice == "6":
                import in_day_check
                row = in_day_check.record(places, ask_number("NIFTY 50 now (from NSE or your broker): ", ask), clock())
                say(in_day_check.explain(row))
            elif choice == "8":
                import situation_check
                situation_check.menu_step(places, ask, say, now)
            elif choice == "9":
                import paper_portfolio
                import situation_check
                say(situation_check.page_section(places) + paper_portfolio.page_section(places))
            elif choice == "10":
                import news_check
                say(news_check.run(places, now))
            elif choice == "11":
                import news_check
                import news_stocks
                news_check.run(places, now)
                say(news_stocks.explain(news_stocks.decide(places, now, news_stocks.todays_call(places, now.date()))))
        except Refused as reason:
            say(f"NOT DONE: {reason}")
        except ValueError:
            say("NOT DONE: that was not a number or a date I can read.")


if __name__ == "__main__":
    try:
        menu()
    except (KeyboardInterrupt, EOFError):
        sys.exit(0)
