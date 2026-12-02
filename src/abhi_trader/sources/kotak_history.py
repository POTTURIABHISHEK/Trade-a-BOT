"""
kotak_history.py

WHAT IT DOES : Asks Kotak for past price candles and for its public list of instruments (read-only).
WHY NEEDED   : Strategy testing needs finer price history than the saved 15-minute files.
CHANGE IT    : when Kotak changes its history request, reply or instrument list.
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT (stage 3), tested with made-up replies; the owner's sample run on 29 Nov 2026
               completed. A full-history download is NOT built.
               Written from Kotak's official software (github.com/Kotak-Neo/kotak-neo-python, commit 346e4c6
               of 26 Nov 2026), which was read, not installed or run.

It does not use Kotak's software package. It can only send GET requests to two fixed addresses (price history
and the list of instrument files) and download the NSE instrument file without the key. It has no login and
no order code. The consumer key is kept in memory only: it is never saved, printed or put in an error
message, and redirects are refused.
PERMISSION: Kotak's Trade API Disclaimer restricts building databases or permanent copies unless permitted.
See docs/STAGE_1_FINDINGS.md, section 4c.
"""
import csv
import io
import json
import re
import time
from datetime import date, timedelta
from urllib.parse import urlencode

from .market_history import Loaded, SourceError
from .upstox_history import AccessToken, TokenRejected, read_reply as _read_candles, send_over_https

HISTORY_ADDRESS = "https://mis.kotaksecurities.com/market-data/1.0/historical/details"
FILE_LIST_ADDRESS = "https://mis.kotaksecurities.com/script-details/1.0/masterscrip/file-paths"
# the instrument file itself: any dated folder, only on Kotak's own host and only the NSE share file
INSTRUMENT_FILE = re.compile(
    r"https://lapi\.kotaksecurities\.com/wso2-scripmaster/[A-Za-z0-9_\-/]+/nse_cm(-v\d+)?\.csv")
DAYS_PER_REQUEST = 30                      # Kotak's limit for 1, 3 and 5 minute candles
LARGEST_REPLY_BYTES = 20_000_000
AGENT = "history-downloader/1"             # carries no personal details


class ConsumerKey(AccessToken):
    """Kotak wants the key on its own, without the word Bearer."""

    def header(self) -> str:
        return self._text


def date_ranges(first: date, last: date) -> list:
    """(from, to) pairs of at most 30 days each, oldest first, with no gap or overlap."""
    if first > last:
        raise SourceError("the first date is after the last date")
    ranges, start = [], first
    while start <= last:
        end = min(last, start + timedelta(days=DAYS_PER_REQUEST - 1))
        ranges.append((start, end))
        start = end + timedelta(days=1)
    return ranges


def history_url(token_number: str, minutes: int, first: date, last: date) -> str:
    if not re.fullmatch(r"[0-9]{1,10}", token_number):
        raise SourceError(f"not a Kotak instrument number: {token_number!r}")
    if minutes not in (1, 3, 5):
        raise SourceError("this downloader handles 1, 3 or 5 minute candles")
    if not 0 <= (last - first).days < DAYS_PER_REQUEST:
        raise SourceError("one request may cover at most 30 days")
    query = urlencode({"neosymbol": f"nse_cm|{token_number}", "interval": f"{minutes}min",
                       "fromdate": first.isoformat(), "todate": last.isoformat()})
    return f"{HISTORY_ADDRESS}?{query}"


def _start_of(body: bytes) -> str:
    """The first part of a reply, on one line, so an unexpected reply can be understood."""
    return " ".join(body[:250].decode("utf-8", "replace").split())


def read_reply(body: bytes) -> Loaded:
    """Kotak's documented candle rows are checked by the same strict reader used for the other provider.
    Anything unexpected stops and shows how the reply began. Replies passed here never contain the key."""
    try:
        reply = json.loads(body.decode("utf-8"))
        said_success = str(reply["status"]).strip().lower() == "success"          # capitals do not matter
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError):
        raise SourceError(f"Kotak's reply is not in the expected layout. It began: {_start_of(body)}") from None
    if not said_success:
        raise SourceError(f"Kotak's reply did not report success. It began: {_start_of(body)}")
    try:
        return _read_candles(json.dumps({"status": "success", "data": reply["data"]}).encode())
    except (SourceError, KeyError):
        raise SourceError(f"Kotak's price list is not in the expected layout. It began: {_start_of(body)}") from None


def _get(url: str, headers: dict, hide, send, wait, attempts: int, timeout: float) -> bytes:
    problem = "no attempt was made"
    for attempt in range(1, attempts + 1):
        try:
            status, body = send(url, headers, timeout)
        except Exception as error:                      # the message could carry request details: keep only its type
            problem = f"connection failed ({type(error).__name__})"
        else:
            if status == 200:
                if len(body) > LARGEST_REPLY_BYTES:
                    raise SourceError("the reply is far larger than expected")
                return body
            text = hide(body[:300].decode("utf-8", "replace"))
            if status in (401, 403):
                raise TokenRejected(f"Kotak refused the request ({status}). Check the consumer key. Reply: {text}")
            problem = f"Kotak replied {status}: {text}"
            if status != 429 and status < 500:
                raise SourceError(problem)
        if attempt < attempts:
            wait(30 * attempt)
    raise SourceError(f"gave up after {attempts} attempts: {problem}")


def request_with_key(key: ConsumerKey, url: str, *, send=send_over_https, wait=time.sleep,
                     attempts: int = 3, timeout: float = 30) -> bytes:
    """One request that carries the key. Only the two fixed addresses are allowed."""
    if url != FILE_LIST_ADDRESS and not url.startswith(HISTORY_ADDRESS + "?"):
        raise SourceError("refused: the key may only be sent for price history or the instrument file list")
    headers = {"Accept": "application/json", "User-Agent": AGENT, "Authorization": key.header()}
    body = _get(url, headers, key.hide_in, send, wait, attempts, timeout)
    text = body.decode("utf-8", "replace")
    if key.hide_in(text) != text:
        raise SourceError("the reply contains the key: not saved")
    # Kotak can report a failure inside a normal reply
    try:
        reply = json.loads(text)
    except json.JSONDecodeError:
        raise SourceError("the reply is not in the documented format") from None
    if isinstance(reply, dict) and (reply.get("fault") or str(reply.get("status", "")).upper() == "ERROR"
                                    or reply.get("Error") or reply.get("error")):
        raise SourceError(f"Kotak reported an error: {text[:300]}")
    return body


def nse_share_file_address(file_list_reply: bytes) -> str:
    try:
        reply = json.loads(file_list_reply.decode("utf-8"))
        paths = (reply.get("data") or reply)["filesPaths"]
        found = [p for p in paths if isinstance(p, str) and INSTRUMENT_FILE.fullmatch(p)]
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, AttributeError):
        raise SourceError("the instrument file list is not in the documented format") from None
    if len(found) != 1:
        raise SourceError(f"expected exactly one NSE share instrument file, found {len(found)}")
    return found[0]


def download_instrument_file(url: str, *, send=send_over_https, wait=time.sleep) -> bytes:
    """A public file: it is requested WITHOUT the key."""
    if not INSTRUMENT_FILE.fullmatch(url):
        raise SourceError("refused: not Kotak's NSE share instrument file")
    return _get(url, {"User-Agent": AGENT}, lambda text: text, send, wait, 3, 60)


def _share_rows(instrument_file: bytes) -> list:
    """The EQ share rows of Kotak's instrument file."""
    try:
        reader = csv.DictReader(io.StringIO(instrument_file.decode("utf-8-sig")))
        rows = [{(k or "").strip().rstrip(";"): (v or "").strip() for k, v in row.items() if isinstance(v, str)}
                for row in reader]
    except (UnicodeDecodeError, csv.Error):
        raise SourceError("the instrument file cannot be read") from None
    if not rows or not {"pSymbol", "pGroup", "pTrdSymbol"} <= set(rows[0]):
        raise SourceError("the instrument file does not have the expected columns")
    return [r for r in rows if r.get("pGroup", "").upper() == "EQ"]


def find_instrument_numbers(instrument_file: bytes, wanted: dict) -> dict:
    """`wanted` maps NSE symbol -> ISIN. Returns {symbol: Kotak number}. It never picks a near match."""
    rows = _share_rows(instrument_file)
    found = {}
    for symbol, isin in wanted.items():
        matches = [r for r in rows if r.get("pTrdSymbol", "").upper() == f"{symbol}-EQ"]
        if len(matches) != 1:
            raise SourceError(f"{symbol}: expected one EQ share in Kotak's list, found {len(matches)}")
        listed = matches[0].get("pISIN", "")
        if listed and listed != isin:
            raise SourceError(f"{symbol}: Kotak's ISIN {listed} differs from NSE's {isin}: not guessing")
        found[symbol] = matches[0].get("pSymbol", "")
        if not re.fullmatch(r"[0-9]{1,10}", found[symbol]):
            raise SourceError(f"{symbol}: Kotak's list has no usable instrument number")
    return found


def match_instruments(instrument_file: bytes, wanted: dict):
    """For many stocks at once. `wanted` maps NSE symbol -> every ISIN NSE showed for it.
    A stock is matched by exact name with a known ISIN, or, if the name is gone (renamed), by an exact ISIN.
    Returns (numbers, {symbol: why not found}, symbols matched by ISIN only). Nothing is guessed."""
    by_name, by_isin = {}, {}
    for row in _share_rows(instrument_file):
        by_name.setdefault(row.get("pTrdSymbol", "").upper(), []).append(row)
        if row.get("pISIN"):
            by_isin.setdefault(row["pISIN"], []).append(row)
    numbers, missing, renamed = {}, {}, []
    for symbol, isins in wanted.items():
        matches = by_name.get(f"{symbol}-EQ", [])
        how_isin = False
        if not matches:
            matches = [row for isin in set(isins) for row in by_isin.get(isin, [])]
            how_isin = True
        if len(matches) != 1:
            missing[symbol] = "not in Kotak's list" if not matches else "more than one match"
        elif matches[0].get("pISIN") and matches[0]["pISIN"] not in isins:
            missing[symbol] = "same name but an ISIN NSE never showed"
        elif not re.fullmatch(r"[0-9]{1,10}", matches[0].get("pSymbol", "")):
            missing[symbol] = "no usable instrument number"
        else:
            numbers[symbol] = matches[0]["pSymbol"]
            if how_isin:
                renamed.append(symbol)
    return numbers, missing, renamed
