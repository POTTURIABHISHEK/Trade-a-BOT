"""
check_kotak_older_history.py

WHAT IT DOES : Asks Kotak whether it has 1-minute prices from before 2022, for three shares at a few dates, and
               writes docs/OLDER_HISTORY_CHECK.md with counts only.
WHY NEEDED   : The owner wants strategies tested on more years. First we must know whether the data exists.
CHANGE IT    : when you want to ask about other dates.
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT, tested with made-up replies. NOT yet run on Kotak.
RUN          : python -I tools/check_kotak_older_history.py            shows the plan, connects to nothing
               python -I tools/check_kotak_older_history.py --check    asks for your consumer key (hidden)

It saves NO prices and places no orders. Type the key only in your own window, never into a chat or a file.
"""
import argparse
import getpass
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import download_kotak_sample as sample                                   # noqa: E402
import download_sample as shared                                         # noqa: E402
from abhi_trader.shared.clock import INDIA                               # noqa: E402
from abhi_trader.sources import kotak_history as kotak                   # noqa: E402
from abhi_trader.sources.market_history import SourceError               # noqa: E402

STOCKS = 3
CONTROL = date(2022, 1, 3)               # known to work: if this fails, the older answers prove nothing
STARTS = [date(2018, 1, 1), date(2019, 1, 1), date(2020, 1, 1), date(2020, 7, 1), date(2021, 1, 4),
          date(2021, 7, 1), CONTROL]
REPORT = ROOT / "docs" / "OLDER_HISTORY_CHECK.md"


def ask_all(numbers: dict, minutes: int, key, *, send=kotak.send_over_https, wait=sample.time.sleep, say=print) -> list:
    """[{symbol, from, days, candles, problem}]. Only counts are kept."""
    found = []
    for symbol, number in numbers.items():
        for start in STARTS:
            end = start + timedelta(days=kotak.DAYS_PER_REQUEST - 1)
            entry = {"symbol": symbol, "from": start, "days": None, "candles": None, "problem": None}
            try:
                body = kotak.request_with_key(key, kotak.history_url(number, minutes, start, end), send=send, wait=wait)
                loaded = kotak.read_reply(body)
                sample.check_inside(loaded, start, end)
                entry.update(candles=len(loaded.rows), days=len({c.time.date() for c in loaded.rows}))
            except kotak.TokenRejected:
                raise
            except SourceError as error:
                entry["problem"] = key.hide_in(str(error))[:160].replace("\n", " ").replace("|", "/")
            found.append(entry)
            say(f"{symbol} from {start}: {entry['days'] if entry['problem'] is None else 'problem'} days with data")
            wait(sample.PAUSE_SECONDS)
    return found


def build_report(found: list, when: datetime) -> str:
    control = [e for e in found if e["from"] == CONTROL]
    proven = bool(control) and all(e["days"] for e in control)
    older = [e for e in found if e["from"] < CONTROL and e["days"]]
    if not proven:
        verdict = "**Not proven:** the 2022 control request did not return data for every share."
    elif older:
        verdict = (f"**Some older data came back**, earliest request answered: {min(e['from'] for e in older)}. "
                   "This does not show it is complete or correct.")
    else:
        verdict = "**No data came back for the dates before 2022.**"
    out = ["# Older Kotak history: check", "",
           f"Run {when:%d %b %Y %H:%M}. 30 days asked from each date. No prices were saved.", "", verdict, "",
           "| Share | Asked from | Days with data | Candles | Problem |", "|---|---|---|---|---|"]
    out += [f"| {e['symbol']} | {e['from']} | {'-' if e['days'] is None else e['days']} | "
            f"{'-' if e['candles'] is None else e['candles']} | {e['problem'] or '-'} |" for e in found]
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Ask Kotak whether it has 1-minute prices from before 2022.")
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args(argv)
    try:
        plan = shared.load_plan(ROOT / "config" / "sample_download.toml")
        chosen = list(plan["stocks"])[:STOCKS]
        if not options.check:
            print(f"Plan: ask Kotak about {', '.join(chosen)} from {len(STARTS)} dates each "
                  f"({len(chosen) * len(STARTS)} small requests, plus the instrument list). No prices are saved.")
            print("Nothing was connected. Add --check when you are ready.")
            return 0
        if not shared.can_type_hidden():
            raise SourceError("run this yourself in your own window, so the key stays hidden")
        nse = shared.load_nse(shared.NSE_FOLDER, plan)
        print(sample.PERMISSION_NOTE)
        if input("STEP 1: type the word yes and press Enter (NOT your key). Press only Enter to stop: ").strip().lower() != "yes":
            print("Stopped. Nothing was connected.")
            return 0
        key = kotak.ConsumerKey(getpass.getpass("STEP 2: now paste your Kotak consumer key (it stays hidden), then press Enter: "))
        address = kotak.nse_share_file_address(kotak.request_with_key(key, kotak.FILE_LIST_ADDRESS))
        instrument_file = kotak.download_instrument_file(address)                       # sent without the key
        numbers = kotak.find_instrument_numbers(instrument_file, {s: nse[s]["isins"][-1][1] for s in chosen})
        text = build_report(ask_all(numbers, plan["candle_minutes"], key), datetime.now(INDIA))
        REPORT.write_text(text, encoding="utf-8", newline="\n")
        print(text)
        print(f"Report saved: {REPORT}")
        return 0
    except SourceError as error:
        print(f"STOPPED: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
