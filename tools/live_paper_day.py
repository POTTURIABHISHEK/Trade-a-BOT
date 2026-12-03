"""
live_paper_day.py

WHAT IT DOES : Runs a whole market day on PAPER by itself, read-only:
               1. checks that finished days are saved (missing ones must be typed: nothing is fetched from NSE,
                  whose terms reportedly forbid automated collection);
               2. reads today's NIFTY option contract numbers from Kotak's public F&O contract file (no key);
               3. checks the data flow: one Kotak quote each for NIFTY, India VIX and one option;
               4. at every in-day checkpoint (10:15 ... 15:15) reads NIFTY from Kotak and runs the in-day check
                  (tools/in_day_check.py) until the day's call is made; each time it logs the live bid and ask of
                  the situation strikes (data/live_day_check/live_quotes.csv: the live slippage evidence);
               5. at 15:05 runs the situation check (tools/situation_check.py) with the REAL bid (sold leg) and ask
                  (bought leg) and saves the paper entries; the round-W1 system (tools/paper_portfolio.py) then takes
               its trades from them within Rs 1.5 lakh; at 15:31 logs the closing quotes; at 15:46 saves today's
               prices from Kotak's quote (so the next day needs no typing).
WHY NEEDED   : The owner wants the system to run like a regular day with real data flowing, and to measure live
               slippage, instead of typing prices.
CHANGE IT    : INDEX / VIX symbols if Kotak names them differently (the data-flow check shows the reply).
BUILD STAGE  : 3 (Sources) / 5 (paper)
STATUS       : BUILT, tested with made-up replies only. NOT yet run on Kotak. No order code: GET requests only.
RUN          : double-click "Live Paper Day.bat" before 10:15 (the key is typed in that window, hidden, never saved)

PERMISSION: the owner reported Kotak allows the data for PERSONAL USE ONLY. Do not share or sell it.
"""
import argparse
import csv
import getpass
import io
import json
import os
import sys
import time
import traceback
from datetime import date, datetime, time as dtime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote as urlquote

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools"), str(ROOT / "research_fno")]

import check_kotak_fno_data as fno                                           # noqa: E402
import download_sample as shared                                            # noqa: E402
import in_day_check                                                          # noqa: E402
import paper_portfolio as pp                                                 # noqa: E402
import live_day_check as live                                                # noqa: E402
import news_check                                                            # noqa: E402
import news_stocks                                                           # noqa: E402
import situation_check as sc                                                 # noqa: E402
from abhi_trader.sources import kotak_history as kotak                      # noqa: E402
from abhi_trader.news import analyse_news as news_ai                         # noqa: E402
from abhi_trader.sources.market_history import SourceError                  # noqa: E402

INDEX, VIX = "nse_cm|Nifty 50", "nse_cm|INDIA VIX"
MIDCAP, BANK = "nse_cm|Nifty Midcap 100", "nse_cm|Nifty Bank"     # names not yet checked live: a failed quote = fact unknown
IT = "nse_cm|Nifty IT"                                                 # not yet checked live either
SITUATION_AT, CLOSE_AT, SAVE_AT = dtime(15, 5), dtime(15, 31), dtime(15, 46)
SITUATION_LATEST = dtime(15, 15)       # the tested system decides at 15:05; a window started later takes no trade
QUOTE_FIELDS = ("time", "what", "symbol", "ltp", "bid", "ask", "bid_quantity", "ask_quantity", "spread", "problem")
PAUSE = 1.2


def quotes_file(places) -> Path:
    return places.calls.parent / "live_quotes.csv"


# ---------------------------------------------------------------- Kotak's public contract file (no key)
# NSE's terms reportedly forbid automated collection (docs/STAGE_1_FINDINGS.md 5), so nothing is fetched from NSE.
KOTAK_FO_FILE = "https://lapi.kotaksecurities.com/wso2-scripmaster/v1/prod/{day:%Y-%m-%d}/transformed/nse_fo.csv"
EPOCH_1980 = datetime(1980, 1, 1, tzinfo=timezone.utc)       # Kotak / NSE contract files count seconds from 1980


FULL_LOT = 65                      # a price counts only if at least one NIFTY lot is offered there (as a real fill)
CLOSE_MATCH = 0.05                 # points: Kotak's previous close equal to the last saved close = no session between


def _typed_number(ask, question: str, default=None) -> float:
    while True:
        text = ask(question + (f" [Enter = {default:,.2f}]" if default is not None else "") + ": ").strip()
        if not text and default is not None:
            return default
        try:
            value = float(text.replace(",", ""))
            if value > 0:
                return value
        except ValueError:
            pass


def fill_missing_days(places, now: datetime, n: dict, v: dict, say, ask=None) -> list:
    """Missing weekdays between the last saved day and today. Nothing is fetched from NSE.
    - Kotak's previous close equals the last saved close: no session happened, so they were market holidays
      (recorded, the day carries on).
    - Otherwise a trading day is missing: typed here when the window can ask (the last one's close and VIX are
      offered from Kotak's previous close); a day typed "closed" is recorded as a holiday. Without a window: stop."""
    known = live.history(places)
    missing = live.weekdays_between(date.fromisoformat(known[-1]["day"]), now.date(), live.holidays(places))
    if not missing:
        return []
    prev = n.get("prev_close")
    if prev is not None and abs(prev - known[-1]["close"]) <= CLOSE_MATCH:
        for d in missing:
            live.record_holiday(places, d, "Kotak previous close = last saved close", now)
        say(f"Market holiday(s) found and recorded: {', '.join(map(str, missing))} (Kotak's previous close "
            f"{prev:,.2f} is the last saved close).")
        return missing
    if ask is None:
        raise SourceError(f"prices end on {known[-1]['day']}. Type {', '.join(map(str, missing))} with option 1 of "
                          "Live Day Check (from NSE's website in your browser), then start again.")
    say(f"Prices end on {known[-1]['day']}; missing: {', '.join(map(str, missing))}. Type each from NSE's website "
        "(the tool does not fetch from NSE). Type closed if the market was closed that day.")
    for d in missing:
        if ask(f"{d}: type closed if the market was closed, else press Enter: ").strip().lower() == "closed":
            live.record_holiday(places, d, "owner typed closed", now)
            continue
        last = d == missing[-1]
        values = {"open": _typed_number(ask, f"{d} NIFTY open"), "high": _typed_number(ask, f"{d} NIFTY high"),
                  "low": _typed_number(ask, f"{d} NIFTY low"),
                  "close": _typed_number(ask, f"{d} NIFTY close", prev if last else None),
                  "vix_close": _typed_number(ask, f"{d} India VIX close", v.get("prev_close") if last else None)}
        live.add_prices(places, d, values, now)
        say(f"Saved {d}.")
    return missing


def read_kotak_fo(raw: bytes, today: date) -> tuple:
    """({(expiry, strike, "PE"/"CE"): contract number}, sorted expiries) for NIFTY index options."""
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
        reader.fieldnames = [f.strip().rstrip(";") for f in reader.fieldnames]
        found = {}
        for r in reader:
            if r.get("pSymbolName") != "NIFTY" or r.get("pInstType") != "OPTIDX" or r.get("pOptionType") not in ("PE", "CE"):
                continue
            expiry = (EPOCH_1980 + timedelta(seconds=int(float(r["lExpiryDate"])))).astimezone(live.INDIA).date()
            if expiry >= today:
                found[(expiry, float(r["dStrikePrice"]) / 100, r["pOptionType"])] = r["pSymbol"].strip()
    except (UnicodeDecodeError, KeyError, ValueError, TypeError, csv.Error):
        raise SourceError("Kotak's F&O contract file is not in the expected layout") from None
    if not found:
        raise SourceError("no NIFTY options in Kotak's F&O contract file")
    return found, sorted({k[0] for k in found})


def option_contracts(today: date, send) -> tuple:
    """From Kotak's public F&O contract file of today (or the last few days), requested WITHOUT the key."""
    for back in range(0, 6):
        day = today - timedelta(days=back)
        status, body = send(KOTAK_FO_FILE.format(day=day), {"User-Agent": kotak.AGENT}, 120)
        if status == 200:
            return read_kotak_fo(body, today)
    raise SourceError("Kotak's F&O contract file could not be read for the last 6 days")


KOTAK_CM_FILE = "https://lapi.kotaksecurities.com/wso2-scripmaster/v1/prod/{day:%Y-%m-%d}/transformed/nse_cm.csv"


def read_kotak_cm(raw: bytes) -> dict:
    """{NSE symbol: Kotak number} for EQ shares, from Kotak's public share contract file."""
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
        reader.fieldnames = [f.strip().rstrip(";") for f in reader.fieldnames]
        return {r["pTrdSymbol"][:-3]: r["pSymbol"].strip() for r in reader
                if r.get("pTrdSymbol", "").endswith("-EQ") and r.get("pSymbol", "").strip().isdigit()}
    except (UnicodeDecodeError, KeyError, ValueError, TypeError, csv.Error):
        raise SourceError("Kotak's share contract file is not in the expected layout") from None


def share_numbers(today: date, send) -> dict:
    for back in range(0, 6):
        day = today - timedelta(days=back)
        status, body = send(KOTAK_CM_FILE.format(day=day), {"User-Agent": kotak.AGENT}, 120)
        if status == 200:
            return read_kotak_cm(body)
    return {}


def stock_prices(k, symbols, numbers: dict, what: str) -> dict:
    out = {}
    for s in symbols:
        if s in numbers:
            q = k.quote(f"{what} {s}", f"nse_cm|{numbers[s]}")
            if q:
                out[s] = q["ltp"]
    return out


def large_shares_at_high_low(k, numbers: dict) -> tuple:
    """Shares of the 48 large shares whose last price is within 0.5% of the day high, and of the day low
    (None, None if under 30 quoted)."""
    high, low = [], []
    for s in sorted(news_stocks.ALIASES):
        if s in numbers:
            q = k.quote(f"situation {s}", f"nse_cm|{numbers[s]}")
            if q and q.get("day"):
                high.append(q["ltp"] >= q["day"][1] * 0.995)
                low.append(q["ltp"] <= q["day"][2] * 1.005)
    if len(high) < 30:
        return None, None
    return sum(high) / len(high), sum(low) / len(low)


def news_stock_step(places, k, numbers, now, day_call) -> str:
    """News -> stock check at a checkpoint (watch only). A problem here never stops the day."""
    try:
        cands = news_stocks.candidates(places, now)
        prices = stock_prices(k, [c["symbol"] for c in cands], numbers, "news stock")
        return news_stocks.explain(news_stocks.decide(places, now, day_call, prices))
    except Exception as error:                                       # noqa: BLE001
        return f"News -> stock check not done this time ({type(error).__name__})."


def read_day_prices(body: bytes):
    """(open, high, low) of the day from a quote reply's "ohlc" block, or None."""
    try:
        waiting = [json.loads(body.decode("utf-8"))]
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    while waiting:
        item = waiting.pop(0)
        if isinstance(item, dict):
            o = item.get("ohlc")
            if isinstance(o, dict):
                try:
                    return float(o["open"]), float(o["high"]), float(o["low"])
                except (KeyError, TypeError, ValueError):
                    return None
            waiting.extend(v for v in item.values() if isinstance(v, (dict, list)))
        elif isinstance(item, list):
            waiting.extend(item)
    return None


def read_previous_close(body: bytes):
    """The previous close from a quote reply's "ohlc" block ("close"), or None."""
    try:
        waiting = [json.loads(body.decode("utf-8"))]
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    while waiting:
        item = waiting.pop(0)
        if isinstance(item, dict):
            o = item.get("ohlc")
            if isinstance(o, dict):
                try:
                    value = float(o["close"])
                except (KeyError, TypeError, ValueError):
                    return None
                return value if value > 0 else None
            waiting.extend(v for v in item.values() if isinstance(v, (dict, list)))
        elif isinstance(item, list):
            waiting.extend(item)
    return None


def index_move(q):
    """% move of an index quote against its previous close, or None (no quote or no previous close)."""
    if not q or not q.get("prev_close"):
        return None
    return (q["ltp"] / q["prev_close"] - 1) * 100


def save_today(places, key, send, clock, say) -> bool:
    """After 15:45: today's NIFTY open/high/low (Kotak quote "ohlc") and close (last price), and India VIX."""
    got = {}
    for name, symbol in (("nifty", INDEX), ("vix", VIX)):
        body, problem = fno.ask_kotak(key, quote_url(symbol), send)
        if body is None:
            say(f"Today's prices not saved ({problem}). Type them with option 1.")
            return False
        (places.calls.parent / f"raw_{name}_close_quote.json").write_bytes(body)   # prices only: for checking
        got[name] = (read_quote(body), read_day_prices(body))
    (n, ohlc), (v, _) = got["nifty"], got["vix"]
    if ohlc is None:
        say("Kotak's quote has no day open/high/low: type today's prices with option 1 (the raw reply is saved).")
        return False
    values = {"open": ohlc[0], "high": ohlc[1], "low": ohlc[2], "close": n["ltp"], "vix_close": v["ltp"]}
    try:
        live.add_prices(places, clock().date(), values, clock())
    except live.Refused as reason:
        say(f"Today's prices not saved: {reason} Type them with option 1.")
        return False
    say(f"Saved today's prices from Kotak: {values}. Check them against NSE's website once.")
    return True


# ---------------------------------------------------------------- Kotak quotes (read-only)
def quote_url(symbol: str) -> str:
    return fno.QUOTES_ADDRESS + urlquote(symbol, safe="|") + "/all"


def read_quote(body: bytes) -> dict:
    """{"ltp", "bid", "ask", "bid_quantity", "ask_quantity"}; bid/ask None when the reply has no depth."""
    try:
        reply = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise SourceError("the quote reply is not JSON") from None
    waiting, ltp = [reply], None
    while waiting and ltp is None:
        item = waiting.pop(0)
        if isinstance(item, dict):
            for name in ("ltp", "last_price", "lastPrice"):
                if name in item:
                    try:
                        ltp = float(item[name])
                    except (TypeError, ValueError):
                        pass
                    break
            waiting.extend(v for v in item.values() if isinstance(v, (dict, list)))
        elif isinstance(item, list):
            waiting.extend(item)
    if ltp is None or not ltp > 0:
        start = " ".join(body[:200].decode("utf-8", "replace").split())
        raise SourceError(f"no last price in the quote reply. It began: {start}")
    out = {"ltp": ltp, "bid": None, "ask": None, "bid_quantity": None, "ask_quantity": None}
    try:
        best = fno.best_prices(body)
        if best["buy_price"] > 0:                  # a zero side means no order there (an index sends all zeros)
            out.update(bid=best["buy_price"], bid_quantity=best["buy_quantity"])
        if best["sell_price"] > 0:
            out.update(ask=best["sell_price"], ask_quantity=best["sell_quantity"])
    except SourceError:
        pass
    return out


class Kotak:
    """GET-only quotes with the consumer key held in memory. Every reply is logged (prices only)."""

    def __init__(self, key, places, send, clock, sleep):
        self.key, self.places, self.send, self.clock, self.sleep = key, places, send, clock, sleep

    def quote(self, what: str, symbol: str):
        self.sleep(PAUSE)
        row = {"time": self.clock().isoformat(timespec="seconds"), "what": what, "symbol": symbol}
        body, problem = fno.ask_kotak(self.key, quote_url(symbol), self.send)
        q = None
        if body is not None:
            try:
                q = read_quote(body)
            except SourceError as error:
                problem = str(error)
        if q:
            spread = q["ask"] - q["bid"] if q["bid"] is not None and q["ask"] is not None else ""
            row.update({k: ("" if v is None else v) for k, v in q.items()}, spread=spread, problem="")
            q["day"] = read_day_prices(body)                 # (open, high, low) so far, for the day situations
            q["prev_close"] = read_previous_close(body)
        else:
            row["problem"] = (problem or "")[:200]
        live.append_row(quotes_file(self.places), QUOTE_FIELDS, row)
        return q


# ---------------------------------------------------------------- the day
def wanted_legs(call: str, nifty: float, nxt: date, second: date = None, third: date = None) -> list:
    """(side, strike, "sell"/"buy", card name, expiry) for every attached or watched card that could fit today:
    in-day-call situations of this call's side, and every move situation (any call)."""
    side = {"bullish": "PE", "bearish": "CE"}.get(call)
    out = []
    for c in sc.option_cards() + sc.watch_cards():
        if sc.uses_call(c) and sc.kind(c) != side:
            continue
        exp = sc.card_expiry(c, nxt, second, third)
        sold, bought = sc.strikes(c, nifty)
        out.append((sc.kind(c), sold, "sell", c.name, exp))
        if bought:
            out.append((sc.kind(c), bought, "buy", c.name, exp))
    return out


def every_leg(nifty: float, nxt: date, second: date = None, third: date = None) -> list:
    return wanted_legs("bullish", nifty, nxt, second, third) + wanted_legs("bearish", nifty, nxt, second, third)


def log_leg_quotes(k: Kotak, legs: list, contracts: dict, what: str) -> dict:
    """Quotes each distinct leg once. Returns {(side, strike, expiry): quote}."""
    got = {}
    for side, strike, _, _, expiry in legs:
        if (side, strike, expiry) in got:
            continue
        number = contracts.get((expiry, float(strike), side))
        if number is None:
            got[(side, strike, expiry)] = None
            continue
        got[(side, strike, expiry)] = k.quote(f"{what} NIFTY {expiry} {strike:g} {side}", f"nse_fo|{number}")
    return got


def decided_today(places, today: date) -> bool:
    """True when today's 15:05 decision is already saved (an earlier window, or option 8 by hand): a second window
    must not save the entries or take the trades again."""
    d = today.isoformat()
    return (any(r["day"] == d for r in live.read_rows(pp.book(places)))
            or any(r["day"] == d and r["time"] >= f"{SITUATION_AT:%H:%M}"
                   for r in live.read_rows(sc.setups_file(places))))


def log_file(places, today: date) -> Path:
    return places.calls.parent / "logs" / f"live_paper_day_{today.isoformat()}.log"


def logged(places, today: date, say=print):
    """say() that also writes each message, with the time, to the day's log (the key is never passed to say)."""
    path = log_file(places, today)
    path.parent.mkdir(parents=True, exist_ok=True)

    def note(text) -> None:
        say(text)
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(f"[{datetime.now(live.INDIA):%Y-%m-%d %H:%M:%S}] {text}\n")
    return note


def one_window(places):
    """Holds a lock for as long as this window runs; a second Live Paper Day window is refused. Windows frees the
    lock by itself when the window closes, even after a crash."""
    path = places.calls.parent / "live_paper_day.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = open(path, "a+")
    try:
        if sys.platform == "win32":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        handle.close()
        raise SourceError("another Live Paper Day window is already running: use that one (close this window)")
    return handle


def sleep_until(target: datetime, clock, sleep) -> None:
    while clock() < target:
        sleep(min(30.0, max(0.5, (target - clock()).total_seconds())))


def news_now(places, now, news_send) -> str:
    """The news view at a checkpoint. A news problem never stops the day."""
    try:
        return news_check.run(places, now, send=news_send)
    except Exception as error:                                       # noqa: BLE001 - news must not stop the day
        return f"News not read this time ({type(error).__name__})."


def run_day(key, places, *, send=kotak.send_over_https, nse_send=kotak.send_over_https, clock=None,
            sleep=time.sleep, say=print, news_send=news_check.news.send_get, ask=None) -> dict:
    clock = clock or (lambda: datetime.now(live.INDIA))
    now = clock()
    today = now.date()
    if today.weekday() >= 5:
        raise SourceError("the market is closed at weekends")
    contracts, expiries = option_contracts(today, nse_send)
    is_expiry = today in expiries
    nxt = min(e for e in expiries if e > today)
    second = min((e for e in expiries if e > nxt), default=None)
    third = min((e for e in expiries if second and e > second), default=None)
    say(f"Option contracts read from Kotak's public file. Today is {'an' if is_expiry else 'not an'} expiry day; "
        f"next expiry {nxt}, the one after {second}.")
    k = Kotak(key, places, send, clock, sleep)
    numbers = share_numbers(today, nse_send)

    # data-flow check
    n, v = k.quote("check NIFTY", INDEX), k.quote("check VIX", VIX)
    if n is None or v is None:
        raise SourceError("DATA FLOW FAILED: Kotak gave no NIFTY or VIX price (see live_quotes.csv). Type by hand today.")
    fill_missing_days(places, now, n, v, say, ask)                       # holidays recorded; missing days typed here
    probe = log_leg_quotes(k, every_leg(n["ltp"], nxt, second, third)[:1], contracts, "check")
    say(f"DATA FLOW OK: NIFTY {n['ltp']:,.2f}, India VIX {v['ltp']:.2f}, option quote "
        f"{'received' if any(probe.values()) else 'NOT received (situation prices will be estimates)'}.")

    call_row = sc.todays_call(places, today)
    for cp in in_day_check.CHECKPOINTS:
        if call_row is not None:
            break
        start = datetime.combine(today, cp, live.INDIA)
        if clock() > start + in_day_check.WINDOW - timedelta(minutes=1):
            continue                                                     # this checkpoint has passed
        sleep_until(start + timedelta(minutes=1), clock, sleep)
        q = k.quote(f"checkpoint {cp:%H:%M} NIFTY", INDEX)
        if q is None:
            say(f"{cp:%H:%M}: no NIFTY price from Kotak; this checkpoint is skipped.")
            continue
        try:
            row = in_day_check.record(places, q["ltp"], clock())
        except live.Refused as reason:
            say(f"{cp:%H:%M}: not recorded: {reason}")
            continue
        say(in_day_check.explain(row))
        say(news_now(places, clock(), news_send))
        say(news_stock_step(places, k, numbers, clock(), row["result"] if row["result"] != "wait" else None))
        log_leg_quotes(k, every_leg(q["ltp"], nxt, second, third), contracts, f"{cp:%H:%M}")
        if row["result"] != "wait":
            call_row = sc.todays_call(places, today)

    call = call_row["result"] if call_row else "none"
    result = {"call": call_row["result"] if call_row else None, "saved": [], "watch": [], "portfolio": []}
    sleep_until(datetime.combine(today, SITUATION_AT, live.INDIA), clock, sleep)   # every day: move situations too
    n = v = None
    if decided_today(places, today):
        say("Today's 15:05 situation check is already saved (an earlier window): not repeated, so no trade is "
            "taken twice.")
    elif clock() > datetime.combine(today, SITUATION_LATEST, live.INDIA):
        say(f"Started after {SITUATION_LATEST:%H:%M}: the tested system decides at 15:05, so no situation check and "
            "no trade today. The close and today's prices are still saved.")
    else:
        n, v = k.quote("situation NIFTY", INDEX), k.quote("situation VIX", VIX)
        if n is None or v is None:
            say("No NIFTY or VIX price at 15:05: use option 8 by hand.")
    if n is not None and v is not None:
        legs = wanted_legs(call, n["ltp"], nxt, second, third)
        got = log_leg_quotes(k, legs, contracts, "situation")
        typed = {}
        thin = 0
        for side, strike, act, _, exp in legs:
            q = got.get((side, strike, exp))
            price = q and (q["bid"] if act == "sell" else q["ask"])
            size = q and (q["bid_quantity"] if act == "sell" else q["ask_quantity"])
            if price and size is not None and size >= FULL_LOT:
                typed[(side, strike, exp)] = price           # sell at the bid, buy at the ask, a full lot there
            elif price:
                thin += 1
        if thin:
            say(f"{thin} leg price(s) had less than one lot ({FULL_LOT}) at the best bid / ask: not used as a fill.")
        now = clock()
        ohlc = n.get("day")
        midcap, bank = index_move(k.quote("situation MIDCAP 100", MIDCAP)), index_move(k.quote("situation BANK", BANK))
        at_high, at_low = large_shares_at_high_low(k, numbers)
        it = index_move(k.quote("situation IT", IT))
        say(f"Midcap 100 move {'not known' if midcap is None else format(midcap, '+.2f') + '%'}; "
            f"Nifty Bank move {'not known' if bank is None else format(bank, '+.2f') + '%'}; "
            f"large shares at the day high {'not known' if at_high is None else format(at_high, '.0%')}, "
            f"at the low {'not known' if at_low is None else format(at_low, '.0%')}; "
            f"Nifty IT move {'not known' if it is None else format(it, '+.2f') + '%'}.")
        more = dict(today_is_expiry=is_expiry, second_expiry=second, third_expiry=third,
                    day_high=ohlc[1] if ohlc else None, day_low=ohlc[2] if ohlc else None,
                    midcap_move=midcap, bank_move=bank, large_at_high=at_high, it_move=it, large_at_low=at_low)
        results = sc.check(places, call, n["ltp"], v["ltp"], nxt, now, typed, **more)
        watch = sc.check(places, call, n["ltp"], v["ltp"], nxt, now, typed, cards=sc.watch_cards(), **more)
        result["saved"] = sc.record(places, results, call_row, n["ltp"], v["ltp"], nxt, now)
        result["watch"] = sc.record(places, watch, call_row, n["ltp"], v["ltp"], nxt, now, status="watch")
        say(sc.explain(results, result["saved"], call, watch, result["watch"]))
        checked = news_ai.market_check(now, headlines=news_check.store(places), folder=news_check.folder(places))
        say(news_ai.explain(checked))                                       # Gemini is asked only on a trigger
        result["portfolio"] = pp.take(places, result["saved"], now,         # the round-W1 system, paper only
                                      news_veto=lambda side: news_ai.veto(checked, side))
        say(pp.explain(result["portfolio"], places, today))

    sleep_until(datetime.combine(today, CLOSE_AT, live.INDIA), clock, sleep)
    c = k.quote("close NIFTY", INDEX)
    if c is not None:
        log_leg_quotes(k, every_leg(c["ltp"], nxt, second, third), contracts, "close")
    held = pp.open_legs(places, today)
    if held:                                          # mark every open spread at its real cost to close now
        marks = pp.mark(places, log_leg_quotes(k, held, contracts, "mark"), clock())
        say(f"Open spreads marked at the close: {len(marks)} of {len(held) // 2}.")
        say(pp.account_line(places, today))
    todays = {r["symbol"] for r in live.read_rows(news_stocks.file(places)) if r["made_at"][:10] == today.isoformat()}
    filled = news_stocks.record_close(places, today.isoformat(), stock_prices(k, sorted(todays), numbers, "close"))
    if todays:
        say(f"News candidates: closing prices recorded for {filled} of {len(todays)}.")
    sleep_until(datetime.combine(today, SAVE_AT, live.INDIA), clock, sleep)
    save_today(places, key, send, clock, say)
    say(sc.page_section(places) + pp.page_section(places))
    say(f"Day done. Quotes and slippage evidence: {quotes_file(places)}.")
    return result


NOTE = """
LIVE PAPER DAY (read-only: no order can be sent; the tool has no order code)
It reads NIFTY, India VIX and NIFTY option quotes from Kotak with your consumer key, and NSE's public files.
You reported that Kotak allows the data for PERSONAL USE ONLY. Do not share or sell it.
Keep this window open until about 15:47 (today's prices are saved at 15:46). Closing it stops the day; nothing is lost that was already saved.
If it closes by mistake, start it again: saved trades are never taken twice. Every message is also written to
data/live_day_check/logs/live_paper_day_<day>.log.
"""


def read_env_key(env_file: Path, name: str = "KOTAK_CONSUMER_KEY") -> str | None:
    """Read a secret from .env (or os.environ) without ever logging or printing it."""
    try:
        lines = Path(env_file).read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError):
        lines = []
    for line in lines:
        key_name, found, value = line.partition("=")
        if found and key_name.strip() == name:
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            if value:
                return value
    return os.environ.get(name, "").strip() or None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run today on paper with live Kotak quotes (read-only).")
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--auto", action="store_true", help="Read KOTAK_CONSUMER_KEY from .env and run without prompts.")
    options = parser.parse_args(argv)
    if not options.run and not options.auto:
        print(NOTE + "\nAdd --run (or use \"Live Paper Day.bat\") to start.")
        return 0
    places = live.Places()
    say = logged(places, datetime.now(live.INDIA).date())
    lock = None
    try:
        if options.auto:
            raw_key = read_env_key(ROOT / ".env")
            if not raw_key:
                say("STOPPED: KOTAK_CONSUMER_KEY is not set in .env.")
                return 1
            lock = one_window(places)
            key = kotak.ConsumerKey(raw_key)
            say("Live Paper Day started (auto).")
            run_day(key, places, say=say, ask=None)
            return 0
        if not shared.can_type_hidden():
            raise SourceError("run this yourself in your own window, so the key stays hidden")
        lock = one_window(places)
        print(NOTE)
        if input("STEP 1: type the word yes and press Enter (NOT your key): ").strip().lower() != "yes":
            print("Stopped. Nothing was connected.")
            return 0
        key = kotak.ConsumerKey(getpass.getpass("STEP 2: paste your Kotak consumer key (hidden), then press Enter: "))
        say("Live Paper Day started.")
        run_day(key, places, say=say, ask=input)
        return 0
    except (SourceError, live.Refused) as error:
        say(f"STOPPED: {error}")
        return 1
    except KeyboardInterrupt:
        say("Stopped by you.")
        return 0
    except Exception:                                    # unexpected: written to the log, the window stays readable
        say("UNEXPECTED ERROR (written to the day's log). Start the window again: saved trades are not taken "
            "twice.\n" + traceback.format_exc())
        return 2
    finally:
        if lock is not None:
            lock.close()


if __name__ == "__main__":
    sys.exit(main())
