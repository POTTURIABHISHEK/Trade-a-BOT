"""
list_day_types.py

WHAT IT DOES : Lists every 2022-2024 trading day with the market type known BEFORE the market opened (high
               volatility, bullish, bearish, sideways or unclear), the opening gap known at 9:15, and bullish days
               that later reversed. Writes docs/DAY_TYPES_2022_2024.md and
               data/quality_results/day_types_2022_2024.csv.
WHY NEEDED   : The owner wants to build strategies one day type at a time, starting with bullish days.
CHANGE IT    : when you want other years. The day type rules are in config/market_conditions.toml.
BUILD STAGE  : 4 (Analysis)
STATUS       : BUILT. It describes days only: no strategy result is used. The rules are proposed, not proven.
RUN          : python -I tools/list_day_types.py     (after tools/describe_saved_days.py has made the labels)

The saved label of a day uses that day's closing price, so each day here takes the PREVIOUS day's label.
The "what happened" figures are known only after the close. They must never be used to enter a trade.
"""
import csv
import sys
import tomllib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABELS = ROOT / "data" / "quality_results" / "market_condition_by_day.csv"
NIFTY = ROOT / "data" / "daily_prices" / "index_sector_and_vix" / "NIFTY.csv"
VIX = NIFTY.with_name("INDIA_VIX.csv")
RULES = ROOT / "config" / "market_conditions.toml"
TABLE = ROOT / "data" / "quality_results" / "day_types_2022_2024.csv"
PAGE = ROOT / "docs" / "DAY_TYPES_2022_2024.md"
YEARS = ("2022", "2023", "2024")
TYPES = ("high volatility", "bullish", "bearish", "sideways", "unclear")
# The three limits the earlier tool used (its app/core/config.py), applied here to daily prices
VIX_LEVEL, VIX_JUMP_PERCENT, REVERSAL_PERCENT = 25.0, 10.0, 0.75


def high_volatility(vix: dict, before: str, earlier):
    """True, False, or None when VIX figures are missing. Uses only closes before the day being labelled."""
    newest, older = vix.get(before), vix.get(earlier)
    if newest is not None and newest >= VIX_LEVEL:
        return True
    if newest is None or older is None:
        return None
    return (newest / older - 1) * 100 >= VIX_JUMP_PERCENT


def label_days(labels: list, nifty: dict, gap_percent: float, vix: dict | None = None, lows: dict | None = None) -> list:
    """labels: rows of the saved label file in date order. nifty: {day: (open, close)}.
    vix: {day: close}. lows: {day: low}. High volatility comes first, as in the earlier tool."""
    out = []
    for index, (before, today) in enumerate(zip(labels, labels[1:])):
        day = today["day"]
        if day[:4] not in YEARS:
            continue
        price, earlier = nifty.get(day), nifty.get(before["day"])
        gap = (price[0] / earlier[1] - 1) * 100 if price and earlier else None
        opening = "unknown" if gap is None else "gap up" if gap >= gap_percent else "gap down" if gap <= -gap_percent else "flat"
        jumpy = high_volatility(vix or {}, before["day"], labels[index - 1]["day"] if index else None)
        kind, strict = ("high volatility" if jumpy else before[name]
                        for name in ("direction_gaps_not_checked", "direction_strict"))
        low = (lows or {}).get(day)
        reversal = (kind == "bullish" and price is not None and low is not None
                    and (low / price[0] - 1) * 100 <= -REVERSAL_PERCENT)
        out.append({"day": day, "label_from": before["day"], "type_before_open": kind,
                    "strict_type_before_open": strict, "trend_before_open": before["direction_gaps_not_checked"],
                    "vix_figures_missing": jumpy is None, "reversed_during_day": reversal,
                    "opening": opening, "gap_percent": None if gap is None else round(gap, 2),
                    "after_close_open_to_close_percent": round((price[1] / price[0] - 1) * 100, 2) if price else None})
    return out


def happened(rows: list) -> str:
    """How days of a group really moved from open to close. Description only."""
    moves = [r["after_close_open_to_close_percent"] for r in rows if r["after_close_open_to_close_percent"] is not None]
    if not moves:
        return "- | -"
    return f"{100 * sum(m > 0 for m in moves) / len(moves):.0f}% | {sum(moves) / len(moves):+.2f}%"


def build_page(rows: list) -> str:
    out = ["# Day types, 2022 to 2024", "",
           "Made by `tools/list_day_types.py`. Each day is described by what was known **before it opened** (NIFTY up to "
           "the previous close), using the proposed rules in `config/market_conditions.toml`, unchanged. "
           "No strategy result is used here.", "",
           "- **high volatility** (checked first, as in the earlier tool): at the previous close India VIX was "
           f"{VIX_LEVEL:.0f} or more, or had risen {VIX_JUMP_PERCENT:.0f}% or more that day.",
           "- **bullish:** price above a rising 20-day average, which is above the 50-day average, in a fairly straight move.",
           "- **bearish:** the same, downwards. **sideways:** going nowhere, averages close together.",
           "- **unclear:** none of these fits, or the move came mostly from one day, or data is missing.", "",
           "## 1. How many days of each type", "",
           "| Year | High volatility | Bullish | Bearish | Sideways | Unclear | All |", "|---|---|---|---|---|---|---|"]
    for year in YEARS + ("All",):
        group = [r for r in rows if year == "All" or r["day"].startswith(year)]
        count = Counter(r["type_before_open"] for r in group)
        out.append(f"| {year} | " + " | ".join(str(count[t]) for t in TYPES) + f" | {len(group)} |")
    differ = sum(r["type_before_open"] != r["strict_type_before_open"] for r in rows)
    out += ["", f"**Missing data:** the main label above only requires the newest NIFTY day. A strict rule that rejects any "
            f"missing day in the recent history changes **{differ} days**. Which sessions count as required is set by "
            "`tools/describe_saved_days.py` (see `INDEX_GAP_FILL.md`). Both labels are in the CSV file.", "",
            "## 2. Did the label tell us how the day would go? (known only after the close)", "",
            "NIFTY from the day's open to its close. An intraday buy needs more than a label: costs also apply.", "",
            "| Year | Type known before open | Days | Days that closed above their open | Average open to close |",
            "|---|---|---|---|---|"]
    for year in YEARS + ("All",):
        for kind in TYPES:
            group = [r for r in rows if r["type_before_open"] == kind and (year == "All" or r["day"].startswith(year))]
            out.append(f"| {year} | {kind} | {len(group)} | {happened(group)} |")
    out += ["", "## The reversal type: only known during the day", "",
            f"In the earlier tool's dashboard a rising day became a reversal when the index was {REVERSAL_PERCENT}% or more "
            "below its open. Below: bullish-type days on which that happened **at some time**. Daily prices do not say "
            "when, so it cannot be used before the moment it happens.", "",
            "| Year | Bullish days | Later reversed |", "|---|---|---|"]
    for year in YEARS + ("All",):
        group = [r for r in rows if r["type_before_open"] == "bullish" and (year == "All" or r["day"].startswith(year))]
        out.append(f"| {year} | {len(group)} | {sum(r['reversed_during_day'] for r in group)} |")
    out += ["", f"High volatility could not be fully checked on {sum(r['vix_figures_missing'] for r in rows)} days "
            "(India VIX figures missing); those days keep their trend label.", "",
            "These are the earlier tool's names and limits applied to daily prices. Its own detector worked on "
            "15-minute prices during the day, counted mixed days as range-bound, and is not reproduced here."]
    out += ["", "## 3. Opening gap, known at 9:15 (all three years)", "",
            "| Type before open | Gap up | Flat | Gap down | Unknown |", "|---|---|---|---|---|"]
    for kind in TYPES:
        count = Counter(r["opening"] for r in rows if r["type_before_open"] == kind)
        out.append(f"| {kind} | {count['gap up']} | {count['flat']} | {count['gap down']} | {count['unknown']} |")
    out += ["", "## 4. The days (day of the month)"]
    for kind in TYPES[:4]:
        out += ["", f"### {kind.title()} days", "", "| Month | Days |", "|---|---|"]
        months = {}
        for r in rows:
            if r["type_before_open"] == kind:
                months.setdefault(r["day"][:7], []).append(r["day"][8:].lstrip("0"))
        out += [f"| {month} | {', '.join(days)} |" for month, days in months.items()]
    out += ["", "Unclear days are in `data/quality_results/day_types_2022_2024.csv` with all the others.", "",
            "## Limits", "",
            "- The rules are starting values. They are not proven to predict prices.",
            "- The label looks at the earlier trend. It does not know today's news or what happens during the day.",
            "- NIFTY prices come from the saved index file, which was not checked against NSE's own index files.",
            "- 2022 to 2024 results have been seen before, so they are not fresh years for a final proof."]
    return "\n".join(out) + "\n"


def main() -> int:
    with open(LABELS, newline="", encoding="utf-8") as handle:
        labels = list(csv.DictReader(handle))
    with open(NIFTY, newline="", encoding="utf-8") as handle:
        nifty = {r["datetime"][:10]: (float(r["open"]), float(r["close"])) for r in csv.DictReader(handle)}
    with open(RULES, "rb") as handle:
        gap = tomllib.load(handle)["opening"]["gap_percent"]
    with open(NIFTY, newline="", encoding="utf-8") as handle:
        lows = {r["datetime"][:10]: float(r["low"]) for r in csv.DictReader(handle)}
    with open(VIX, newline="", encoding="utf-8") as handle:
        vix = {r["datetime"][:10]: float(r["close"]) for r in csv.DictReader(handle)}
    rows = label_days(labels, nifty, gap, vix, lows)
    with open(TABLE, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    PAGE.write_text(build_page(rows), encoding="utf-8", newline="\n")
    print(f"{len(rows)} days written to {PAGE} and {TABLE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
