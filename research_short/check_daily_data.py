"""
check_daily_data.py

WHAT IT DOES : Checks the saved NSE daily files for short-term research, above all for splits and bonuses.
               Writes docs/SHORT_TERM_DATA_CHECK.md and a list of suspect price breaks.
WHY NEEDED   : An unhandled bonus or split looks like a huge price fall and would make every test wrong.
CHANGE IT    : when you add a check, or a corporate-action record arrives to compare against.
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT, tested with made-up files. It reads files only: no internet, no broker, no strategy.
RUN          : python -I research_short/check_daily_data.py

It never opens a file dated 2025 or later. It tests no strategy and calculates no profit.
"""
import csv
import sys
from datetime import date
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent.parent
FILES = ROOT / "data" / "daily_prices" / "nse_official_daily_files"
NIFTY = ROOT / "data" / "daily_prices" / "index_sector_and_vix" / "NIFTY.csv"
REPORT = ROOT / "docs" / "SHORT_TERM_DATA_CHECK.md"
SUSPECTS = ROOT / "data" / "quality_results" / "short_term_price_breaks_2016_2024.csv"
LAST_ALLOWED = "20241231"                      # 2025 and 2026 stay unused for the final check
SHARE_SERIES = ("EQ", "BE", "BZ")
BREAK_DOWN, BREAK_UP = 0.76, 1.32              # an overnight move beyond this is looked at
LIQUID_COUNT, LIQUID_DAYS = 200, 120           # "widely traded": top 200 by middle daily value over 120 days
# new price as a share of the old one, for the common splits and bonuses (name, factor)
RATIOS = (("1 bonus for 3", 3 / 4), ("1 bonus for 2", 2 / 3), ("3 for 5", 3 / 5), ("halved: 1:1 bonus or 2-way split", 1 / 2),
          ("2 bonus for 3", 2 / 5), ("one third", 1 / 3), ("one quarter", 1 / 4), ("one fifth", 1 / 5),
          ("one sixth", 1 / 6), ("one tenth", 1 / 10), ("doubled: shares joined", 2.0), ("five times: shares joined", 5.0),
          ("ten times: shares joined", 10.0))
RATIO_ROOM = 0.06
KNOWN = (("RELIANCE", "2017-09-07"), ("TCS", "2018-05-31"), ("INFY", "2018-09-04"), ("HDFCBANK", "2019-09-19"),
         ("EICHERMOT", "2020-08-24"), ("TATASTEEL", "2022-07-28"), ("NESTLEIND", "2024-01-05"))


def day_of(path: Path) -> date:
    return date(int(path.stem[:4]), int(path.stem[4:6]), int(path.stem[6:8]))


def files_to_read(folder: Path) -> list:
    return [p for p in sorted(folder.glob("*.csv")) if len(p.stem) == 8 and p.stem.isdigit() and p.stem <= LAST_ALLOWED]


def read_day(path: Path):
    """Yields (symbol, series, isin, open, high, low, close, prevclose, qty, value) for share rows."""
    with open(path, newline="", encoding="utf-8-sig") as handle:
        rows = csv.reader(handle)
        head = next(rows)
        at = {name: head.index(name) for name in
              ("symbol", "series", "isin", "open", "high", "low", "close", "prevclose", "qty", "value")}
        for row in rows:
            if row[at["series"]] not in SHARE_SERIES:
                continue
            try:
                numbers = [float(row[at[n]]) for n in ("open", "high", "low", "close", "prevclose", "qty", "value")]
            except (ValueError, IndexError):
                yield row[at["symbol"]], row[at["series"]], row[at["isin"]], *([None] * 7)
                continue
            yield row[at["symbol"]], row[at["series"]], row[at["isin"]], *numbers


def nearest_ratio(factor: float):
    name, value = min(RATIOS, key=lambda r: abs(factor / r[1] - 1))
    return name if abs(factor / value - 1) <= RATIO_ROOM else None


def scan(paths: list, say=lambda text: None) -> dict:
    found = {"files": len(paths), "rows": 0, "unreadable": 0, "impossible": 0, "repeated": 0, "days_by_year": {},
             "long_gaps": [], "prev_same": 0, "prev_differs": 0, "breaks": [], "isin_changes": 0, "renames": 0,
             "known": {}, "first_day": None, "last_day": None}
    last = {}          # symbol -> (file number, close, isin)
    names_of = {}      # isin -> symbol
    values = {}        # symbol -> recent daily values
    first_seen, last_seen = {}, {}
    liquid, previous_day = set(), None
    for number, path in enumerate(paths):
        day = day_of(path)
        found["first_day"] = found["first_day"] or day
        found["last_day"] = day
        found["days_by_year"][day.year] = found["days_by_year"].get(day.year, 0) + 1
        if previous_day and (day - previous_day).days > 5:
            found["long_gaps"].append((previous_day, day))
        previous_day = day
        if number % 21 == 0 and number >= LIQUID_DAYS:      # monthly, from earlier days only
            ranked = sorted(((median(v), s) for s, v in values.items()
                             if len(v) >= LIQUID_DAYS // 2 and last[s][0] >= number - 5), reverse=True)
            liquid = {s for _, s in ranked[:LIQUID_COUNT]}
        today = set()
        for symbol, series, isin, open_, high, low, close, prev, qty, value in read_day(path):
            found["rows"] += 1
            if close is None:
                found["unreadable"] += 1
                continue
            if (symbol, series) in today:
                found["repeated"] += 1
                continue
            today.add((symbol, series))
            if min(open_, high, low, close) <= 0 or low > min(open_, close) + 0.001 or high < max(open_, close) - 0.001 \
                    or qty < 0:
                found["impossible"] += 1
                continue
            before = last.get(symbol)
            if names_of.get(isin) not in (None, symbol):
                found["renames"] += 1
            names_of[isin] = symbol
            isin_changed = bool(before and before[2] != isin)
            found["isin_changes"] += isin_changed
            if before and before[0] == number - 1:                  # traded on the file just before
                if prev > 0 and abs(prev / before[1] - 1) <= 0.005:
                    found["prev_same"] += 1
                else:
                    found["prev_differs"] += 1
                factor = open_ / before[1]
                if factor <= BREAK_DOWN or factor >= BREAK_UP:
                    found["breaks"].append({
                        "date": day.isoformat(), "symbol": symbol, "previous_close": before[1], "open": open_,
                        "close": close, "nse_previous_close": prev, "new_over_old": round(factor, 4),
                        "looks_like": nearest_ratio(factor) or "", "isin_changed": isin_changed,
                        "widely_traded": symbol in liquid})
            key = (symbol, day.isoformat())
            if key in KNOWN:
                found["known"][key] = {"previous_close": before[1] if before else None, "nse_previous_close": prev,
                                       "open": open_}
            last[symbol] = (number, close, isin)
            recent = values.setdefault(symbol, [])
            recent.append(value)
            if len(recent) > LIQUID_DAYS:
                del recent[0]
            first_seen.setdefault(symbol, day)
            last_seen[symbol] = day
        if number % 250 == 0:
            say(f"read {number + 1} of {len(paths)} files ...")
    end = found["last_day"]
    found["symbols"] = len(last_seen)
    found["stopped"] = sum((end - d).days > 90 for d in last_seen.values())
    found["started_later"] = sum((d - found["first_day"]).days > 90 for d in first_seen.values())
    return found


def nifty_days(path: Path) -> set:
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return {row["datetime"][:10] for row in csv.DictReader(handle) if row["datetime"][:10] <= "2024-12-31"}


def build_report(found: dict, index_days: set | None, file_days: set) -> str:
    breaks = found["breaks"]
    matched = [b for b in breaks if b["looks_like"]]
    wide = [b for b in breaks if b["widely_traded"]]
    compared = found["prev_same"] + found["prev_differs"]
    out = ["# Short-term research: check of the daily data", "",
           f"NSE daily files from {found['first_day']} to {found['last_day']}. **Files from 2025 on were not opened.** "
           "No strategy was tested and no profit was calculated.", "",
           "## Basic checks", "", "| Check | Result |", "|---|---|",
           f"| Files read | {found['files']:,} |", f"| Share rows (series EQ, BE, BZ) | {found['rows']:,} |",
           f"| Rows with unreadable numbers | {found['unreadable']:,} |",
           f"| Rows with impossible prices | {found['impossible']:,} |",
           f"| Same share and series twice in a day | {found['repeated']:,} |",
           f"| Share names seen | {found['symbols']:,} |",
           f"| Names not seen in the last 90 days (stopped, renamed or moved) | {found['stopped']:,} |",
           f"| Names first seen after the first 90 days | {found['started_later']:,} |",
           f"| Times a share code (ISIN) appears under a different name | {found['renames']:,} |",
           f"| Times a name's share code (ISIN) changed | {found['isin_changes']:,} |", "",
           "Trading days per year: " + ", ".join(f"{y}: {n}" for y, n in sorted(found["days_by_year"].items())), "",
           "Gaps of more than 5 calendar days: " + (", ".join(f"{a} to {b}" for a, b in found["long_gaps"]) or "none"),
           "", "## Splits and bonuses", "",
           f"NSE's previous-close column matched our last saved close (within 0.5%) in **{found['prev_same']:,} of "
           f"{compared:,}** next-day pairs ({found['prev_same'] / compared:.2%})." if compared else "No pairs.",
           "", "Known example dates (checked against the files; the dates themselves are from general knowledge):", "",
           "| Share | Date | Our last close | NSE previous close | Open that day | Adjusted by NSE? |",
           "|---|---|---|---|---|---|"]
    for key in KNOWN:
        seen = found["known"].get(key)
        if not seen or not seen["previous_close"]:
            out.append(f"| {key[0]} | {key[1]} | - | - | - | not found |")
            continue
        adjusted = abs(seen["nse_previous_close"] / seen["previous_close"] - 1) > 0.05
        out.append(f"| {key[0]} | {key[1]} | {seen['previous_close']:g} | {seen['nse_previous_close']:g} | "
                   f"{seen['open']:g} | {'yes' if adjusted else '**no**'} |")
    out += ["", f"**Large overnight price breaks** (open at or below {BREAK_DOWN:.0%}, or at or above {BREAK_UP:.0%}, "
            "of the day before):", "", "| Group | All shares | Widely traded shares |", "|---|---|---|",
            f"| All large breaks | {len(breaks):,} | {len(wide):,} |",
            f"| Size looks like a common split or bonus | {len(matched):,} | "
            f"{sum(b['widely_traded'] for b in matched):,} |",
            f"| ...and the share code also changed | {sum(b['isin_changed'] for b in matched):,} | "
            f"{sum(b['isin_changed'] and b['widely_traded'] for b in matched):,} |",
            f"| Size does not look like one | {len(breaks) - len(matched):,} | "
            f"{len(wide) - sum(b['widely_traded'] for b in matched):,} |", "",
            f"\"Widely traded\" means the top {LIQUID_COUNT} by middle daily traded value over the earlier "
            f"{LIQUID_DAYS} days. It is not known for the first months. A matching size is a **guess, not proof**: "
            "a real crash or a demerger can look the same.", "",
            "**What prices alone cannot find:** small bonuses and splits (for example 1 bonus for 5 or 10), "
            "demergers with small effect, rights issues and dividends. These need a dated record of corporate actions.",
            "", f"Full list: `data/quality_results/{SUSPECTS.name}`.", "", "## Index for comparison", ""]
    if index_days is None:
        out.append("The saved NIFTY daily file could not be read.")
    else:
        missing = sorted(file_days - index_days)
        out.append(f"The saved NIFTY file has {len(file_days) - len(missing):,} of the {len(file_days):,} share trading "
                   f"days. Missing: {len(missing)}" + (f", for example {', '.join(missing[:6])}." if missing else "."))
    return "\n".join(out) + "\n"


def main(folder=FILES, nifty=NIFTY, report=REPORT, suspects=SUSPECTS, say=print) -> int:
    paths = files_to_read(folder)
    if not paths:
        say("STOPPED: no daily files found")
        return 1
    found = scan(paths, say)
    try:
        index_days = nifty_days(nifty)
    except (OSError, KeyError):
        index_days = None
    suspects.parent.mkdir(parents=True, exist_ok=True)
    with open(suspects, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["date", "symbol", "previous_close", "open", "close",
                                                    "nse_previous_close", "new_over_old", "looks_like", "isin_changed",
                                                    "widely_traded"])
        writer.writeheader()
        writer.writerows(found["breaks"])
    text = build_report(found, index_days, {day_of(p).isoformat() for p in paths})
    report.write_text(text, encoding="utf-8", newline="\n")
    say(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
