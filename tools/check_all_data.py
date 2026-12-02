"""
check_all_data.py

WHAT IT DOES : Runs the data checks over the copied data and writes docs/DATA_QUALITY_REPORT.md
               plus one result line per file in data/quality_results/.
WHY NEEDED   : Before any test of a strategy you must know which data can be trusted.
CHANGE IT    : when you add a dataset or want another measurement in the report.
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT (stage 3). Reads data/ only. Repairs nothing. Options files are NOT checked.
RUN          : python -I tools/check_all_data.py       (takes several minutes)
"""
import csv
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from abhi_trader.data_quality.check_data import check_candles                 # noqa: E402
from abhi_trader.shared.clock import INDIA                                    # noqa: E402
from abhi_trader.shared.settings import load_settings                         # noqa: E402
from abhi_trader.sources.market_history import (SourceError, load_candles,    # noqa: E402
                                                load_nse_daily_file, load_recorded_quotes, nse_trading_days)

DATA = ROOT / "data"
RESULTS = DATA / "quality_results"
RULES = load_settings(ROOT / "config").data
NSE = DATA / "daily_prices" / "nse_official_daily_files"
BROKEN = {"unreadable_rows", "price_not_above_zero", "high_below_low", "open_or_close_outside_range",
          "negative_volume", "repeated_time", "out_of_order", "no_data"}
SETS = [("daily_prices/index_sector_and_vix", None), ("needs_checking_before_use/daily_prices_fo_list", None),
        ("needs_checking_before_use/daily_prices_all_stocks", None), ("needs_checking_before_use/daily_prices_etf", None),
        ("intraday_prices_with_gaps/main_set", 15), ("needs_checking_before_use/second_intraday_set", 15),
        ("needs_checking_before_use/hourly_prices", 60)]


def percent(part, whole):
    return f"{100 * part / whole:.1f}%" if whole else "-"


def save(name, header, rows):
    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def check_nse_files(days, wanted_symbols):
    """Checks every NSE daily file, measures price breaks, and keeps recent closes for comparison."""
    bad_files, bad_rows, repeated, total = [], Counter(), 0, 0
    previous, big_moves, base_changes, examples = {}, Counter(), 0, []
    recent_days, recent = set(days[-250:]), defaultdict(dict)
    for index, day in enumerate(days):
        try:
            loaded = load_nse_daily_file(NSE / f"{day:%Y%m%d}.csv")
        except SourceError as error:
            bad_files.append(str(error))
            continue
        bad_rows["unreadable"] += len(loaded.unreadable)
        seen = set()
        for row in loaded.rows:
            total += 1
            c = row.candle
            if (row.symbol, row.series) in seen:
                repeated += 1
            seen.add((row.symbol, row.series))
            if min(c.open, c.high, c.low, c.close) <= 0:
                bad_rows["price not above zero"] += 1
                continue
            if c.high < c.low or not (c.low <= c.open <= c.high and c.low <= c.close <= c.high):
                bad_rows["open, high, low and close do not fit"] += 1
            if row.series != "EQ":
                continue
            before = previous.get(row.symbol)
            if before and before[0] == index - 1:               # only neighbouring files
                last_close = before[1]
                move = c.close / last_close - 1
                base_differs = abs(row.previous_close / last_close - 1) > 0.005
                base_changes += base_differs
                if abs(move) * 100 > RULES.candles.flag_daily_move_percent:
                    kind = "previous-close column was changed too" if base_differs else "previous-close column unchanged"
                    big_moves[kind] += 1
                    if move < -0.4:
                        examples.append((str(day), row.symbol, last_close, row.previous_close, c.close, kind))
            previous[row.symbol] = (index, c.close)
            if day in recent_days and row.symbol in wanted_symbols:
                recent[row.symbol][day] = c.close
    save("nse_large_falls.csv", ["day", "symbol", "close_day_before", "nse_previous_close", "close", "kind"], examples)
    return dict(files=len(days), rows=total, bad_files=bad_files, bad_rows=bad_rows, repeated=repeated,
                big_moves=big_moves, base_changes=base_changes, examples=examples, recent=recent)


def check_symbol_set(folder, minutes, days):
    results, summary = [], Counter()
    latest = days[-1]
    for path in sorted((DATA / folder).glob("*.csv")):
        try:
            loaded = load_candles(path)
        except SourceError as error:
            summary["files"] += 1
            summary["wrong kind of file"] += 1
            results.append([path.name, 0, "", "", "wrong kind of file", str(error)])
            continue
        candles = loaded.rows
        summary["files"] += 1
        if not candles:
            summary["empty"] += 1
            results.append([path.name, 0, "", "", "empty", ""])
            continue
        end = candles[-1].time
        now = end + (timedelta(minutes=minutes) if minutes else timedelta(hours=20))
        verdict = check_candles(candles, RULES, interval_minutes=minutes, now=now, unreadable=loaded.unreadable,
                                expected_last_day=None if minutes else end.date(), window=len(candles))
        codes = verdict.codes
        first_day, last_day = candles[0].time.date(), end.date()
        have = {c.time.date() for c in candles}
        expected = [d for d in days if first_day <= d <= last_day]
        absent = [d for d in expected if d not in have]
        missing_days = len(absent)
        weekdays_absent = sum(1 for d in absent if d.weekday() < 5)
        flags = {"broken rows": bool(codes & BROKEN), "fewer than the minimum history": "not_enough_history" in codes,
                 "ends before the newest NSE day": last_day < latest, "has missing weekdays": weekdays_absent > 0,
                 "missing weekend special sessions": missing_days > weekdays_absent,
                 "open or close outside high-low": "open_or_close_outside_range" in codes,
                 "negative volume": "negative_volume" in codes,
                 "has gaps inside a day": "missing_candle" in codes, "has a large unexplained move": "large_price_move" in codes}
        summary.update(name for name, on in flags.items() if on)
        if not any(flags.values()):
            summary["no problem found by these checks"] += 1
        results.append([path.name, len(candles), first_day, last_day, "; ".join(n for n, on in flags.items() if on),
                        f"missing weekdays: {weekdays_absent}, weekend sessions: {missing_days - weekdays_absent}; " + " | ".join(f"{f.code}: {f.detail}" for f in verdict.findings)])
    save(folder.replace("/", "__") + ".csv", ["file", "rows", "first_day", "last_day", "problems", "details"], results)
    return summary


def compare_with_nse(folder, recent):
    compared = different = symbols = symbols_with_difference = 0
    for symbol, closes in recent.items():
        path = DATA / folder / f"{symbol}.csv"
        if not path.is_file():
            continue
        saved = {c.time.date(): c.close for c in load_candles(path).rows}
        shared = [d for d in closes if d in saved]
        if not shared:
            continue
        off = [d for d in shared if abs(saved[d] / closes[d] - 1) * 100 > RULES.two_sources.max_price_difference_percent]
        symbols += 1
        symbols_with_difference += bool(off)
        compared += len(shared)
        different += len(off)
    return symbols, symbols_with_difference, compared, different


def check_quotes():
    rows = []
    for path in sorted((DATA / "recorded_live_quotes").glob("*_quotes.csv")):
        loaded = load_recorded_quotes(path)
        quotes = loaded.rows
        if not quotes:
            rows.append([path.name[:8], "-", "-", 0, "-", "-", "-", "-"])
            continue
        moments = sorted({q.received for q in quotes})
        silence = max(((b - a).total_seconds() for a, b in zip(moments, moments[1:])), default=0)
        no_prices = sum(1 for q in quotes if q.bid <= 0 or q.ask <= 0)
        crossed = sum(1 for q in quotes if 0 < q.ask < q.bid)
        ages = [(q.received - q.exchange_time).total_seconds() for q in quotes if q.exchange_time]
        old = sum(1 for a in ages if a > RULES.live_quotes.max_age_seconds)
        no_time = len(quotes) - len(ages)
        rows.append([path.name[:8], f"{moments[0]:%H:%M}", f"{moments[-1]:%H:%M}", len(moments), f"{silence:.0f}",
                     percent(no_prices, len(quotes)), crossed,
                     (f"{statistics.median(ages):.0f} s, {percent(old, len(ages))} older than limit" if ages else "no usable update time")
                     + (f"; {percent(no_time, len(quotes))} without a time" if no_time and ages else "")])
    save("recorded_quotes_by_day.csv", ["day", "first", "last", "snapshots", "longest_silence_s", "without_bid_or_ask",
                                        "crossed", "age_at_save"], rows)
    return rows


def main():
    started = datetime.now(INDIA)
    days = nse_trading_days(NSE)
    wanted = {p.stem for p in (DATA / "needs_checking_before_use/daily_prices_fo_list").glob("*.csv")}
    print("NSE daily files...", flush=True)
    nse = check_nse_files(days, wanted)
    sets = {}
    for folder, minutes in SETS:
        print(folder, flush=True)
        sets[folder] = check_symbol_set(folder, minutes, days)
    print("comparing sources and quotes...", flush=True)
    compared = {f: compare_with_nse(f, nse["recent"]) for f in
                ("needs_checking_before_use/daily_prices_fo_list", "needs_checking_before_use/daily_prices_all_stocks")}
    quotes = check_quotes()

    weekdays_without = [d for d in (days[0] + timedelta(n) for n in range((days[-1] - days[0]).days + 1))
                        if d.weekday() < 5 and d not in set(days)]
    out = ["# Data quality report", "",
           f"Made by `tools/check_all_data.py` on {started:%d %b %Y, %H:%M} India time. It reads `data/` and repairs nothing.",
           "A file with no problem found is **not** proven correct: only the checks listed here were run.",
           "Whole histories were checked, so one old problem flags a file. A live decision checks only the recent part it uses.",
           "Limits come from `config/data_checks.toml` and are **proposed, not approved**.",
           "Per-file results are in `data/quality_results/`.", "",
           "## 1. NSE daily files",
           f"- Files: {nse['files']}, from {days[0]} to {days[-1]}. Rows: {nse['rows']:,}. Files that could not be read: {len(nse['bad_files'])}.",
           f"- Rows with problems: {dict(nse['bad_rows']) if sum(nse['bad_rows'].values()) else 'none found'}. Repeated stock rows in a day: {nse['repeated']}.",
           f"- Weekdays with no file: {len(weekdays_without)}. These may be holidays or missing files: **not checked against an official holiday list**.",
           "", "### Splits and bonuses (EQ series, neighbouring days)",
           f"- Days where the previous-close column differs from the earlier file's close by over 0.5%: {nse['base_changes']:,}.",
           f"- Close-to-close moves over {RULES.candles.flag_daily_move_percent:.0f}%: {sum(nse['big_moves'].values()):,} "
           f"({', '.join(f'{k}: {v:,}' for k, v in nse['big_moves'].items()) or 'none'})."]
    sample = [e for e in sorted(nse["examples"], key=lambda e: e[4] / e[2]) if 0.05 < e[4] / e[2] < 0.55][-8:]
    if sample:
        out += ["", "Examples of falls near or beyond half (see `data/quality_results/nse_large_falls.csv`):", "",
                "| Day | Stock | Close day before | NSE previous close | Close | Kind |", "|---|---|---|---|---|---|"]
        out += [f"| {a} | {b} | {c} | {d} | {e} | {f} |" for a, b, c, d, e, f in sample]
    out += ["", "A large fall can be a split, a bonus, another corporate action or a real fall. This data alone does not say which.",
            "**Do not use these prices across such days without a dated corporate-action list.**",
            "", "## 2. Per-stock price files",
            "Counts are files. One file can have several problems; 'broken rows' includes the two lines under it. Missing days are compared "
            "with the days that have an NSE file, between the file's own first and last day. NSE sometimes trades on a weekend; "
            "many sets lack those sessions.", ""]
    names = ["files", "no problem found by these checks", "broken rows", "wrong kind of file", "empty", "fewer than the minimum history",
             "open or close outside high-low", "negative volume", "ends before the newest NSE day", "has missing weekdays",
             "missing weekend special sessions", "has gaps inside a day", "has a large unexplained move"]
    short = {f: f.split("/")[1] for f, _ in SETS}
    out += ["| Check | " + " | ".join(short.values()) + " |", "|---" * (len(SETS) + 1) + "|"]
    out += [f"| {n} | " + " | ".join(str(sets[f].get(n, 0)) for f, _ in SETS) + " |" for n in names]
    out += ["", "## 3. Do the daily sets agree with NSE? (latest 250 NSE days, stocks in the F&O-list set)"]
    for folder, (symbols, with_diff, total, different) in compared.items():
        out.append(f"- `{short[folder]}`: {symbols} stocks, {total:,} day-prices compared. Differ by more than "
                   f"{RULES.two_sources.max_price_difference_percent}%: {different:,} ({percent(different, total)}), in {with_diff} stocks.")
    out += ["Differences may come from price adjustments or from errors. This report does not decide which.",
            "", "## 4. Recorded live quotes",
            f"Age = save time minus the exchange's last update for that stock; limit {RULES.live_quotes.max_age_seconds} s. "
            "A quiet stock can have an old update time even when the feed works. This also depends on the PC clock.", "",
            "| Day | First | Last | Snapshots | Longest silence (s) | No buy or sell price | Crossed | Middle age at save |",
            "|---|---|---|---|---|---|---|---|"]
    out += ["| " + " | ".join(str(v) for v in row) + " |" for row in quotes]
    out += ["", "## Not checked", "Options files, news files, official holidays, corporate actions, provider licences, and any live feed."]
    (ROOT / "docs" / "DATA_QUALITY_REPORT.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"done in {(datetime.now(INDIA) - started).total_seconds():.0f} s")


main()
