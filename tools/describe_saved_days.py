"""
describe_saved_days.py

WHAT IT DOES : Describes each past day's market direction and volatility from the saved NIFTY and India VIX
               files and writes docs/MARKET_CONDITION_HISTORY.md.
WHY NEEDED   : Shows how the proposed rules behave on real history before anything relies on them.
CHANGE IT    : when you want another measurement in the report.
BUILD STAGE  : 4 (Analysis)
STATUS       : BUILT (stage 4). It describes days. It does NOT test whether any description helps to make money.
RUN          : python -I tools/describe_saved_days.py
"""
import csv
import sys
from collections import Counter
from datetime import datetime, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from abhi_trader.analysis.detect_market_condition import MarketInputs, detect_market_condition  # noqa: E402
from abhi_trader.shared.clock import INDIA                                                      # noqa: E402
from abhi_trader.shared.settings import load_settings                                           # noqa: E402
from abhi_trader.sources.market_history import (index_trading_days, is_weekend_special_session,  # noqa: E402
                                                 load_candles, nse_trading_days)

DATA = ROOT / "data"
INDEX = DATA / "daily_prices" / "index_sector_and_vix"


def run(index, vix, days, settings, strict):
    """One description per day, using only what had finished by that day's close."""
    results = []
    position_index = position_vix = 0
    for day in days:
        while position_index < len(index) and index[position_index].time.date() <= day:
            position_index += 1
        while position_vix < len(vix) and vix[position_vix].time.date() <= day:
            position_vix += 1
        calendar = {"expected_days": days} if strict else {"expected_last_day": day}
        inputs = MarketInputs(as_of=datetime.combine(day, time(15, 30), INDIA),
                              index_daily=index[max(0, position_index - 70):position_index],
                              vix_daily=vix[max(0, position_vix - 260):position_vix], **calendar)
        results.append((day, detect_market_condition(inputs, settings)))
    return results


def cause(factor):
    text = factor.reason
    if "missing_day" in text or "too_old" in text:
        return "data blocked: a day is missing or the data is old"
    if "only" in text and "finished days" in text:
        return "not enough history yet"
    if ":" in text and "(" in text:
        return "data blocked: other"
    return text


def table(counter, total):
    return ["| Result | Days | Share |", "|---|---|---|"] + [f"| {k} | {v} | {100 * v / total:.1f}% |" for k, v in counter.most_common()]


def main():
    settings = load_settings(ROOT / "config")
    index = load_candles(INDEX / "NIFTY.csv").rows
    vix = load_candles(INDEX / "INDIA_VIX.csv").rows
    nse_folder = DATA / "daily_prices" / "nse_official_daily_files"
    first = index[0].time.date()
    days = [d for d in index_trading_days(nse_folder) if d >= first]
    weekend = [d for d in nse_trading_days(nse_folder) if d >= first and is_weekend_special_session(d)]
    still_missing = {name: [d for d in days if d not in {c.time.date() for c in rows}]
                     for name, rows in (("NIFTY", index), ("India VIX", vix))}
    out = ["# Market condition on saved history", "",
           f"Made by `tools/describe_saved_days.py` from the saved NIFTY and India VIX daily files, {days[0]} to {days[-1]} "
           f"({len(days)} NSE weekdays). Each day uses only data finished by that day's close.",
           f"Weekend special sessions are not required in index files (owner decision, 1 Dec 2026): {len(weekend)} skipped "
           f"({', '.join(map(str, weekend))}).", "",
           "Weekday NSE days still missing (fill with `tools/fill_index_gaps.py`):",
           *[f"- {name}: {len(d)} ({', '.join(map(str, d)) or 'none'})" for name, d in still_missing.items()],
           "The rules are **proposed**. This shows how often each description appears. **It does not show that any description "
           "predicts prices or helps to make money.** The other five factors need intraday, breadth or calendar data and are not covered.", ""]
    rows_by_mode = {}
    for strict, title in ((True, "A. Strict: every NSE weekday must be present (how the tool behaves now)"),
                          (False, "B. For comparison only: gaps not checked, only that the newest day is present")):
        results = run(index, vix, days, settings, strict)
        rows_by_mode[strict] = results
        total = len(results)
        out += [f"## {title}", "", "### Direction", ""] + table(Counter(r.value("direction") for _, r in results), total)
        out += ["", "Why a day was unclear:", ""] + table(
            Counter(cause(r.factors["direction"]) for _, r in results if r.value("direction") == "unclear"), total)
        out += ["", "### Volatility", ""] + table(Counter(r.value("volatility") for _, r in results), total) + [""]
    loose = [r.value("direction") for _, r in rows_by_mode[False]]
    changes = sum(1 for a, b in zip(loose, loose[1:]) if a != b)
    newest_day, newest = rows_by_mode[True][-1]
    out += ["## How steady is the direction?", f"In view B the direction label changed {changes} times in {len(loose)} days.", "",
            f"## Newest saved day, {newest_day} (strict)",
            f"- Direction: **{newest.value('direction')}**. {newest.factors['direction'].reason}",
            f"- Volatility: **{newest.value('volatility')}**. {newest.factors['volatility'].reason}"]
    (ROOT / "docs" / "MARKET_CONDITION_HISTORY.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    results_dir = DATA / "quality_results"
    results_dir.mkdir(exist_ok=True)
    with (results_dir / "market_condition_by_day.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["day", "direction_strict", "volatility_strict", "direction_gaps_not_checked", "volatility_gaps_not_checked"])
        for (day, a), (_, b) in zip(rows_by_mode[True], rows_by_mode[False]):
            writer.writerow([day, a.value("direction"), a.value("volatility"), b.value("direction"), b.value("volatility")])
    print("\n".join(out))


main()
