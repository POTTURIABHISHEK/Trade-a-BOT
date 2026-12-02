"""
check_kotak_fno_data.py

WHAT IT DOES : Finds out which F&O price data Kotak really gives: 1-minute prices of expired option contracts,
               1-minute prices of a current contract, and live buy and sell prices. Writes
               docs/FNO_DATA_CHECK_REPORT.md.
WHY NEEDED   : A proper F&O test needs this data, and Kotak's published pages do not say what is available.
CHANGE IT    : when you want other check dates, or Kotak changes a request or reply.
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT, tested with made-up replies. NOT yet run on Kotak.
RUN          : python -I research_fno/check_kotak_fno_data.py             shows the plan, connects to nothing
               python -I research_fno/check_kotak_fno_data.py --nse-only  public NSE files only, no key
               python -I research_fno/check_kotak_fno_data.py --check     asks for your consumer key (hidden)

It sends only GET requests for price history and quotes. It has no login and no order code. The key stays in
memory: it is never saved, printed or put in an error message. Run --check yourself in your own window.
Owner's report, 30 Nov 2026: Kotak customer care allows the data for personal use only (STAGE_1_FINDINGS.md 4c).
"""
import argparse
import csv
import getpass
import gzip
import io
import json
import re
import sys
import time
import zipfile
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import download_sample as shared                                           # noqa: E402
from abhi_trader.shared.clock import INDIA                                 # noqa: E402
from abhi_trader.sources import kotak_history as kotak                     # noqa: E402
from abhi_trader.sources.market_history import SourceError                 # noqa: E402

QUOTES_ADDRESS = "https://mis.kotaksecurities.com/script-details/1.0/quotes/neosymbol/"
NSE_FILE = "https://nsearchives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_{day:%Y%m%d}_F_0000.csv.zip"
NSE_HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; history-check/1)", "Accept": "*/*"}
# Expired samples are taken from 2024 so that 2025 and 2026 stay unused for testing. NSE's files carry a contract
# number only in the newer layout (from July 2024), so older contracts cannot be checked this way.
EXPIRED_DAYS = (date(2024, 8, 5), date(2024, 12, 2))
STOCK_EXAMPLE = "RELIANCE"
PAUSE_SECONDS = 1.2
SAVE_FOLDER = ROOT / "data" / "fno_sample"
REPORT = ROOT / "docs" / "FNO_DATA_CHECK_REPORT.md"
NOTE = """
PLEASE READ FIRST
This asks Kotak for a few F&O prices and one live quote, and saves the replies on this computer.
You reported that Kotak customer care allows the data for PERSONAL USE ONLY. Do not share or sell it.
No order can be sent: the tool has no order code.
"""


# ---------------- NSE's public daily file ----------------

def read_nse_file(raw: bytes) -> list:
    try:
        archive = zipfile.ZipFile(io.BytesIO(raw))
        text = archive.read(archive.namelist()[0]).decode("utf-8-sig")
    except (zipfile.BadZipFile, IndexError, UnicodeDecodeError):
        raise SourceError("the NSE file cannot be opened") from None
    rows = list(csv.DictReader(io.StringIO(text)))
    needed = {"FinInstrmTp", "FinInstrmId", "TckrSymb", "XpryDt", "StrkPric", "OptnTp", "OpnPric", "HghPric",
              "LwPric", "ClsPric", "UndrlygPric", "TtlTradgVol"}
    if not rows or not needed <= set(rows[0]):
        raise SourceError("the NSE file does not have the expected columns")
    return rows


def pick_contracts(rows: list, day: date) -> list:
    """The nearest-expiry option closest to the share or index price that traded: NIFTY call and put, one stock call."""
    chosen = []
    for kind, symbol, option in (("IDO", "NIFTY", "CE"), ("IDO", "NIFTY", "PE"), ("STO", STOCK_EXAMPLE, "CE")):
        usable = [r for r in rows if r["FinInstrmTp"] == kind and r["TckrSymb"] == symbol and r["OptnTp"] == option
                  and date.fromisoformat(r["XpryDt"]) > day and float(r["TtlTradgVol"] or 0) > 0
                  and float(r["UndrlygPric"] or 0) > 0]
        if not usable:
            continue
        expiry = min(r["XpryDt"] for r in usable)
        best = min((r for r in usable if r["XpryDt"] == expiry),
                   key=lambda r: (abs(float(r["StrkPric"]) - float(r["UndrlygPric"])), -float(r["TtlTradgVol"])))
        chosen.append({"name": f"{symbol} {expiry} {float(best['StrkPric']):g} {option}", "number": best["FinInstrmId"],
                       "day": day.isoformat(), "expiry": expiry, "nse_open": float(best["OpnPric"]),
                       "nse_high": float(best["HghPric"]), "nse_low": float(best["LwPric"]),
                       "nse_volume": float(best["TtlTradgVol"]), "lot": best.get("NewBrdLotQty", "")})
    return chosen


def fetch_nse(day: date, send) -> list | None:
    """None when NSE has no file for that day (for example a holiday)."""
    try:
        status, body = send(NSE_FILE.format(day=day), dict(NSE_HEADERS), 60)        # sent WITHOUT any key
    except Exception as error:
        raise SourceError(f"could not reach NSE ({type(error).__name__})") from None
    if status == 404:
        return None
    if status != 200:
        raise SourceError(f"NSE replied {status} for {day}")
    return read_nse_file(body)


def nse_choices(today: date, send, say) -> tuple:
    """(expired contracts, contracts still running)."""
    expired = []
    for day in EXPIRED_DAYS:
        rows = fetch_nse(day, send)
        if rows is None:
            say(f"NSE has no file for {day}")
            continue
        expired += pick_contracts(rows, day)
    running = []
    for back in range(1, 8):
        day = today - timedelta(days=back)
        rows = fetch_nse(day, send) if day.weekday() < 5 else None
        if rows is not None:
            running = [c for c in pick_contracts(rows, day) if date.fromisoformat(c["expiry"]) >= today]
            break
    if not expired and not running:
        raise SourceError("no contracts could be chosen from NSE's files")
    return expired, running


# ---------------- Kotak, read-only ----------------

def history_url(number: str, first: date, last: date) -> str:
    if not re.fullmatch(r"[0-9]{1,10}", number):
        raise SourceError(f"not a contract number: {number!r}")
    if not 0 <= (last - first).days < 30:
        raise SourceError("one request may cover at most 30 days")
    query = urlencode({"neosymbol": f"nse_fo|{number}", "interval": "1min", "fromdate": first.isoformat(),
                       "todate": last.isoformat()})
    return f"{kotak.HISTORY_ADDRESS}?{query}"


def quotes_url(number: str) -> str:
    if not re.fullmatch(r"[0-9]{1,10}", number):
        raise SourceError(f"not a contract number: {number!r}")
    return f"{QUOTES_ADDRESS}nse_fo|{number}/all"


def ask_kotak(key, url: str, send) -> tuple:
    """One GET with the key, only to price history or quotes. Returns (body or None, problem or None)."""
    if not (url.startswith(kotak.HISTORY_ADDRESS + "?") or url.startswith(QUOTES_ADDRESS)):
        raise SourceError("refused: the key may only be sent for price history or quotes")
    headers = {"Accept": "application/json", "User-Agent": kotak.AGENT, "Authorization": key.header()}
    try:
        status, body = send(url, headers, 30)
    except Exception as error:                          # the message could carry request details: only its type
        return None, f"connection failed ({type(error).__name__})"
    text = key.hide_in(body[:300].decode("utf-8", "replace"))
    if status in (401, 403):
        raise SourceError(f"Kotak refused the request ({status}). Check the consumer key. Reply: {text}")
    if status != 200:
        return None, f"Kotak replied {status}: {text}"
    if len(body) > kotak.LARGEST_REPLY_BYTES:
        return None, "the reply is far larger than expected"
    whole = body.decode("utf-8", "replace")
    if key.hide_in(whole) != whole:
        raise SourceError("the reply contains the key: not saved")
    return body, None


def read_candles(body: bytes) -> list:
    """[(time, open, high, low, close, volume)]. Raises when the reply is not a success in the documented layout."""
    try:
        reply = json.loads(body.decode("utf-8"))
        if str(reply["status"]).strip().lower() != "success":
            raise KeyError
        return [(datetime.fromisoformat(c[0]), float(c[1]), float(c[2]), float(c[3]), float(c[4]), float(c[5]))
                for c in reply["data"]["candles"]]
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError, IndexError):
        start = " ".join(body[:200].decode("utf-8", "replace").split())
        raise SourceError(f"not a price list. The reply began: {start}") from None


def close_to(a: float, b: float) -> bool:
    return abs(a - b) <= max(0.5, abs(b) * 0.02)


def compare(candles: list, contract: dict) -> dict:
    """Is this really the asked contract? Its day's highest and lowest prices must agree with NSE's."""
    day = date.fromisoformat(contract["day"])
    today = [c for c in candles if c[0].date() == day]
    found = {"candles": len(candles), "days": len({c[0].date() for c in candles}),
             "first_day": min((c[0].date().isoformat() for c in candles), default=None),
             "minutes_on_check_day": len(today), "verdict": "no candles"}
    if not candles:
        return found
    if not today:
        found["verdict"] = "candles, but none on the check day"
        return found
    high, low = max(c[2] for c in today), min(c[3] for c in today)
    found.update(high=high, low=low, volume=sum(c[5] for c in today))
    good = close_to(high, contract["nse_high"]) and close_to(low, contract["nse_low"])
    found["verdict"] = "matches NSE" if good else "DOES NOT match NSE (it may be another contract)"
    return found


def best_prices(body: bytes) -> dict:
    """Best buy and sell price and quantity from a quote reply, wherever the documented depth block sits."""
    try:
        reply = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise SourceError("the quote reply is not in the documented format") from None
    waiting = [reply]
    while waiting:
        item = waiting.pop()
        if isinstance(item, dict):
            depth = item.get("depth")
            if isinstance(depth, dict) and depth.get("buy") and depth.get("sell"):
                try:
                    buy, sell = depth["buy"][0], depth["sell"][0]
                    return {"buy_price": float(buy["price"]), "buy_quantity": float(buy["quantity"]),
                            "sell_price": float(sell["price"]), "sell_quantity": float(sell["quantity"]),
                            "levels": min(len(depth["buy"]), len(depth["sell"]))}
                except (KeyError, TypeError, ValueError):
                    break
            waiting.extend(item.values())
        elif isinstance(item, list):
            waiting.extend(item)
    start = " ".join(body[:200].decode("utf-8", "replace").split())
    raise SourceError(f"no buy and sell prices found. The reply began: {start}")


def check(key, today: date, folder: Path, *, send=kotak.send_over_https, nse_send=kotak.send_over_https,
          wait=time.sleep, say=print, now=None) -> dict:
    expired, running = nse_choices(today, nse_send, say)
    run = folder / datetime.now(INDIA).strftime("run_%Y%m%d_%H%M%S_%f")
    run.mkdir(parents=True, exist_ok=False)
    record = {"asked_at": (now or datetime.now(INDIA)).isoformat(), "expired": [], "running": [], "quote": None}

    def keep(name, body):
        (run / f"{name}.json.gz").write_bytes(gzip.compress(body))

    for group, contracts in (("expired", expired), ("running", running)):
        for number, contract in enumerate(contracts):
            expiry, day = date.fromisoformat(contract["expiry"]), date.fromisoformat(contract["day"])
            if group == "expired":                       # from the check day to the expiry (at most 30 days)
                first, last = day, min(expiry, day + timedelta(days=29))
            else:                                        # the last 30 days up to the newest NSE day
                first, last = day - timedelta(days=29), day
            entry = dict(contract, asked_from=str(first), asked_to=str(last), problem=None, result=None)
            body, problem = ask_kotak(key, history_url(contract["number"], first, last), send)
            wait(PAUSE_SECONDS)
            if body is not None:
                keep(f"{group}_{number}", body)
                try:
                    entry["result"] = compare(read_candles(body), contract)
                except SourceError as error:
                    problem = str(error)
            entry["problem"] = None if problem is None else key.hide_in(problem)[:250].replace("|", "/")
            record[group].append(entry)
            say(f"{group}: {contract['name']} on {contract['day']}: "
                f"{entry['result']['verdict'] if entry['result'] else 'no usable reply'}")

    live = next((c for c in running if c["name"].startswith("NIFTY")), None)
    if live:
        body, problem = ask_kotak(key, quotes_url(live["number"]), send)
        quote = {"name": live["name"], "problem": problem, "prices": None}
        if body is not None:
            keep("quote", body)
            try:
                quote["prices"] = best_prices(body)
            except SourceError as error:
                quote["problem"] = str(error)
        if quote["problem"]:
            quote["problem"] = key.hide_in(quote["problem"])[:250].replace("|", "/")
        record["quote"] = quote
        say("live quote: " + ("buy and sell prices received" if quote["prices"] else "no usable buy and sell prices"))

    (run / "check_record.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    return record


def build_report(record: dict) -> str:
    out = ["# Kotak F&O data check", "",
           f"Asked at {record['asked_at'][:19].replace('T', ' ')} India time. A few contracts only: it does not show "
           "that every contract or day is available. Saved replies are for the owner's personal use only.", ""]
    for key, title in (("expired", "1-minute prices of EXPIRED contracts"),
                       ("running", "1-minute prices of contracts STILL RUNNING")):
        out += [f"## {title}", "",
                "| Contract | Check day | Verdict | Days received | First day | Minutes on check day | "
                "High: Kotak / NSE | Low: Kotak / NSE | Problem |", "|" + "---|" * 9]
        for e in record[key]:
            r = e["result"] or {}
            pair = lambda mine, theirs: f"{r[mine]:g} / {e[theirs]:g}" if mine in r else "-"
            out.append(f"| {e['name']} | {e['day']} | {r.get('verdict', 'no usable reply')} | {r.get('days', '-')} | "
                       f"{r.get('first_day') or '-'} | {r.get('minutes_on_check_day', '-')} | "
                       f"{pair('high', 'nse_high')} | {pair('low', 'nse_low')} | {e['problem'] or '-'} |")
        out.append("")
    out += ["## Live buy and sell prices", ""]
    quote = record["quote"]
    if not quote:
        out.append("Not asked: no running NIFTY contract was chosen.")
    elif quote["prices"]:
        p = quote["prices"]
        middle = (p["buy_price"] + p["sell_price"]) / 2
        gap = p["sell_price"] - p["buy_price"]
        out += [f"{quote['name']}: best buy {p['buy_price']:g} (quantity {p['buy_quantity']:g}), best sell "
                f"{p['sell_price']:g} (quantity {p['sell_quantity']:g}), {p['levels']} levels."]
        out.append(f"Gap {gap:.2f}, or {gap / middle:.2%} of the middle price. One moment only: not an average. It "
                   "means something only if asked during market hours."
                   if p["buy_price"] > 0 and gap >= 0 else
                   "These prices cannot be used (empty or crossed): ask again during market hours.")
    else:
        out.append(f"{quote['name']}: {quote['problem']}")
    matched = sum(1 for e in record["expired"] if e["result"] and e["result"]["verdict"] == "matches NSE")
    out += ["", "## What this means", "",
            f"- Expired contracts matching NSE: **{matched} of {len(record['expired'])}**.",
            "- Contract numbers came from NSE's newer files (from July 2024). **Older contracts, including 2022 and "
            "2023, are not checked here**, and their numbers are not in NSE's older files.",
            "- Past buy and sell prices are not part of the history reply. Live quotes can only be collected going "
            "forward."]
    return "\n".join(out) + "\n"


def show_plan():
    print("Plan (nothing is connected now):")
    print(f"  NSE public daily files, without any key: {', '.join(map(str, EXPIRED_DAYS))} and the newest trading day")
    print("  Kotak with your key, GET only: 1-minute history for up to 9 option contracts and 1 live quote")
    print(f"  Addresses: {kotak.HISTORY_ADDRESS}  and  {QUOTES_ADDRESS}...")
    print("  No login. No orders. Add --check when you are ready.")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check which F&O data Kotak gives.")
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--check", action="store_true")
    choice.add_argument("--nse-only", action="store_true")
    options = parser.parse_args(argv)
    try:
        if options.nse_only:
            expired, running = nse_choices(datetime.now(INDIA).date(), kotak.send_over_https, print)
            for title, found in (("Expired", expired), ("Still running", running)):
                print(f"{title}:")
                for c in found:
                    print(f"  {c['name']}  checked on {c['day']}  number {c['number']}  NSE high {c['nse_high']:g} "
                          f"low {c['nse_low']:g}")
            return 0
        if not options.check:
            show_plan()
            return 0
        if not shared.can_type_hidden():
            raise SourceError("run this yourself in your own window, so the key stays hidden")
        print(NOTE)
        if input("STEP 1: type the word yes and press Enter (NOT your key). Press only Enter to stop: ").strip().lower() != "yes":
            print("Stopped: the answer was not yes. Nothing was connected.")
            return 0
        key = kotak.ConsumerKey(getpass.getpass(
            "STEP 2: now paste your Kotak consumer key (it stays hidden), then press Enter: "))
        record = check(key, datetime.now(INDIA).date(), SAVE_FOLDER)
        text = build_report(record)
        REPORT.write_text(text, encoding="utf-8", newline="\n")
        print(text)
        print(f"Report saved: {REPORT}")
        return 0
    except SourceError as error:
        print(f"STOPPED: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
