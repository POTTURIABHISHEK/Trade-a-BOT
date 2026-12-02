"""
run_morning_check.py

WHAT IT DOES : For each 2022-2024 day, works out facts from the shares' minute prices BEFORE 9:45 and compares them
               with how the shares moved from 9:45 to 15:15. Writes docs/MORNING_CHECK_RESULT.md.
WHY NEEDED   : The owner asked whether the nature of a day can be told by 9:45.
CHANGE IT    : only by changing docs/MORNING_CHECK_PLAN.md first, never after seeing its result.
BUILD STAGE  : 4 (Analysis)
STATUS       : BUILT for research only, tested with made-up prices. No strategy; no profit figure.
RUN          : python -I research_day_types/run_morning_check.py

2025 and 2026 are never opened. Finished months are saved, so a stopped run goes on.
"""
import csv
import random
import statistics
import sys
from datetime import date, datetime, time, timedelta
from itertools import takewhile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "backtesting"), str(ROOT / "tools")]

import load_history                                                      # noqa: E402
import month_saves                                                       # noqa: E402
import run_old_strategies_test as old_runner                             # noqa: E402
import run_orb_test                                                      # noqa: E402
from test_settings import load_test_settings                             # noqa: E402
from abhi_trader.strategies.opening_range_breakout import is_impossible  # noqa: E402

FIRST, LAST = date(2022, 1, 1), date(2024, 12, 31)
FIND, CHECK = ("2022", "2023"), ("2024",)
KNOWN_AT, CLOSE_AT, ENTRY_WAIT = time(9, 45), time(15, 15), timedelta(minutes=5)
FEWEST_SHARES, FEWEST_MINUTES = 150, 25
BROAD, MOVE, GAP, BUSY = 0.65, 0.25, 0.25, 1.5
FIND_POINTS, CHECK_POINTS, FIND_DAYS, CHECK_DAYS = 0.08, 0.05, 60, 25
SHUFFLES, MUST_BEAT, SMALLEST_SLIDE, SEED = 1000, 990, 10, 1
COST_PERCENT = 0.22
NAMES = {"A": "Shares above their 9:15 open", "B": "Shares above the previous close", "C": "Middle share's early move",
         "D": "Early move still holding", "E1": "Gap kept going", "E2": "Gap turned", "F": "Shares above VWAP",
         "G": "Busy and moving", "H": "A, B, C and F all agree"}


def share_before(candles: list, gap, volume_ratio):
    """What is known about one share at 9:45. Only minutes before 9:45 are used."""
    early = [c for c in candles if c.time.time() < KNOWN_AT and not is_impossible(c)]
    if len(early) < FEWEST_MINUTES:
        return None
    opened, price = early[0].open, early[-1].close
    high, low = max(c.high for c in early), min(c.low for c in early)
    volume = sum(c.volume for c in early)
    vwap = sum((c.high + c.low + c.close) / 3 * c.volume for c in early) / volume if volume > 0 else None
    previous = opened / (1 + gap) if gap is not None else None
    return {"move": (price / opened - 1) * 100, "above_open": price > opened,
            "above_previous": None if previous is None else price > previous,
            "above_vwap": None if vwap is None else price > vwap,
            "place": (price - low) / (high - low) if high > low else None,
            "gap": None if gap is None else gap * 100,
            "volume": volume_ratio}


def share_after(candles: list):
    """The share's move from 9:45 to 15:15, in percent. Only minutes from 9:45 are used."""
    later = [c for c in candles if c.time.time() >= KNOWN_AT and not is_impossible(c)]
    if not later:
        return None
    start = datetime.combine(later[0].time.date(), KNOWN_AT, later[0].time.tzinfo)
    if later[0].time - start >= ENTRY_WAIT or later[0].time.time() >= CLOSE_AT:
        return None
    closing = next((c.open for c in later if c.time.time() >= CLOSE_AT), later[-1].close)
    return (closing / later[0].open - 1) * 100


def middle(values):
    known = [v for v in values if v is not None]
    return statistics.median(known) if known else None


def part(values):
    known = [v for v in values if v is not None]
    return sum(known) / len(known) if known else None


def day_record(facts_list: list):
    """facts_list: the day's shares (candles, gap, volume_ratio). None when too few shares are usable."""
    before = [b for b in (share_before(f.candles, f.gap, f.volume_ratio) for f in facts_list) if b]
    after = [a for a in (share_after(f.candles) for f in facts_list) if a is not None]
    if len(before) < FEWEST_SHARES or len(after) < FEWEST_SHARES:
        return None
    return {"shares": len(before), "above_open": part(b["above_open"] for b in before),
            "above_previous": part(b["above_previous"] for b in before),
            "above_vwap": part(b["above_vwap"] for b in before), "move": middle(b["move"] for b in before),
            "place": middle(b["place"] for b in before), "gap": middle(b["gap"] for b in before),
            "volume": middle(b["volume"] for b in before), "rest": middle(after)}


def broad(value):
    if value is None:
        return None
    return "up" if value >= BROAD else "down" if value <= 1 - BROAD else None


def signals(r: dict) -> dict:
    """{fact code: "up", "down" or None}. Uses only the before-9:45 numbers of the record."""
    early = None if r["move"] is None else "up" if r["move"] >= MOVE else "down" if r["move"] <= -MOVE else None
    place = r["place"]
    holding = early if early and place is not None and (
        (early == "up" and place >= 2 / 3) or (early == "down" and place <= 1 / 3)) else None
    gap = None if r["gap"] is None else "up" if r["gap"] >= GAP else "down" if r["gap"] <= -GAP else None
    a, b, f = broad(r["above_open"]), broad(r["above_previous"]), broad(r["above_vwap"])
    return {"A": a, "B": b, "C": early, "D": holding, "E1": early if gap and early == gap else None,
            "E2": early if gap and early and early != gap else None, "F": f,
            "G": early if r["volume"] is not None and r["volume"] >= BUSY else None,
            "H": early if early and a == b == f == early else None}


def answer(rest: float) -> str:
    return "up" if rest >= MOVE else "down" if rest <= -MOVE else "flat"


def measure(rows: list, code: str, side: str, years: tuple) -> dict:
    """rows: [(day, signals, rest)]. How the rest of the day ended when the fact said `side`."""
    inside = [(s, rest) for day, s, rest in rows if day[:4] in years]
    group = [rest for s, rest in inside if s[code] == side]
    every = [rest for _s, rest in inside]
    n = len(group)
    share = lambda values, wanted: sum(answer(v) == wanted for v in values) / len(values) if values else None
    other = "down" if side == "up" else "up"
    sign = 1 if side == "up" else -1
    return {"days": n, "same": share(group, side), "opposite": share(group, other), "flat": share(group, "flat"),
            "base": share(every, side), "difference": None if not n else share(group, side) - share(every, side),
            "move": None if not n else sign * sum(group) / n}


def luck(rows: list, code: str, side: str, times: int = SHUFFLES, seed: int = SEED) -> int:
    """How many slides give a smaller difference (either way) than the real one, on the finding years."""
    inside = [r for r in rows if r[0][:4] in FIND]
    real = measure(inside, code, side, FIND)["difference"]
    if real is None:
        return 0
    flags = {y: [s[code] == side for d, s, _ in inside if d[:4] == y] for y in FIND}
    hits = {y: [answer(rest) == side for d, _s, rest in inside if d[:4] == y] for y in FIND}
    total = sum(len(v) for v in hits.values())
    base = sum(sum(v) for v in hits.values()) / total
    pick, beaten = random.Random(seed), 0
    for _ in range(times):
        chosen = []
        for year in FIND:
            n = len(hits[year])
            if n <= 2 * SMALLEST_SLIDE:
                return 0
            slide = pick.randint(SMALLEST_SLIDE, n - SMALLEST_SLIDE)
            chosen += [hits[year][i] for i in range(n) if flags[year][(i - slide) % n]]
        beaten += abs(real) > (abs(sum(chosen) / len(chosen) - base) if chosen else 0)
    return beaten


def judge(rows: list, code: str, side: str, shuffles: int = SHUFFLES) -> dict:
    found = measure(rows, code, side, FIND)
    each = [measure(rows, code, side, (year,)) for year in FIND]
    result = {"code": code, "side": side, "find": found, "years": each, "check": None, "beaten": None,
              "passed_find": False, "passed": False}
    gap = found["difference"]
    if found["days"] < FIND_DAYS or gap is None or abs(gap) < FIND_POINTS - 1e-9:
        return result
    way = 1 if gap > 0 else -1                       # +1: follows the signal; -1: turns back against it
    if not all(e["difference"] is not None and e["difference"] * way > 0 for e in each) or found["move"] * way <= 0:
        return result
    result["beaten"] = luck(rows, code, side, shuffles)
    if result["beaten"] < MUST_BEAT * shuffles / SHUFFLES:
        return result
    result["passed_find"] = True
    check = measure(rows, code, side, CHECK)
    result["check"] = check
    result["passed"] = bool(check["days"] >= CHECK_DAYS and check["difference"] * way >= CHECK_POINTS - 1e-9
                            and check["move"] * way > 0)
    return result


def build_page(rows: list, results: list) -> str:
    pct = lambda v: "-" if v is None else f"{v:.0%}"
    move = lambda v: "-" if v is None else f"{v:+.2f}%"
    out = ["# The 9:45 check: result", "",
           "Rules: `MORNING_CHECK_PLAN.md`, written first. Facts use minutes before 9:45; the answer is the middle "
           "share's move from 9:45 to 15:15. **Not the NIFTY index, no strategy, no profit or ROI.** 2025 and 2026 "
           "were not opened.", "", "## How the rest of the day usually ends", "",
           "| Years | Days | Up | Flat | Down |", "|---|---|---|---|---|"]
    for title, years in (("2022-2023", FIND), ("2024", CHECK)):
        group = [rest for d, _s, rest in rows if d[:4] in years]
        n = len(group) or 1
        out.append(f"| {title} | {len(group)} | " + " | ".join(
            pct(sum(answer(v) == w for v in group) / n) for w in ("up", "flat", "down")) + " |")
    passed = [r for r in results if r["passed"]]
    first = [r for r in results if r["passed_find"]]
    out += ["", f"**{len(first)} of {len(results)} questions passed on 2022-2023; {len(passed)} also passed on 2024.**",
            "", "## Every question, 2022-2023", "",
            "\"As said\" = the rest of the day ended the way the fact pointed. \"Move\" is the average in that direction "
            f"before costs (a Rs 30,000 round trip costs about {COST_PERCENT:.2f}%).", "",
            "| Fact | Says | Days | As said | Flat | Opposite | All days, same way | Difference | 2022 | 2023 | Move | "
            "Luck: beat | Passed |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    points = lambda v: "-" if v is None else f"{v * 100:+.0f} pts"
    for r in results:
        f = r["find"]
        out.append(f"| {r['code']} {NAMES[r['code']]} | {r['side']} | {f['days']} | {pct(f['same'])} | {pct(f['flat'])} "
                   f"| {pct(f['opposite'])} | {pct(f['base'])} | {points(f['difference'])} | "
                   f"{points(r['years'][0]['difference'])} | {points(r['years'][1]['difference'])} | {move(f['move'])} | "
                   f"{'-' if r['beaten'] is None else r['beaten']} | {'**yes**' if r['passed_find'] else 'no'} |")
    out += ["", "## Check on 2024 (only what passed)", ""]
    if not first:
        out.append("Not used: nothing passed on 2022-2023.")
    else:
        out += ["| Fact | Says | Kind | Days | As said | Flat | Opposite | All days, same way | Difference | Move | Passed |",
                "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in first:
            c = r["check"]
            kind = "follows" if r["find"]["difference"] > 0 else "turns back"
            out.append(f"| {r['code']} {NAMES[r['code']]} | {r['side']} | {kind} | {c['days']} | {pct(c['same'])} | "
                       f"{pct(c['flat'])} | {pct(c['opposite'])} | {pct(c['base'])} | {points(c['difference'])} | "
                       f"{move(c['move'])} | {'**yes**' if r['passed'] else 'no'} |")
    out += ["", "## Limits", "",
            "- The answer is the middle share of the downloaded list, not the NIFTY index and not one share you can buy.",
            "- The shares come from one downloaded list; 16 listed names were not found, including some later removed.",
            "- A turn-back result's move is negative in the signal's direction.",
            "- 18 questions were asked. These years were used in earlier work."]
    return "\n".join(out) + "\n"


def collect(places, settings, history, header, done, say) -> list:
    """[(day, record)] for every usable day."""
    folder = places.history / "first_period"
    saves = month_saves.MonthSaves(places.results / "morning_check_saves", month_saves.run_key(
        "morning check", Path(__file__).read_bytes().replace(b"\r\n", b"\n"), load_history.data_fingerprint(done),
        places.settings.read_bytes(), (FIRST, LAST), sorted((p.name, p.stat().st_size) for p in places.nse.glob("*.csv"))))
    found = []
    ready = saves.all_of(month_saves.months_of(history.sessions, FIRST, LAST))
    if ready is not None:
        say(f"All {len(ready)} months are already saved.")
        return [item for month in ready for item in month]
    report, volumes, month, rows, reused = {}, {}, None, None, False

    def keep():
        if month is None:
            return
        if not reused:
            saves.save(month, rows)
        found.extend(rows)

    blocks = load_history.minute_days(folder, done, report.setdefault("changes", {}))
    blocks = takewhile(lambda b: b[0] <= LAST.isoformat(), blocks)
    for day, stock_days in load_history.test_days(blocks, history, set(header["numbers"]), settings.periods.develop_first,
                                                  LAST, settings, report):
        facts = old_runner.facts_for(day, stock_days, history, volumes)
        if not FIRST <= day <= LAST:
            continue
        if f"{day:%Y-%m}" != month:
            keep()
            month = f"{day:%Y-%m}"
            rows = saves.load(month)
            reused = rows is not None
            if not reused:
                rows = []
            say(f"{'Already saved' if reused else 'Reading'} {day:%B %Y} ...")
        if not reused:
            record = day_record(facts)
            if record:
                rows.append((day.isoformat(), record))
    keep()
    return found


def main(places=None, say=print) -> int:
    places = places or run_orb_test.Places()
    settings = load_test_settings(places.settings)
    header = load_history.read_header(places.history / "first_period")
    done = load_history.read_manifest(places.history / "first_period")
    say("Reading NSE daily files ...")
    history = old_runner.load_nse(places.nse, settings.periods.develop_first, LAST)
    records = collect(places, settings, history, header, done, say)
    rows = [(day, signals(r), r["rest"]) for day, r in records]
    results = [judge(rows, code, side) for code in NAMES for side in ("up", "down")]
    table = ROOT / "data" / "quality_results" / "morning_check_days.csv"
    with open(table, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["day", *records[0][1], *[f"says_{c}" for c in NAMES], "rest_answer"])
        for (day, r), (_d, s, rest) in zip(records, rows):
            writer.writerow([day, *[round(v, 4) if isinstance(v, float) else v for v in r.values()],
                             *[s[c] or "" for c in NAMES], answer(rest)])
    page = build_page(rows, results)
    (places.docs / "MORNING_CHECK_RESULT.md").write_text(page, encoding="utf-8", newline="\n")
    say(page)
    return 0


if __name__ == "__main__":
    sys.exit(main())
