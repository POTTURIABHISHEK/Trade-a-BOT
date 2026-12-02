"""
load_history.py

WHAT IT DOES : Reads the saved full download month by month and turns it into test days.
WHY NEEDED   : About three years of 1-minute data for hundreds of stocks does not fit in memory at once.
CHANGE IT    : when the saved download layout or the rule for a normal session changes.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT (stage 5), tested with made-up downloads. No strategy test has run on the real download.

MEMORY: one block holds millions of candles. They wait here as plain numbers, and only the day being worked on
is turned back into candles. Holding them all as candles filled an 8 GB PC (seen on 29 Nov 2026).

NORMAL SESSION: a day counts only when at least half of that day's chosen stocks (those Kotak has) show every
opening candle. Other days, such as short special sessions, are not traded and do not count in the 14-day
volume average. A provider outage would also be left out this way, so every such day is listed in the report.
"""
import gzip
import hashlib
import json
from array import array
from pathlib import Path

from abhi_trader.data_quality.clean_minute_day import clean_day, undo_late_stamps
from abhi_trader.sources import kotak_history as kotak
from abhi_trader.sources.market_history import Candle, SourceError
from prepare_test_days import choose_universe, opening_volume, prepare_day

NORMAL_SHARE = 0.5


def read_header(folder: Path) -> dict:
    try:
        return json.loads((folder / "download_plan.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SourceError(f"no full download in {folder}") from None


def read_manifest(folder: Path) -> dict:
    """{"SYMBOL|first day": entry}. A line cut off by an interruption is ignored and asked for again."""
    done = {}
    path = folder / "downloaded.jsonl"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                entry = json.loads(line)
                done[f"{entry['symbol']}|{entry['from']}"] = entry
            except (json.JSONDecodeError, KeyError, TypeError):
                continue
    return done


def data_fingerprint(done: dict) -> str:
    text = "".join(f"{key}:{done[key]['sha256']};" for key in sorted(done))
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def pack(packed: dict, symbol: str, candles: list, shared_times: dict):
    """Adds candles to {symbol: (times, numbers)}. The same minute is stored once for all stocks."""
    times, numbers = packed.setdefault(symbol, ([], array("d")))
    for candle in candles:
        times.append(shared_times.setdefault(candle.time, candle.time))
        numbers.extend(candle[1:])


def unpack(packed: dict) -> dict:
    """One packed day back to {symbol: raw candles}, in the order they were saved."""
    return {symbol: [Candle(moment, *numbers[at * 5:at * 5 + 5]) for at, moment in enumerate(times)]
            for symbol, (times, numbers) in packed.items()}


def read_window(folder: Path, entries: list) -> dict:
    """{day: packed stocks} for one block of dates (see unpack). A changed or missing file stops the test."""
    days, shared_times = {}, {}
    for entry in entries:
        path = folder / entry["file"]
        try:
            body = gzip.decompress(path.read_bytes())
        except (OSError, EOFError):
            raise SourceError(f"{entry['file']} is missing or damaged") from None
        if hashlib.sha256(body).hexdigest() != entry["sha256"]:
            raise SourceError(f"{entry['file']} has changed since it was downloaded")
        loaded = kotak.read_reply(body)
        if loaded.unreadable:
            days.setdefault("unreadable", {})[entry["symbol"]] = len(loaded.unreadable)
        by_day = {}
        for candle in loaded.rows:
            by_day.setdefault(candle.time.date(), []).append(candle)
        for day, candles in by_day.items():
            pack(days.setdefault(day, {}), entry["symbol"], candles, shared_times)
    return days


def minute_days(folder: Path, done: dict, counts: dict):
    """Yields (block start, block end, {day: packed stocks}) in date order."""
    blocks = {}
    for entry in done.values():
        blocks.setdefault((entry["from"], entry["to"]), []).append(entry)
    for (first, last), entries in sorted(blocks.items()):
        days = read_window(folder, sorted(entries, key=lambda e: e["symbol"]))
        for number in days.pop("unreadable", {}).values():
            counts["candles that could not be read"] = counts.get("candles that could not be read", 0) + number
        yield first, last, days
        del days                                      # free this block before the next one is read


def test_days(blocks, history, available: set, first_day, last_day, settings, report: dict):
    """Yields (day, stock days) for every normal session in the test period.
    `blocks` comes from minute_days; `available` are the symbols Kotak has; `report` is filled in."""
    counts = report.setdefault("changes", {})
    skipped = report.setdefault("skipped", {})
    for name in ("not_normal_days", "moved_back_days"):
        report.setdefault(name, [])
    report.setdefault("sessions_tested", 0)
    report.setdefault("universe_stock_days", 0)
    report.setdefault("usable_stock_days", 0)
    volume_sessions, volumes = [], {}
    minutes = settings.signal.opening_minutes
    for block_first, block_last, days in blocks:
        for day in [d for d in history.sessions if block_first <= d.isoformat() <= block_last and d <= last_day]:
            chosen = choose_universe(history, day, settings.stocks.universe_size, settings.stocks.universe_lookback_days)
            # must come before every other rule; pop frees the day once it has been used
            raw, moved = undo_late_stamps(unpack(days.pop(day, {})))
            if moved:
                report["moved_back_days"].append(day.isoformat())
            ready_candles = {}
            for symbol, candles in raw.items():
                cleaned = clean_day(candles, counts)
                if cleaned:
                    ready_candles[symbol] = cleaned
            todays = {s: opening_volume(c, minutes) for s, c in ready_candles.items()}
            known = [s for s in chosen if s in available]
            complete = sum(todays.get(s) is not None for s in known)
            if not known or complete < NORMAL_SHARE * len(known):
                report["not_normal_days"].append(day.isoformat())
                continue
            if day >= first_day:
                stocks, why = prepare_day(day, history, chosen, volume_sessions, ready_candles, volumes, settings)
                for reason, number in why.items():
                    skipped[reason] = skipped.get(reason, 0) + number
                report["sessions_tested"] += 1
                report["universe_stock_days"] += len(chosen)
                report["usable_stock_days"] += len(stocks)
                yield day, stocks
            # today's figures become "earlier days" only after today has been used
            volume_sessions.append(day)
            for symbol, volume in todays.items():
                if volume is not None:
                    volumes.setdefault(symbol, {})[day] = volume
