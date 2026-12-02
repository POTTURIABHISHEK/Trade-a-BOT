"""
download_kotak_history.py

WHAT IT DOES : Downloads the 1-minute history one test period needs from Kotak, a piece at a time, and can
               carry on after being stopped. It can also check January 2022 with one history request.
WHY NEEDED   : The approved strategy test needs about three years of prices for every stock that was among
               the busiest on any day.
CHANGE IT    : when you want to change how the download pauses, resumes or stops.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT (stage 5), tested with made-up replies only. Neither action has been run against Kotak.
RUN          : python -I tools/download_kotak_history.py                  shows the plan, connects to nothing
               python -I tools/download_kotak_history.py --january-check  checks January 2022 (one history request)
               python -I tools/download_kotak_history.py --download       the 2022-2024 download
               add --period final only after the first period has passed the test

Run it yourself in your own PowerShell window. Never paste the key into a chat or a file.
"""
import argparse
import collections
import getpass
import gzip
import hashlib
import json
import os
import shutil
import sys
import time
from bisect import bisect_left, bisect_right
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "backtesting"), str(ROOT / "tools")]

import download_kotak_sample as sample_tool                              # noqa: E402
import load_history                                                      # noqa: E402
import prepare_test_days                                                 # noqa: E402
import run_orb_test                                                      # noqa: E402
import test_record                                                       # noqa: E402
from test_settings import load_test_settings                             # noqa: E402
from abhi_trader.data_quality.clean_minute_day import FIRST_MINUTE, LAST_MINUTE      # noqa: E402
from abhi_trader.shared.clock import INDIA                               # noqa: E402
from abhi_trader.sources import kotak_history as kotak                   # noqa: E402
from abhi_trader.sources.market_history import SourceError               # noqa: E402

EARLIER_SESSIONS = 25          # sessions before each test day that are also downloaded (14 are used)
FINAL_WARM_UP_DAYS = 60        # the final period needs earlier prices for its first 14-day average
STOP_AFTER_FAILURES = 5        # in a row: the connection or the service is probably the problem
GIVE_UP_RUNS = 2               # a piece that failed in this many working runs is reported as unavailable
MOST_UNAVAILABLE_SHARE = 0.02  # more than this and the download is not called complete
KEEP_FREE_BYTES = 2_000_000_000
SECONDS_PER_REQUEST = 2.4      # measured roughly on the sample of 29 Nov 2026
JANUARY = (date(2022, 1, 3), date(2022, 2, 1))     # the same dates that gave 377 candles a day


def what_is_needed(history, settings, first: date, last: date, grid_first: date) -> list:
    """[(symbol, from, to)] : only the date blocks in which a stock is on the list, or shortly before."""
    needed_days = {}
    for index, day in enumerate(history.sessions):
        if not first <= day <= last:
            continue
        chosen = prepare_test_days.choose_universe(history, day, settings.stocks.universe_size,
                                                   settings.stocks.universe_lookback_days)
        for symbol in chosen:
            needed_days.setdefault(symbol, set()).update(history.sessions[max(0, index - EARLIER_SESSIONS):index + 1])
    pieces = []
    blocks = kotak.date_ranges(grid_first, last)
    for symbol, days in needed_days.items():
        ordered = sorted(days)
        pieces += [(symbol, a, b) for a, b in blocks if bisect_left(ordered, a) < bisect_right(ordered, b)]
    return sorted(pieces, key=lambda p: (p[1], p[0]))


def make_plan(places, settings, period: str):
    first, last = run_orb_test.period_dates(settings, period)
    grid_first = first if period == "first" else first - timedelta(days=FINAL_WARM_UP_DAYS)
    history = prepare_test_days.load_nse_history(places.nse, grid_first, last)
    return history, what_is_needed(history, settings, first, last, grid_first), first, last


def _write_whole(path: Path, data: bytes):
    """Written under another name first, so a stop never leaves a half file."""
    temporary = path.with_name(path.name + ".part")
    temporary.write_bytes(data)
    for attempt in range(5):
        try:
            os.replace(temporary, path)
            return
        except PermissionError:              # Windows: something is reading the old file this moment
            if attempt == 4:
                raise
            time.sleep(1)


def _save_header(folder: Path, header: dict):
    _write_whole(folder / "download_plan.json", json.dumps(header, indent=1).encode("utf-8"))


def _fetch_list(key, send, wait):
    address = kotak.nse_share_file_address(kotak.request_with_key(key, kotak.FILE_LIST_ADDRESS, send=send, wait=wait))
    wait(sample_tool.PAUSE_SECONDS)
    return address, kotak.download_instrument_file(address, send=send, wait=wait)


def start_download(folder: Path, history, pieces: list, settings, period: str, first, last, key, *,
                   isins_today: dict, send=kotak.send_over_https, wait=time.sleep, say=print) -> dict:
    """Matches the stocks to Kotak's numbers once and writes down what has to be downloaded."""
    address, instrument_file = _fetch_list(key, send, wait)
    wanted = {symbol: history.isins[symbol] + [i for i in isins_today.get(symbol, []) if i not in history.isins[symbol]]
              for symbol in sorted({p[0] for p in pieces})}
    numbers, missing, renamed = kotak.match_instruments(instrument_file, wanted)
    say(f"{len(numbers)} of {len(wanted)} stocks found in Kotak's list ({len(renamed)} by ISIN only, "
        f"{len(missing)} not found)")
    header = {"provider": "Kotak", "period": period, "test_first": first.isoformat(), "test_last": last.isoformat(),
              "universe": [settings.stocks.universe_size, settings.stocks.universe_lookback_days],
              "instrument_file": address, "numbers": numbers, "not_in_kotak": missing, "matched_by_isin": renamed,
              "needed": [[s, a.isoformat(), b.isoformat()] for s, a, b in pieces if s in numbers],
              "failures": {}, "unavailable": [], "complete": False,
              "started": datetime.now(INDIA).isoformat(timespec="seconds")}
    folder.mkdir(parents=True, exist_ok=True)
    _save_header(folder, header)
    return header


def _one_piece(key, header, symbol, first, last, send, wait):
    url = kotak.history_url(header["numbers"][symbol], 1, date.fromisoformat(first), date.fromisoformat(last))
    body = kotak.request_with_key(key, url, send=send, wait=wait)
    loaded = kotak.read_reply(body)
    sample_tool.check_inside(loaded, date.fromisoformat(first), date.fromisoformat(last))
    return body, loaded


def continue_download(folder: Path, key, *, send=kotak.send_over_https, wait=time.sleep, say=print,
                      free_bytes=lambda path: shutil.disk_usage(path).free) -> dict:
    """Downloads every piece not yet saved. Safe to stop at any moment and run again."""
    header = load_history.read_header(folder)
    done = load_history.read_manifest(folder)
    left = [p for p in header["needed"] if f"{p[0]}|{p[1]}" not in done and f"{p[0]}|{p[1]}" not in header["unavailable"]]
    say(f"{len(header['needed'])} pieces in all, {len(done)} already saved, {len(left)} to go")
    waiting_failures, in_a_row, worked = [], 0, 0

    def count_failures():
        for name in waiting_failures:
            header["failures"][name] = header["failures"].get(name, 0) + 1
        waiting_failures.clear()

    with open(folder / "downloaded.jsonl", "a", encoding="utf-8") as manifest:
        manifest.write("\n")                                    # closes a line cut off by an earlier stop
        for number, (symbol, first, last) in enumerate(left, 1):
            if number % 50 == 1 and free_bytes(folder) < KEEP_FREE_BYTES:
                _save_header(folder, header)
                raise SourceError("less than 2 GB of disk space is free: stopped. Free some space and run again")
            name = f"{symbol}|{first}"
            try:
                body, loaded = _one_piece(key, header, symbol, first, last, send, wait)
            except kotak.TokenRejected:
                _save_header(folder, header)
                raise
            except SourceError as error:
                in_a_row += 1
                waiting_failures.append(name)
                say(f"{symbol} {first}: failed: {key.hide_in(str(error))[:200]}")
                if in_a_row >= STOP_AFTER_FAILURES:
                    _save_header(folder, header)              # these failures are not held against the pieces
                    raise SourceError(f"{in_a_row} requests failed one after another: stopped. Run again later") from None
                wait(sample_tool.PAUSE_SECONDS)
                continue
            target = folder / symbol.replace("&", "_and_")
            target.mkdir(exist_ok=True)
            file = f"{target.name}/{first}.json.gz"
            _write_whole(folder / file, gzip.compress(body))
            entry = {"symbol": symbol, "from": first, "to": last, "file": file, "candles": len(loaded.rows),
                     "sha256": hashlib.sha256(body).hexdigest()}
            manifest.write(json.dumps(entry) + "\n")
            manifest.flush()
            done[name] = entry
            in_a_row, worked = 0, worked + 1
            count_failures()                                  # the service works, so those pieces really failed
            if number % 100 == 0:
                say(f"{number} of {len(left)} done")
                _save_header(folder, header)
            wait(sample_tool.PAUSE_SECONDS)

    if waiting_failures and not worked and done:
        # nothing worked this time: ask again for a piece that worked before, to see whether the service is up
        old = next(iter(done.values()))
        _one_piece(key, header, old["symbol"], old["from"], old["to"], send, wait)
        worked = 1
    if worked:
        count_failures()
    header["unavailable"] = sorted(n for n, times in header["failures"].items() if times >= GIVE_UP_RUNS and n not in done)
    covered = all(f"{s}|{a}" in done or f"{s}|{a}" in header["unavailable"] for s, a, _ in header["needed"])
    few_lost = len(header["unavailable"]) <= MOST_UNAVAILABLE_SHARE * len(header["needed"])
    header["complete"] = bool(header["needed"]) and covered and few_lost
    _save_header(folder, header)
    if header["complete"]:
        say(f"Download complete: {len(done)} pieces saved, {len(header['unavailable'])} unavailable")
    elif not few_lost:
        say(f"NOT complete: too many pieces keep failing ({len(header['unavailable'])}). Ask for this to be checked")
    else:
        say("NOT complete yet: run the same command again")
    return header


def january_report(candles: list) -> str:
    days = collections.defaultdict(list)
    for candle in candles:
        days[candle.time.date()].append(candle)
    outside, same, different = collections.Counter(), 0, 0
    lines = ["# January 2022 check (Kotak 1-minute, RELIANCE)", "",
             f"Dates asked: {JANUARY[0]} to {JANUARY[1]}. It explains why the count was above 375 a day.", "",
             "| Day | Candles | In 9:15-3:29 (different minutes) | Outside those hours | Repeated times |", "|---|---|---|---|---|"]
    for day, bars in sorted(days.items()):
        inside = [c for c in bars if FIRST_MINUTE <= c.time.time() <= LAST_MINUTE and not c.time.second]
        out = [c for c in bars if c not in inside]
        outside.update(c.time.strftime("%H:%M") for c in out)
        seen = {}
        for c in bars:
            if c.time in seen:
                same, different = same + (c == seen[c.time]), different + (c != seen[c.time])
            else:
                seen[c.time] = c
        lines.append(f"| {day} | {len(bars)} | {len({c.time for c in inside})} | {len(out)} | {len(bars) - len(seen)} |")
    lines += ["", "Times seen outside normal hours (time: how often): "
              + (", ".join(f"{t}: {n}" for t, n in outside.most_common(12)) or "none"),
              f"Repeated times with identical values: {same}. With different values: {different}."]
    return "\n".join(lines) + "\n"


def january_check(folder: Path, nse_isins: dict, key, *, send=kotak.send_over_https, wait=time.sleep) -> str:
    _, instrument_file = _fetch_list(key, send, wait)
    number = kotak.find_instrument_numbers(instrument_file, {"RELIANCE": nse_isins["RELIANCE"][-1]})["RELIANCE"]
    wait(sample_tool.PAUSE_SECONDS)
    body, loaded = _one_piece(key, {"numbers": {"RELIANCE": number}}, "RELIANCE",
                              JANUARY[0].isoformat(), JANUARY[1].isoformat(), send, wait)
    folder.mkdir(parents=True, exist_ok=True)
    _write_whole(folder / "RELIANCE.json.gz", gzip.compress(body))
    return january_report(loaded.rows)


def ask_for_key(say):
    if not sample_tool.shared.can_type_hidden():
        raise SourceError("run this yourself in your own PowerShell window, so the key stays hidden")
    print(sample_tool.PERMISSION_NOTE)
    if input("STEP 1: type the word yes and press Enter (NOT your key). Press only Enter to stop: ").strip().lower() != "yes":
        say("Stopped: the answer was not yes. Nothing was connected.")
        return None
    sample_tool.note("answered yes; waiting for the key")
    return kotak.ConsumerKey(getpass.getpass("STEP 2: now paste your Kotak consumer key (it stays hidden), then press Enter: "))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Download the history the strategy test needs.")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--january-check", action="store_true")
    action.add_argument("--download", action="store_true")
    parser.add_argument("--period", choices=["first", "final"], default="first")
    options = parser.parse_args(argv)
    connecting = options.download or options.january_check
    places, key = run_orb_test.Places(), None

    def say(text):
        print(text, flush=True)
        if connecting:
            sample_tool.note(text, key)

    try:
        settings = load_test_settings(places.settings)
        folder = places.history / f"{options.period}_period"
        if options.january_check:
            sample_tool.note("January 2022 check started")
            isins = prepare_test_days.newest_isins(places.nse, 5)
            key = ask_for_key(say)
            if key is None:
                return 0
            text = january_check(places.history / "january_check", isins, key)
            (places.docs / "JANUARY_2022_CHECK.md").write_text(text, encoding="utf-8", newline="\n")
            print(text)
            say("January check saved: docs/JANUARY_2022_CHECK.md")
            return 0

        if options.period == "final":
            record = test_record.Record(places.results / "orb_record.jsonl")
            test_record.require_final_allowed(record, settings.fingerprint(), test_record.code_fingerprint())
        started = (folder / "download_plan.json").exists()
        history = pieces = first = last = None
        if not started:
            print("Working out what to download from the NSE daily files (about a minute) ...", flush=True)
            history, pieces, first, last = make_plan(places, settings, options.period)
            hours = len(pieces) * SECONDS_PER_REQUEST / 3600
            print(f"Period {first} to {last}: {len({p[0] for p in pieces})} stocks, about {len(pieces):,} requests, "
                  f"roughly {hours:.0f} hours. It can be stopped and run again.")
        else:
            header = load_history.read_header(folder)
            saved = len(load_history.read_manifest(folder))
            print(f"A download exists: {saved:,} of {len(header['needed']):,} pieces saved; complete: {header['complete']}")
        print(f"Free disk space: {shutil.disk_usage(ROOT).free / 1e9:.0f} GB")
        if not options.download:
            print("Nothing was connected. Add --download when you are ready.")
            return 0
        sample_tool.note(f"full download started ({options.period} period)")
        key = ask_for_key(say)
        if key is None:
            return 0
        if not started:
            start_download(folder, history, pieces, settings, options.period, first, last, key,
                           isins_today=prepare_test_days.newest_isins(places.nse), say=say)
        continue_download(folder, key, say=say)
        return 0
    except KeyboardInterrupt:
        say("Stopped by you. Run the same command again to carry on.")
        return 1
    except (SourceError, test_record.NotAllowed) as error:
        say(f"STOPPED: {error}")
        return 1
    except Exception as error:
        if connecting:
            sample_tool.note(f"ended unexpectedly: {type(error).__name__}")
        raise


if __name__ == "__main__":
    sys.exit(main())
