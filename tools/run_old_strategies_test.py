"""
run_old_strategies_test.py

WHAT IT DOES : Tests every old same-day strategy version on the saved 2022-2024 download and writes the result.
WHY NEEDED   : The old results are checked again independently, with rules and pass marks written first.
CHANGE IT    : when you want the result page to show something else.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT for research only.
RUN          : python -I tools/run_old_strategies_test.py
"""
import csv
import hashlib
import sys
from bisect import bisect_left
from datetime import datetime, time
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "backtesting"), str(ROOT / "tools")]

import load_history                                                      # noqa: E402
import old_strategy_rules as rules                                       # noqa: E402
import prepare_test_days                                                 # noqa: E402
import run_orb_test                                                      # noqa: E402
import test_record                                                       # noqa: E402
from test_settings import load_test_settings                             # noqa: E402
from abhi_trader.shared.clock import INDIA                               # noqa: E402

SPLIT_GAP = 0.20


def first_half_hour_volume(candles) -> float | None:
    inside = [c.volume for c in candles if time(9, 15) <= c.time.time() < time(9, 45) and c.volume >= 0]
    return sum(inside) if len(inside) >= 25 else None


def facts_for(day, stock_days, history, earlier_volumes: dict) -> list:
    found = []
    for stock in stock_days:
        days = history.days.get(stock.symbol, [])
        at = bisect_left(days, day)
        gap = opened = None
        if at < len(days) and days[at] == day:
            opened = history.candles[stock.symbol][at].open
            previous = history.previous[(day, stock.symbol)]
            gap = opened / previous - 1 if previous > 0 and opened > 0 else None
            if gap is not None and abs(gap) >= SPLIT_GAP:
                gap = None                             # most such "gaps" are splits or bonuses, not price moves
        today = first_half_hour_volume(stock.candles)
        earlier = earlier_volumes.setdefault(stock.symbol, [])
        ratio = None
        if today is not None and len(earlier) >= rules.VOLUME_DAYS:
            usual = sum(earlier[-rules.VOLUME_DAYS:]) / rules.VOLUME_DAYS
            ratio = today / usual if usual > 0 else None
        if today is not None:
            earlier.append(today)                      # added only after today's ratio has been worked out
        found.append(rules.Facts(stock.symbol, stock.candles, gap, stock.daily_movement_share, ratio, opened))
    return found


def load_nse(folder, first, last):
    """The usual NSE history, plus each day's NSE previous close (needed for the gap)."""
    previous = {}
    files = sorted(p for p in folder.glob("*.csv") if p.stem.isdigit())
    start, end = first.strftime("%Y%m%d"), last.strftime("%Y%m%d")
    chosen = [p for p in files if p.stem < start][-60:] + [p for p in files if start <= p.stem <= end]

    def rows():
        for path in chosen:
            loaded = prepare_test_days.load_nse_daily_file(path).rows
            if loaded:
                day = loaded[0].candle.time.date()
                for row in loaded:
                    if row.series == "EQ":
                        previous[(day, row.symbol)] = row.previous_close
                yield day, loaded
    history = prepare_test_days.build_nse_history(rows())
    return SimpleNamespace(**history._asdict(), previous=previous)


def percent(value):
    return "-" if value is None else f"{value * 100:+.3f}%"


def whole(value):
    return "-" if value is None else f"{value * 100:+.1f}%"


def head(first):
    return [f"| {first} | Trades | Win rate | ROI 3 years | ROI 2022 | ROI 2023 | ROI 2024 | Largest fall | "
            "Per trade before costs | Per trade after | Per trade, higher slippage | After, 2022 | After, 2023 | "
            "After, 2024 | Passed |", "|" + "---|" * 15]


def save_daily(path: Path, all_versions, daily):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["group", "version", "tradable", "day", "trades", "average_after_costs", "winners"])
        for (group, name, tradable, _rule), found in zip(all_versions, daily):
            writer.writerows([group, name, tradable, *row] for row in found)


def build_page(all_versions, trades, returns, sessions, report, about) -> str:
    judged = [(group, name, tradable, dict(rules.judge(trades[i]), capital=returns[i]))
              for i, (group, name, tradable, _rule) in enumerate(all_versions)]
    real = [j for j in judged if j[2]]
    passed = [j for j in real if j[3]["passed"]]
    out = ["# Old strategies: independent retest result, 2022 to 2024", "",
           "Plan and pass marks: `OLD_STRATEGIES_TEST_PLAN.md`, written before this result. Research only.", "",
           f"**{len(passed)} of {len(real)} tradable versions passed.** With this many versions, a pass can be luck. "
           "Past results do not promise future results.", "",
           f"Sessions tested: {sessions}. Data {about}. Per trade, on Rs 30,000, as a share of that money.", "",
           "**ROI** columns: a fixed amount split equally over each day's trades, nothing borrowed or compounded, "
           "added over the days. It is an estimate: with many trades a day, real money and whole shares could not "
           "do this. **Largest fall** is the biggest drop of that running total. Costs are the Rs 30,000 ones.", "",
           "## Best version of each group (picked AFTER seeing results, so flattering)", "",
           *head("Group and version")]

    def row(label, r):
        years = " | ".join(percent(r["years"].get(y)) for y in (2022, 2023, 2024))
        win = "-" if r["win"] is None else f"{r['win']:.0%}"
        money = r["capital"]
        roi = " | ".join(whole(money["years"].get(y)) for y in (2022, 2023, 2024))
        return (f"| {label} | {r['trades']:,} | {win} | {whole(money['total'])} | {roi} | {whole(-money['fall'])} | "
                f"{percent(r['gross'])} | {percent(r['net'])} | {percent(r['higher'])} | {years} | "
                f"{'**yes**' if r['passed'] else 'no'} |")

    for group in dict.fromkeys(j[0] for j in real):
        enough = [j for j in real if j[0] == group and j[3]["trades"] >= 200] or [j for j in real if j[0] == group]
        best = max(enough, key=lambda j: float("-inf") if j[3]["net"] is None else j[3]["net"])
        positive = sum(1 for j in real if j[0] == group and (j[3]["net"] or 0) > 0)
        total = sum(1 for j in real if j[0] == group)
        out.append(row(f"{group}: {best[1]} ({positive} of {total} versions above zero)", best[3]))
    out += ["", "## Check only: the 9:15 opening price, which could NOT really be traded", "", *head("Version")]
    for group, name, tradable, r in judged:
        if group in ("gap down", "large gap fade"):
            out.append(row(f"{name}{'' if tradable else ' (not tradable)'}", dict(r, passed=r["passed"] and tradable)))
    out += ["", "## Every tradable version", "", *head("Version")]
    out += [row(f"{group}: {name}", r) for group, name, _t, r in real]
    out += ["", "## What was not covered", "",
            f"- Days not treated as normal sessions: {len(report['not_normal_days'])}",
            f"- Days with times moved back one minute: {len(report['moved_back_days'])}"]
    out += [f"- Skipped stock-days, {reason}: {n:,}" for reason, n in sorted(report["skipped"].items())]
    out += ["- Only the 200 busiest stocks. Other limits are in the plan."]
    return "\n".join(out) + "\n"


def run(places, say=print) -> dict:
    settings = load_test_settings(places.settings)
    folder = places.history / "first_period"
    header = load_history.read_header(folder)
    if not header.get("complete"):
        raise SystemExit("STOPPED: the download is not complete")
    first, last = settings.periods.develop_first, settings.periods.develop_last
    done = load_history.read_manifest(folder)
    say("Reading NSE daily files ...")
    history = load_nse(places.nse, first, last)
    all_versions = rules.versions()
    trades = [[] for _ in all_versions]
    daily = [[] for _ in all_versions]                 # (day, trades, average after costs, winners)
    report, sessions, month, volumes = {}, 0, None, {}
    blocks = load_history.minute_days(folder, done, report.setdefault("changes", {}))
    slippages = (settings.slippage.normal_percent_per_side, settings.slippage.higher_percent_per_side)
    for day, stock_days in load_history.test_days(blocks, history, set(header["numbers"]), first, last,
                                                  settings, report):
        if (day.year, day.month) != month:
            month = (day.year, day.month)
            say(f"Testing {day:%B %Y} ...")
        sessions += 1
        stocks = facts_for(day, stock_days, history, volumes)
        today = {}
        for number, _buy, gross, net, higher in rules.run_day(stocks, all_versions, settings.charges, slippages):
            trades[number].append((day.year, gross, net, higher))
            today.setdefault(number, []).append(net)
        for number, nets in today.items():
            daily[number].append((day, len(nets), sum(nets) / len(nets), sum(n > 0 for n in nets)))
    about = f"{load_history.data_fingerprint(done)}, code {_code_print()}"
    save_daily(places.results / "old_strategies_daily.csv", all_versions, daily)
    returns = [rules.capital_return([(d, average) for d, _n, average, _w in found]) for found in daily]
    page = build_page(all_versions, trades, returns, sessions, report, about)
    (places.docs / "OLD_STRATEGIES_TEST_RESULT.md").write_text(page, encoding="utf-8", newline="\n")
    test_record.Record(places.results / "old_strategies_record.jsonl").add(
        event="finished", period="first", data_and_code=about, versions=len(all_versions),
        passed=[all_versions[i][1] for i in range(len(all_versions))
                if all_versions[i][2] and rules.judge(trades[i])["passed"]])
    say(page.split("## Every tradable version")[0])
    say(f"Full result: {places.docs / 'OLD_STRATEGIES_TEST_RESULT.md'}")
    return {"versions": all_versions, "trades": trades, "sessions": sessions, "finished": datetime.now(INDIA)}


def _code_print() -> str:
    text = b"".join((ROOT / name).read_bytes().replace(b"\r\n", b"\n")
                    for name in ("backtesting/old_strategy_rules.py", "tools/run_old_strategies_test.py"))
    return test_record.code_fingerprint() + "+" + hashlib.sha256(text).hexdigest()[:16]


if __name__ == "__main__":
    run(run_orb_test.Places())
