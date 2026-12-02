"""
upstox_history.py

WHAT IT DOES : Asks Upstox for past price candles (read-only) and turns the reply into candles.
WHY NEEDED   : Strategy testing needs finer price history than the saved 15-minute files.
CHANGE IT    : when Upstox changes its history request or reply, or you want another candle size.
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT (stage 3), tested with made-up replies only. NEVER RUN against the real Upstox service.
               Written from Upstox's V3 historical candle documentation, read on 29 Nov 2026.

It can only send GET requests to the one history address below. It cannot place, change or read orders.
The access token is kept in memory only: it is never saved, printed or put in an error message, and
redirects are refused so it cannot be forwarded to another address.
The documentation gives no format for error replies and no promised candle order, so anything unexpected stops.
"""
import json
import math
import time
import urllib.error
import urllib.request
from calendar import monthrange
from datetime import date, datetime, timedelta
from urllib.parse import quote

from ..shared.clock import INDIA
from .market_history import Candle, Loaded, SourceError

HISTORY_ADDRESS = "https://api.upstox.com/v3/historical-candle/"
FIRST_MINUTE_DATA = date(2022, 1, 1)
LARGEST_REPLY_BYTES = 20_000_000


class TokenRejected(SourceError):
    """Upstox refused the token. Nothing more should be requested."""


class AccessToken:
    """Holds the token so that printing the object never shows it."""

    def __init__(self, text: str):
        text = (text or "").strip()
        if not text or any(ch.isspace() or not ch.isprintable() or ord(ch) > 126 for ch in text):
            raise SourceError("the token is empty or contains spaces or unusual characters")
        self._text = text

    def __repr__(self):
        return "AccessToken(hidden)"

    def header(self) -> str:
        return f"Bearer {self._text}"

    def hide_in(self, message: str) -> str:
        return message.replace(self._text, "***")


class _NoRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def send_over_https(url: str, headers: dict, timeout: float):
    """Returns (status number, reply bytes)."""
    request = urllib.request.Request(url, headers=headers, method="GET")
    opener = urllib.request.build_opener(_NoRedirects)
    try:
        with opener.open(request, timeout=timeout) as reply:
            return reply.status, reply.read(LARGEST_REPLY_BYTES + 1)
    except urllib.error.HTTPError as error:
        return error.code, error.read(2000)


def month_ranges(first: date, last: date) -> list:
    """One (from, to) pair per calendar month: Upstox allows one month per request for 1-minute candles."""
    if first > last:
        raise SourceError("the first date is after the last date")
    if first < FIRST_MINUTE_DATA:
        raise SourceError("Upstox lists 1-minute data only from January 2022")
    ranges, start = [], first
    while start <= last:
        end = min(last, date(start.year, start.month, monthrange(start.year, start.month)[1]))
        ranges.append((start, end))
        start = end + timedelta(days=1)
    return ranges


def history_url(isin: str, minutes: int, first: date, last: date) -> str:
    if len(isin) != 12 or not isin.isalnum() or not isin.startswith("IN"):
        raise SourceError(f"not an Indian ISIN: {isin!r}")
    if not 1 <= minutes <= 15:
        raise SourceError("this downloader handles 1 to 15 minute candles")
    # the later date comes first in Upstox's address
    return f"{HISTORY_ADDRESS}{quote('NSE_EQ|' + isin, safe='')}/minutes/{minutes}/{last.isoformat()}/{first.isoformat()}"


def read_reply(body: bytes) -> Loaded:
    """Turns a successful reply into candles, oldest first. Repeated times are kept for the checks to report."""
    try:
        reply = json.loads(body.decode("utf-8"))
        if reply["status"] != "success":
            raise SourceError("Upstox did not report success")
        raw = reply["data"]["candles"]
        if not isinstance(raw, list):
            raise SourceError("the candle list is not a list")
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError):
        raise SourceError("the reply is not in the documented format") from None
    rows, unreadable = [], []
    for number, item in enumerate(raw):
        try:
            if not isinstance(item, list) or len(item) < 6:
                raise ValueError("candle has too few values")
            when = datetime.fromisoformat(item[0]) if isinstance(item[0], str) else None
            if when is None or when.utcoffset() != timedelta(hours=5, minutes=30):
                raise ValueError("time is not text with India offset +05:30")
            values = item[1:6]
            if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in values):
                raise ValueError("a price or volume is not a number")
            rows.append(Candle(when.astimezone(INDIA), *map(float, values)))
        except ValueError as error:
            unreadable.append((number, str(error)))
    return Loaded(sorted(rows, key=lambda c: c.time), unreadable)


def request_history(token: AccessToken, url: str, *, send=send_over_https, wait=time.sleep,
                    attempts: int = 3, timeout: float = 30) -> bytes:
    """One history request. Waits and retries only when Upstox is busy or the connection fails."""
    if not url.startswith(HISTORY_ADDRESS):
        raise SourceError("refused: this downloader may only ask for price history")
    headers = {"Accept": "application/json", "Content-Type": "application/json", "Authorization": token.header()}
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
                if token.hide_in(body.decode("utf-8", "replace")) != body.decode("utf-8", "replace"):
                    raise SourceError("the reply contains the token: not saved")
                return body
            text = token.hide_in(body[:300].decode("utf-8", "replace"))
            if status in (401, 403):
                raise TokenRejected(f"Upstox refused the request ({status}). Check the token. Reply: {text}")
            problem = f"Upstox replied {status}: {text}"
            if status != 429 and status < 500:
                raise SourceError(problem)
        if attempt < attempts:
            wait(5 * attempt)
    raise SourceError(f"gave up after {attempts} attempts: {problem}")
