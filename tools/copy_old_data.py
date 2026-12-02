"""
copy_old_data.py

WHAT IT DOES : Copies useful data from the old Abhi-Trading folder into data/ with clear folder names,
               checks every copy against the original, and writes data/DATA_CATALOG.md.
WHY NEEDED   : So you can see what each dataset is, where it came from and how far to trust it.
CHANGE IT    : when you want to add or leave out a dataset (edit DATASETS below).
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT. Run once on 28 Nov 2026; the copy does not update itself.
SAFETY       : Only reads the old folder. Copies only the files named in DATASETS, so .env, keys and
               cookie files are never opened or copied. Never replaces a file that already exists.
RUN          : python -I tools/copy_old_data.py <old Abhi-Trading folder>
"""
import csv
import hashlib
import shutil
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

OLD = Path(sys.argv[1])
DATA = Path(__file__).resolve().parent.parent / "data"

READY, RESEARCH, CHECK = "Use", "Research only", "Check before use"

# (new folder, old folder, [(old file pattern, new name or None to keep)], trust, what it is, why we keep it, warning)
DATASETS = [
    ("daily_prices/nse_official_daily_files", "market_data/bhav/raw", [("*.csv", None)], READY,
     "NSE daily files, one per trading day, named YYYYMMDD", "Main daily history; includes delisted stocks",
     "Prices need split and bonus handling before use. An earlier check found 2,702 files from 2016 with no repeats."),
    ("daily_prices/market_holidays", "market_data/bhav", [("holidays.txt", "dates_without_nse_daily_file.txt")], CHECK,
     "Date list kept by the old downloader", "Helps tell a holiday from a missing day",
     "Also appears to list weekends; confirm against the official holiday calendar."),
    ("daily_prices/index_sector_and_vix", "market_data/daily_index", [("*.csv", None)], READY,
     "Daily NIFTY, broad indices, sectors and India VIX", "Market condition and comparison",
     "Check the original provider and permitted use."),
    ("options_end_of_day", "market_data/fo", [
        ("index_options.csv", "index_options_daily.csv"),
        ("stock_options_entries.csv", "stock_options_selected_days_daily.csv"),
        ("gap_options.csv", "stock_options_gap_days_daily.csv"),
        ("days_done.txt", "index_options_days_collected.txt"),
        ("stock_days_done.txt", "stock_options_selected_days_collected.txt"),
        ("gap_days_done.txt", "stock_options_gap_days_collected.txt")], RESEARCH,
     "One row per option contract per day (selected days only for stocks)", "Daily options research",
     "END OF DAY ONLY: it cannot test intraday options entries or exits. Many contracts did not trade."),
    ("recorded_live_quotes", "output/live", [("*_quotes.csv", None), ("*_trades.csv", None), ("*_feed_metrics.json", None), ("*_paper.md", None)], RESEARCH,
     "Quotes recorded by the old tool, with its paper trades and feed health", "Real buy and sell prices for replay tests",
     "Earlier check: few days are complete; 23 Nov looked frozen without buy and sell prices."),
    ("news_history", "output/news", [("headlines.csv", "news_headlines_with_first_seen_time.csv"),
        ("stock_news.csv", "stock_gap_news_records.csv"), ("calls.csv", "old_news_market_calls.csv"),
        ("scoreboard.csv", "old_news_call_results.csv"), ("names.json", "stock_symbol_to_company_name.json")], RESEARCH,
     "Headlines (titles only) and the old news method's records", "Testing news formats and AI handling",
     "A few weeks only. It cannot prove that news rules make money."),
    ("reference_lists", "market_data", [("nse_all_equities.csv", "nse_listed_companies.csv")], CHECK,
     "List of NSE listed companies", "Matching symbols to company names", "A snapshot; check its date before use."),
    ("intraday_prices_with_gaps/main_set", "market_data", [("*.csv", None)], RESEARCH,
     "Per-symbol price files used by the old tool for intraday work", "Early intraday research",
     "Earlier check: many watched stocks have missing or old history. NIFTY_recent_backup is a backup file: do not count it as a second index."),
    ("needs_checking_before_use/second_intraday_set", "market_data/deep", [("*.csv", None)], CHECK,
     "A second per-symbol intraday set (old folder name: deep)", "May fill some intraday gaps",
     "Compare with the main set first."),
    ("needs_checking_before_use/hourly_prices", "market_data/60m", [("*.csv", None)], CHECK,
     "Per-symbol hourly prices (old folder name: 60m)", "Longer-view research", "Check provider, adjustments and zero volumes."),
    ("needs_checking_before_use/daily_prices_fo_list", "market_data/daily", [("*.csv", None)], CHECK,
     "Per-symbol daily prices (old folder name: daily)", "Convenient daily history",
     "Check how it differs from the NSE files. Choosing stocks from today's list can flatter past results."),
    ("needs_checking_before_use/daily_prices_all_stocks", "market_data/daily_all", [("*.csv", None)], CHECK,
     "Per-symbol daily prices for a wider list (old folder name: daily_all)", "Convenient long history",
     "Check provider and adjustments. An earlier check found one unreadable file named _index."),
    ("needs_checking_before_use/daily_prices_etf", "market_data/daily_etf", [("*.csv", None)], CHECK,
     "Daily ETF prices", "Comparison with simple investments", "Check provider and adjustments."),
]


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def candle_minutes(path):
    """Most common same-day step between rows, from the end of a price file. None if it has no time column."""
    with path.open("rb") as f:
        header = f.readline().decode("utf-8", "replace").lower()
        if not header.startswith("datetime,"):
            return None
        f.seek(0, 2)
        f.seek(max(0, f.tell() - 40000))
        lines = f.read().decode("utf-8", "replace").splitlines()[1:]
    times = []
    for line in lines:
        try:
            times.append(datetime.fromisoformat(line.split(",")[0]))
        except ValueError:
            pass
    steps = Counter(int((b - a).total_seconds() // 60) for a, b in zip(times, times[1:]) if a.date() == b.date() and b > a)
    if steps:
        return steps.most_common(1)[0][0]
    return "daily" if len(times) > 1 else None


def main():
    assert (OLD / "market_data").is_dir(), "that is not the old Abhi-Trading folder"
    catalog, manifest, bad = [], [], []
    for new_dir, old_dir, patterns, trust, what, why, warning in DATASETS:
        target = DATA / new_dir
        target.mkdir(parents=True, exist_ok=True)
        count = size = 0
        intervals = Counter()
        unusable = []
        for pattern, new_name in patterns:
            for source in sorted((OLD / old_dir).glob(pattern)):
                if not source.is_file() or (new_dir.endswith("main_set") and source.name == "nse_all_equities.csv"):
                    continue
                copy = target / (new_name or source.name)
                if not copy.exists():
                    shutil.copy2(source, copy)
                fingerprint = digest(copy)
                if fingerprint != digest(source):
                    bad.append(str(copy))
                count += 1
                size += copy.stat().st_size
                manifest.append((str(copy.relative_to(DATA)).replace("\\", "/"), f"{old_dir}/{source.name}", copy.stat().st_size, fingerprint))
                if copy.suffix == ".csv":
                    step = candle_minutes(copy)
                    if step is not None:
                        intervals[step] += 1
                    else:
                        with copy.open("rb") as f:
                            if f.readline().lower().startswith(b"datetime,"):
                                unusable.append(copy.name)
        if unusable:
            warning += f" **Not usable as history (one row or none): {', '.join(unusable)}.**"
        catalog.append((new_dir, old_dir, count, size, trust, what, why, warning, intervals))
        print(f"{new_dir}: {count} files, {size / 1048576:.0f} MB", flush=True)

    with (DATA / "copy_record.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["new_file", "old_file", "bytes", "sha256"])
        w.writerows(manifest)

    def label(step):
        return "daily" if step == "daily" else f"{step}-minute"

    out = ["# Data catalog", "",
           f"Copied from the old Abhi-Trading folder on {datetime.now():%d %b %Y}. The originals were only read.",
           f"**{len(manifest)} files, {sum(m[2] for m in manifest) / 1048576:.0f} MB. Copies that differ from their original: {len(bad)}.**",
           "`copy_record.csv` links every file to its old location. This is a one-time copy: it does not update itself.", "",
           "**Trust levels:** Use = suitable after normal data checks. Research only = known limits. Check before use = not yet verified.", "",
           "| Folder in data/ | Old folder | Files | MB | Trust |", "|---|---|---|---|---|"]
    for new_dir, old_dir, count, size, trust, *_ in catalog:
        out.append(f"| `{new_dir}` | `{old_dir}` | {count} | {size / 1048576:.0f} | {trust} |")
    for new_dir, old_dir, count, size, trust, what, why, warning, intervals in catalog:
        out += ["", f"## {new_dir}", f"- **What:** {what}", f"- **Why keep it:** {why}", f"- **Be careful:** {warning}"]
        if intervals:
            out.append("- **Candle size found** (from the latest rows of each price file): " + ", ".join(f"{label(k)}: {v} files" for k, v in intervals.most_common()))
    five = sum(c[8].get(5, 0) for c in catalog)
    out += ["", "## The 5-minute gap",
            f"Price files whose latest rows are 5-minute candles: **{five}**. This looks only at the copied files with a `datetime` column.",
            "The planned 5-minute entry test needs suitable 5-minute history.", "",
            "## Not copied", "Passwords, `.env`, keys, cookie files, caches and logs. Old paper accounts and test reports stay where they are, for reference."]
    (DATA / "DATA_CATALOG.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("files:", len(manifest), "mismatches:", len(bad), "5-minute files:", five)
    sys.exit(1 if bad else 0)


main()
