"""
download_kotak_sample.py

WHAT IT DOES : Downloads a small 1-minute price sample from Kotak, checks how far back the history goes,
               saves the sample unchanged, checks it against the NSE daily files and writes
               docs/SAMPLE_DATA_REPORT.md.
WHY NEEDED   : Shows whether the data is usable before any large download or strategy test.
CHANGE IT    : when you want other stocks or dates (config/sample_download.toml) or other history check dates.
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT (stage 3), tested with made-up replies; the owner's sample run on 29 Nov 2026
               completed. A full-history download is NOT built.
RUN          : python -I tools/download_kotak_sample.py              shows the plan, connects to nothing
               python -I tools/download_kotak_sample.py --download   asks for your consumer key (hidden)
               python -I tools/download_kotak_sample.py --check      checks the newest saved sample again

Run --download yourself in your own PowerShell window. Never paste the key into a chat or a file.
Read the permission note it shows first (docs/STAGE_1_FINDINGS.md, section 4c).
"""
import argparse
import getpass
import gzip
import hashlib
import json
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

import download_sample as shared                                         # noqa: E402
from abhi_trader.shared.clock import INDIA                               # noqa: E402
from abhi_trader.sources import kotak_history as kotak                   # noqa: E402
from abhi_trader.sources.market_history import SourceError               # noqa: E402

PAUSE_SECONDS = 1.2                      # under one request a second, as the earlier tool did
SAMPLE_FOLDER = ROOT / "data" / "kotak_sample"
RUN_RECORD = ROOT / "runtime" / "kotak_download_record.txt"   # what happened on each --download, never the key
DEPTH_STOCK = "RELIANCE"
DEPTH_STARTS = [date(2022, 1, 3), date(2022, 7, 4), date(2023, 7, 3), date(2024, 7, 1), date(2025, 7, 1)]
PERMISSION_NOTE = """
PLEASE READ FIRST
Kotak's Trade API Disclaimer says that unless Kotak or the law expressly permits it, you shall not
"build databases, or otherwise create permanent copies of such content". This tool saves price history.
Whether that wording covers this private use is unclear. Asking Kotak in writing first is recommended
(docs/STAGE_1_FINDINGS.md, section 4c). Continuing is your decision.
"""


def note(text: str, key=None):
    """Adds one line to the run record. Only fixed words and the tool's own messages are written."""
    if key is not None:
        text = key.hide_in(text)
    try:
        RUN_RECORD.parent.mkdir(parents=True, exist_ok=True)
        with open(RUN_RECORD, "a", encoding="utf-8") as handle:
            handle.write(f"{datetime.now(INDIA):%Y-%m-%d %H:%M:%S}  {' '.join(text.split())[:400]}\n")
    except OSError:
        pass                                           # a record that cannot be written must not stop the tool


def check_inside(loaded, first: date, last: date):
    if any(not first <= c.time.date() <= last for c in loaded.rows):
        raise SourceError(f"Kotak returned candles outside {first} to {last}: stopping")


def download(plan: dict, nse: dict, key, folder: Path, *, send=kotak.send_over_https, wait=time.sleep, say=print) -> Path:
    """Saves every history reply exactly as received. Never writes into an old run."""
    def ask(url):
        body = kotak.request_with_key(key, url, send=send, wait=wait)
        wait(PAUSE_SECONDS)
        return body

    address = kotak.nse_share_file_address(ask(kotak.FILE_LIST_ADDRESS))
    instrument_file = kotak.download_instrument_file(address, send=send, wait=wait)      # sent without the key
    wanted = {s: nse[s]["isins"][-1][1] for s in plan["stocks"]}
    numbers = kotak.find_instrument_numbers(instrument_file, wanted)
    say(f"Found all {len(numbers)} stocks in Kotak's instrument list.")

    run = folder / datetime.now(INDIA).strftime("run_%Y%m%d_%H%M%S_%f")
    run.mkdir(parents=True, exist_ok=False)
    record = {"provider": "Kotak", "candle_minutes": plan["candle_minutes"], "complete": False,
              "instrument_file": address, "instrument_numbers": numbers, "requests": [], "history_depth": []}

    def save_record():
        (run / "download_record.json").write_text(json.dumps(record, indent=1), encoding="utf-8")

    save_record()
    for symbol in plan["stocks"]:
        for first, last in kotak.date_ranges(plan["first_day"], plan["last_day"]):
            url = kotak.history_url(numbers[symbol], plan["candle_minutes"], first, last)
            body = ask(url)
            loaded = kotak.read_reply(body)                     # stops here if the format is not as documented
            check_inside(loaded, first, last)
            name = f"{symbol}_{first.isoformat()}.json.gz"
            (run / name).write_bytes(gzip.compress(body))
            record["requests"].append({"symbol": symbol, "isin": wanted[symbol], "from": str(first), "to": str(last),
                                       "address": url, "received_at": datetime.now(INDIA).isoformat(),
                                       "file": name, "sha256_of_reply": hashlib.sha256(body).hexdigest(),
                                       "candles": len(loaded.rows), "unreadable": len(loaded.unreadable)})
            save_record()
            say(f"{symbol} {first} to {last}: {len(loaded.rows)} candles")
    record["complete"] = True
    save_record()
    return run


def check_depth(plan: dict, run: Path, key, *, send=kotak.send_over_https, wait=time.sleep, say=print):
    """Asks for 30 days at a few older dates. Only the counts are kept, not the prices.
    A failure here is written down and does not spoil the sample."""
    record = json.loads((run / "download_record.json").read_text(encoding="utf-8"))
    number = record["instrument_numbers"].get(DEPTH_STOCK)
    if number is None:
        return
    for start in DEPTH_STARTS:
        end = start + timedelta(days=kotak.DAYS_PER_REQUEST - 1)
        entry = {"from": str(start), "to": str(end), "candles": None, "days": None, "first": None, "problem": None}
        try:
            body = kotak.request_with_key(key, kotak.history_url(number, plan["candle_minutes"], start, end),
                                          send=send, wait=wait)
            loaded = kotak.read_reply(body)
            check_inside(loaded, start, end)
            entry.update(candles=len(loaded.rows), days=len({c.time.date() for c in loaded.rows}),
                         first=str(loaded.rows[0].time.date()) if loaded.rows else None)
        except kotak.TokenRejected:
            raise
        except SourceError as error:
            entry["problem"] = key.hide_in(str(error))[:200].replace("\n", " ").replace("|", "/")
        record["history_depth"].append(entry)
        (run / "download_record.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
        say(f"History check {start}: {entry['candles'] if entry['problem'] is None else 'problem'}")
        wait(PAUSE_SECONDS)


def build_report(plan: dict, nse: dict, run: Path) -> str:
    text = shared.build_report(plan, nse, run, read=kotak.read_reply, provider="Kotak",
                               tool_name="tools/download_kotak_sample.py")
    record = json.loads((run / "download_record.json").read_text(encoding="utf-8"))
    lines = ["", f"## How far back does Kotak's history go? ({DEPTH_STOCK}, 30 days from each date)", "",
             "| Asked from | Days with data | Candles | First day received | Problem |", "|---|---|---|---|---|"]
    for e in record.get("history_depth", []):
        shown = ["unknown" if e[k] is None else e[k] for k in ("days", "candles")]
        lines.append(f"| {e['from']} | {shown[0]} | {shown[1]} | {e['first'] or '-'} | {e['problem'] or '-'} |")
    if not record.get("history_depth"):
        lines.append("| not checked | - | - | - | - |")
    lines += ["", "This checks one stock at a few dates. It does not show that every day or stock is available."]
    return text + "\n".join(lines) + "\n"


def show_plan(plan: dict, nse: dict):
    parts = kotak.date_ranges(plan["first_day"], plan["last_day"])
    print(f"Plan: {plan['candle_minutes']}-minute candles from Kotak, {plan['first_day']} to {plan['last_day']}")
    print("  Stocks:", ", ".join(plan["stocks"]))
    print(f"  {len(plan['stocks']) * len(parts)} sample requests, {len(DEPTH_STARTS)} history-depth checks, "
          "1 instrument file list and 1 instrument file")
    print(f"  Price history address: {kotak.HISTORY_ADDRESS}")
    print("Nothing was connected. Add --download when you are ready.")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Download and check a small 1-minute sample from Kotak.")
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--download", action="store_true")
    choice.add_argument("--check", action="store_true")
    options = parser.parse_args(argv)
    key = None

    def say(text):
        print(text)
        if options.download:
            note(text, key)

    try:
        if options.download:
            note("download started")
        plan = shared.load_plan(ROOT / "config" / "sample_download.toml")
        nse = shared.load_nse(shared.NSE_FOLDER, plan)
        if not (options.download or options.check):
            show_plan(plan, nse)
            return 0
        if options.download:
            if not shared.can_type_hidden():
                raise SourceError("run this yourself in your own PowerShell window, so the key stays hidden")
            print(PERMISSION_NOTE)
            if input("STEP 1: type the word yes and press Enter (NOT your key). Press only Enter to stop: ").strip().lower() != "yes":
                say("Stopped: the answer was not yes. Nothing was connected.")
                return 0
            note("answered YES; waiting for the key")
            key = kotak.ConsumerKey(getpass.getpass("STEP 2: now paste your Kotak consumer key (it stays hidden), then press Enter: "))
            note("a key was entered; connecting to Kotak")
            run = download(plan, nse, key, SAMPLE_FOLDER, say=say)
            try:
                check_depth(plan, run, key, say=say)
            except SourceError as error:
                say(f"History check stopped: {error}")
        else:
            run = shared.newest_run(SAMPLE_FOLDER)
        text = build_report(plan, nse, run)
        shared.REPORT.write_text(text, encoding="utf-8", newline="\n")
        print(text)
        say(f"Report saved: {shared.REPORT}")
        return 0
    except SourceError as error:
        say(f"STOPPED: {error}")
        return 1
    except BaseException as error:                    # includes closing with Ctrl+C
        if options.download:
            note(f"ended unexpectedly: {type(error).__name__}")      # the type only: a message could carry details
        raise


if __name__ == "__main__":
    sys.exit(main())
