"""
download_sample.py

WHAT IT DOES : Downloads a small 1-minute price sample from Upstox, saves it unchanged, checks it against the
               NSE daily files and writes docs/SAMPLE_DATA_REPORT.md.
WHY NEEDED   : Shows whether the data is usable before any large download or strategy test.
CHANGE IT    : when you want other stocks or dates (config/sample_download.toml) or another line in the report.
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT (stage 3), tested with made-up replies only. NEVER RUN against the real Upstox service.
RUN          : python -I tools/download_sample.py              shows the plan, connects to nothing
               python -I tools/download_sample.py --download   asks for your token (hidden), downloads and checks
               python -I tools/download_sample.py --check      checks the newest saved sample again

Run --download yourself in your own PowerShell window. Never paste the token into a chat or a file.
"""
import argparse
import csv
import getpass
import gzip
import hashlib
import json
import sys
import time
import tomllib
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from abhi_trader.data_quality.check_minute_sample import check_against_nse, count_unknown_order   # noqa: E402
from abhi_trader.shared.clock import INDIA                                                       # noqa: E402
from abhi_trader.sources import upstox_history as upstox                                         # noqa: E402
from abhi_trader.sources.market_history import SourceError, load_nse_daily_file                  # noqa: E402

PAUSE_SECONDS = 0.5          # far below Upstox's published limits
NSE_FOLDER = ROOT / "data" / "daily_prices" / "nse_official_daily_files"
SAMPLE_FOLDER = ROOT / "data" / "upstox_sample"
REPORT = ROOT / "docs" / "SAMPLE_DATA_REPORT.md"
EARLIER_DAYS_FOR_ATR = 40    # NSE files read before the first day, for the daily movement measure


def load_plan(path: Path) -> dict:
    plan = tomllib.loads(path.read_text(encoding="utf-8"))
    plan["first_day"], plan["last_day"] = date.fromisoformat(plan["first_day"]), date.fromisoformat(plan["last_day"])
    if not 1 <= len(plan["stocks"]) <= 10 or len(set(plan["stocks"])) != len(plan["stocks"]):
        raise SourceError("the sample may hold 1 to 10 different stocks")
    if (plan["last_day"] - plan["first_day"]).days > 100:
        raise SourceError("the sample may cover about 3 months at most")
    return plan


def load_nse(folder: Path, plan: dict) -> dict:
    """{symbol: {"days": [daily candles, oldest first], "isins": [(day, isin)]}} for series EQ."""
    files = sorted(p for p in folder.glob("*.csv") if p.stem.isdigit())
    wanted_from, wanted_to = plan["first_day"].strftime("%Y%m%d"), plan["last_day"].strftime("%Y%m%d")
    earlier = [p for p in files if p.stem < wanted_from][-EARLIER_DAYS_FOR_ATR:]
    chosen = earlier + [p for p in files if wanted_from <= p.stem <= wanted_to]
    found = {s: {"days": [], "isins": []} for s in plan["stocks"]}
    for path in chosen:
        for row in load_nse_daily_file(path).rows:
            if row.series == "EQ" and row.symbol in found:
                found[row.symbol]["days"].append(row.candle)
                found[row.symbol]["isins"].append((row.candle.time.date(), row.isin))
    absent = [s for s, v in found.items() if not any(c.time.date() >= plan["first_day"] for c in v["days"])]
    if absent:
        raise SourceError(f"no NSE daily rows in the period for: {', '.join(absent)}")
    return found


def download(plan: dict, nse: dict, token, folder: Path, *, send=upstox.send_over_https, wait=time.sleep, say=print) -> Path:
    """Saves every reply exactly as received, plus a record of what was asked. Never writes into an old run."""
    run = folder / datetime.now(INDIA).strftime("run_%Y%m%d_%H%M%S_%f")
    run.mkdir(parents=True, exist_ok=False)
    record = {"provider": "Upstox", "candle_minutes": plan["candle_minutes"], "complete": False, "requests": []}

    def save_record():
        (run / "download_record.json").write_text(json.dumps(record, indent=1), encoding="utf-8")

    save_record()
    for symbol in plan["stocks"]:
        isin = nse[symbol]["isins"][-1][1]                      # the newest ISIN
        for first, last in upstox.month_ranges(plan["first_day"], plan["last_day"]):
            url = upstox.history_url(isin, plan["candle_minutes"], first, last)
            body = upstox.request_history(token, url, send=send, wait=wait)
            loaded = upstox.read_reply(body)                    # stops here if the format is not as documented
            name = f"{symbol}_{first.isoformat()}.json.gz"
            (run / name).write_bytes(gzip.compress(body))
            record["requests"].append({"symbol": symbol, "isin": isin, "from": str(first), "to": str(last),
                                       "address": url, "received_at": datetime.now(INDIA).isoformat(),
                                       "file": name, "sha256_of_reply": hashlib.sha256(body).hexdigest(),
                                       "candles": len(loaded.rows), "unreadable": len(loaded.unreadable)})
            save_record()
            say(f"{symbol} {first} to {last}: {len(loaded.rows)} candles")
            wait(PAUSE_SECONDS)
    record["complete"] = True
    save_record()
    return run


def read_saved(run: Path, read=upstox.read_reply):
    record = json.loads((run / "download_record.json").read_text(encoding="utf-8"))
    if not record["complete"]:
        raise SourceError(f"{run.name} is not a complete download: download again")
    candles, unreadable = {}, {}
    for item in record["requests"]:
        body = gzip.decompress((run / item["file"]).read_bytes())
        if hashlib.sha256(body).hexdigest() != item["sha256_of_reply"]:
            raise SourceError(f"{item['file']} has changed since it was downloaded")
        loaded = read(body)
        candles.setdefault(item["symbol"], []).extend(loaded.rows)
        unreadable[item["symbol"]] = unreadable.get(item["symbol"], 0) + len(loaded.unreadable)
    return record, candles, unreadable


def build_report(plan: dict, nse: dict, run: Path, *, read=upstox.read_reply, provider="Upstox",
                 tool_name="tools/download_sample.py") -> str:
    record, candles, unreadable = read_saved(run, read)
    results, orders = {}, {}
    for symbol in plan["stocks"]:
        rows = sorted(candles.get(symbol, []), key=lambda c: c.time)
        official = {c.time.date(): c for c in nse[symbol]["days"] if c.time.date() >= plan["first_day"]}
        results[symbol] = check_against_nse(rows, official, plan["price_tolerance_percent"])
        orders[symbol] = count_unknown_order(rows, nse[symbol]["days"], candle_minutes=plan["candle_minutes"])
    size = sum((run / item["file"]).stat().st_size for item in record["requests"])
    total = sum(r["candles"] for r in results.values())
    out = [f"# Sample data report ({provider} 1-minute)", "",
           f"Made by `{tool_name}` from `{run.name}`: {plan['first_day']} to {plan['last_day']}.",
           "It reports what was checked. **It does not declare the data correct and it does not test any strategy.**", "",
           "## Completeness and basic checks", "",
           "| Stock | NSE days | Days missing | Candles | Unreadable | Impossible | Repeated times | Outside 9:15-3:29 | Days with missing minutes | Missing minutes |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for s, r in results.items():
        out.append(f"| {s} | {r['nse_days']} | {len(r['days_missing'])} | {r['candles']} | {unreadable.get(s, 0)} | "
                   f"{r['broken_candles']} | {r['repeated_times']} | {r['outside_normal_hours']} | "
                   f"{r['days_with_missing_minutes']} | {r['missing_minutes']} |")
    out += ["", "A missing minute may mean no trade happened, or that data is missing.", "",
            "## Compared with NSE daily files", "",
            f"Open, high or low differing by more than {plan['price_tolerance_percent']}%. The closing price is not compared, "
            "because NSE's close is calculated differently from the last minute's price.", "",
            "| Stock | Days that differ | Days not in NSE files | Middle volume (candles / NSE) |", "|---|---|---|---|"]
    for s, r in results.items():
        ratio = "unknown" if r["middle_volume_ratio"] is None else f"{r['middle_volume_ratio']:.3f}"
        out.append(f"| {s} | {r['differing_days']} | {len(r['days_not_in_nse'])} | {ratio} |")
    out += ["", f"First differences per stock (day, field, {provider}, NSE, {provider} / NSE). A steady ratio far from 1 on days "
            "before a large drop suggests older prices were adjusted.", ""]
    for s, r in results.items():
        for day, field, ours, theirs in r["differences"][:6]:
            ratio = f"{ours / theirs:.3f}" if theirs else "n/a"
            out.append(f"- {s} {day} {field}: {ours:g} / {theirs:g} / {ratio}")
        if r["days_missing"]:
            out.append(f"- {s} days missing (first 10): {', '.join(map(str, r['days_missing'][:10]))}")
        if len({i for _, i in nse[s]["isins"]}) > 1:
            out.append(f"- {s}: the ISIN changed in the NSE files during this period. Only the newest ISIN was requested.")
    out += ["", "## Can a 1-minute candle show what happened first?", "",
            "Paper's entry (break of the first 5 minutes) and stop (10% of 14-day daily movement). No volume filter, "
            "no profit calculation. 'Order unknown' means the entry candle also reached the stop level and we cannot tell "
            "whether that happened before or after entry.", "",
            "| Stock | Days measured | Days skipped | Entries | Order unknown | Share of entries |", "|---|---|---|---|---|---|"]
    for s, o in orders.items():
        share = f"{100 * o['order_unknown'] / o['entries']:.1f}%" if o["entries"] else "no entries"
        out.append(f"| {s} | {o['days_measured']} | {o['days_skipped']} | {o['entries']} | {o['order_unknown']} | {share} |")
    estimate = "unknown" if not total else f"about {size / total * 90_000_000 / 1e9:.1f} GB"
    out += ["", "## Size", f"Saved compressed replies: {size / 1e6:.2f} MB for {total} candles. "
            f"For about 90 million candles this suggests {estimate} (a rough estimate).", "",
            "## Not checked", "Delisted stocks, older years, other stocks, corporate-action records and live prices."]
    return "\n".join(out) + "\n"


def newest_run(folder: Path) -> Path:
    runs = sorted(folder.glob("run_*"))
    if not runs:
        raise SourceError("no saved sample yet: run with --download")
    return runs[-1]


def show_plan(plan: dict, nse: dict):
    months = upstox.month_ranges(plan["first_day"], plan["last_day"])
    print(f"Plan: {plan['candle_minutes']}-minute candles, {plan['first_day']} to {plan['last_day']}")
    for symbol in plan["stocks"]:
        isins = sorted({i for _, i in nse[symbol]["isins"]})
        print(f"  {symbol}: {nse[symbol]['isins'][-1][1]}" + ("   (ISIN changed in this period)" if len(isins) > 1 else ""))
    print(f"{len(plan['stocks']) * len(months)} requests to {upstox.HISTORY_ADDRESS}")
    print("Nothing was connected. Add --download when you are ready.")


def can_type_hidden() -> bool:
    """True only with a real keyboard window. On Windows the empty input device also claims to be a terminal."""
    if not sys.stdin.isatty():
        return False
    if sys.platform != "win32":
        return True
    import ctypes
    import msvcrt
    from ctypes import wintypes
    try:
        handle = wintypes.HANDLE(msvcrt.get_osfhandle(sys.stdin.fileno()))
    except (OSError, ValueError):
        return False
    return bool(ctypes.windll.kernel32.GetConsoleMode(handle, ctypes.byref(wintypes.DWORD())))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Download and check a small 1-minute sample.")
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--download", action="store_true")
    choice.add_argument("--check", action="store_true")
    options = parser.parse_args(argv)
    try:
        plan = load_plan(ROOT / "config" / "sample_download.toml")
        nse = load_nse(NSE_FOLDER, plan)
        if not (options.download or options.check):
            show_plan(plan, nse)
            return 0
        if options.download:
            if not can_type_hidden():
                raise SourceError("run this yourself in your own PowerShell window, so the token stays hidden")
            token = upstox.AccessToken(getpass.getpass("Paste your Upstox Analytics Token (it stays hidden), then press Enter: "))
            run = download(plan, nse, token, SAMPLE_FOLDER)
        else:
            run = newest_run(SAMPLE_FOLDER)
        text = build_report(plan, nse, run)
        REPORT.write_text(text, encoding="utf-8", newline="\n")
        print(text)
        print(f"Report saved: {REPORT}")
        return 0
    except SourceError as error:
        print(f"STOPPED: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
