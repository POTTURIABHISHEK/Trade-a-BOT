"""
news_feeds.py

WHAT IT DOES : Gets headlines from approved RSS feeds (titles and links only, GET without any key), scores each one
               from -1 to +1 with a fixed word list, and says why it matters (tags). Every headline is kept once with
               the time the tool first saw it, the words that gave its score and its tags, so what the tool "took"
               can always be read back.
WHY NEEDED   : The owner wants news in the system (docs/NEWS_PLAN.md). It is shown and recorded; it changes no
               decision until it passes the test in that plan.
CHANGE IT    : FEEDS to add or remove a source; POSITIVE / NEGATIVE to change the word lists (a change makes old and
               new scores differ: note it in docs/NEWS_PLAN.md).
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT (1 Dec 2026), tested with made-up feeds; the feeds answered a manual check on 1 Dec 2026.
               Personal use only. Reuse terms of RBI / SEBI feeds not yet read.
"""
import csv
import html
import json
import os
import re
import time
import urllib.request
from contextlib import contextmanager
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[3]
AGENT = "news-reader/1"                       # carries no personal details
LARGEST = 3_000_000
GN = "https://news.google.com/rss/search?hl=en-IN&gl=IN&ceid=IN:en&q="
FEEDS = (   # name, address, kind
    ("ET Markets", "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms", "media"),
    ("ET Stocks", "https://economictimes.indiatimes.com/markets/stocks/rssfeeds/2146842.cms", "media"),
    ("Mint", "https://www.livemint.com/rss/markets", "media"),
    ("NDTV Profit", "https://feeds.feedburner.com/ndtvprofit-latest", "media"),
    ("BusinessLine", "https://www.thehindubusinessline.com/markets/feeder/default.rss", "media"),
    ("Business Standard", "https://www.business-standard.com/rss/markets-106.rss", "media"),
    ("Google India markets", GN + "Sensex%20OR%20Nifty", "media"),
    ("Google global markets", GN + "global%20markets%20stocks", "global"),
    ("Google global cues", GN + "%22GIFT%20Nifty%22%20OR%20%22Wall%20Street%22%20OR%20%22crude%20oil%22%20OR%20rupee",
     "global"),
    ("RBI", "https://www.rbi.org.in/pressreleases_rss.xml", "official"),
    ("SEBI", "https://www.sebi.gov.in/sebirss.xml", "official"),
)
FIELDS = ("first_seen", "published", "source", "kind", "title", "link", "score", "words", "tags")

POSITIVE = ("surge", "surges", "surged", "rally", "rallies", "rallied", "gain", "gains", "gained", "jump", "jumps",
            "jumped", "rise", "rises", "rose", "soar", "soars", "soared", "record high", "all-time high", "upbeat",
            "bullish", "upgrade", "upgrades", "beats", "strong", "recovery", "rebound", "rebounds", "boost", "boosts",
            "inflows", "rate cut", "cools", "eases", "optimism", "higher", "green", "outperform", "buy")
NEGATIVE = ("fall", "falls", "fell", "drop", "drops", "dropped", "slump", "slumps", "crash", "crashes", "plunge",
            "plunges", "plunged", "tumble", "tumbles", "decline", "declines", "slide", "slides", "sell-off", "selloff",
            "bearish", "downgrade", "downgrades", "weak", "losses", "outflows", "fear", "fears", "worry", "worries",
            "concern", "concerns", "tension", "tensions", "war", "rate hike", "misses", "lower", "red", "slips",
            "sink", "sinks", "sell", "volatile", "slowdown", "recession", "tariff", "tariffs")
MARKET_WORDS = ("sensex", "nifty", "stock market", "stocks", "shares", "equities", "markets", "rbi", "repo", "fed",
                "inflation", "gdp", "crude", "rupee", "fii", "fpi", "dii", "bond", "yield", "ipo", "sebi")
GLOBAL_WORDS = ("wall street", "dow", "nasdaq", "s&p", "nikkei", "hang seng", "gift nifty", "crude", "brent", "dollar",
                "treasury", "fed", "china", "us ")


class NewsError(Exception):
    pass


def _pattern(words):
    return re.compile(r"(?<![a-z])(" + "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True)) + r")(?![a-z])")


_POS, _NEG = _pattern(POSITIVE), _pattern(NEGATIVE)
_MARKET, _GLOBAL = _pattern(MARKET_WORDS), _pattern(w.strip() for w in GLOBAL_WORDS)


def score(title: str) -> tuple:
    """(score -1..+1, matched words). Score = (positive - negative) / (positive + negative); 0 when none match."""
    t = title.lower()
    pos, neg = _POS.findall(t), _NEG.findall(t)
    s = (len(pos) - len(neg)) / (len(pos) + len(neg)) if pos or neg else 0.0
    return round(s, 3), [f"+{w}" for w in pos] + [f"-{w}" for w in neg]


def company_names(path: Path = ROOT / "data" / "news_history" / "stock_symbol_to_company_name.json") -> dict:
    try:
        return {s: n for s, n in json.loads(path.read_text(encoding="utf-8")).items() if isinstance(n, str) and n}
    except (OSError, ValueError):
        return {}


def tags(title: str, kind: str, names: dict, held: tuple = ()) -> list:
    """Why a headline matters: market, nifty, stock:<SYMBOL>, position, official, global."""
    t, out = title.lower(), []
    if _MARKET.search(t):
        out.append("market")
    if "nifty" in t:
        out.append("nifty")
    for symbol, name in names.items():
        short = name.lower().replace(" limited", "").replace(" ltd", "").strip()
        if len(short) >= 4 and re.search(r"(?<![a-z])" + re.escape(short) + r"(?![a-z])", t):
            out.append(f"stock:{symbol}")
    if any(h.lower() in t for h in held) or ("nifty" in t and any(h.upper() == "NIFTY" for h in held)):
        out.append("position")
    if kind == "official":
        out.append("official")
    if kind == "global" or _GLOBAL.search(t):
        out.append("global")
    return out


def send_get(url: str, timeout: float = 30):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "application/rss+xml, */*"})
    with urllib.request.urlopen(request, timeout=timeout) as reply:
        return reply.status, reply.read(LARGEST + 1)


def read_feed(body: bytes) -> list:
    """[(title, link, published datetime or None)]. Refuses documents with DOCTYPE / ENTITY declarations."""
    if len(body) > LARGEST:
        raise NewsError("the feed is far larger than expected")
    head = body[:4000].upper()
    if b"<!DOCTYPE" in head or b"<!ENTITY" in body.upper():
        raise NewsError("the feed declares a DOCTYPE or ENTITY: not read")
    try:
        root = ElementTree.fromstring(body)
    except ElementTree.ParseError:
        raise NewsError("the feed is not readable XML") from None
    out = []
    for item in root.iter("item"):
        title = " ".join(html.unescape(item.findtext("title") or "").split())
        if not title:
            continue
        when = None
        try:
            when = parsedate_to_datetime(item.findtext("pubDate") or "")
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
        except (TypeError, ValueError, IndexError):
            when = None
        out.append((title, (item.findtext("link") or "").strip(), when))
    return out


@contextmanager
def locked(store: Path, wait: float = 30.0, stale: float = 120.0):
    """One writer at a time for the headline file (the 24-hour watcher and Live Paper Day both collect). A lock left by
    a program that died is taken over after `stale` seconds. Raises NewsError if it stays busy for `wait` seconds."""
    lock = store.with_name(store.name + ".lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + wait
    while True:
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime > stale:
                    lock.unlink(missing_ok=True)
                    continue
            except OSError:
                pass
            if time.monotonic() > deadline:
                raise NewsError("the headline file is busy") from None
            time.sleep(0.2)
    try:
        yield
    finally:
        lock.unlink(missing_ok=True)


def collect(store: Path, now: datetime, *, send=send_get, held: tuple = (), feeds=FEEDS) -> dict:
    """Reads every feed once; saves headlines not seen before. Returns {"new": [...], "problems": {source: text}}.
    The feeds are read first; the saved headlines are read and added to under a lock, so two collectors at the same
    time cannot save one headline twice."""
    names, new, problems, fetched = company_names(), [], {}, []
    for source, url, kind in feeds:
        try:
            status, body = send(url)
            if status != 200:
                raise NewsError(f"replied {status}")
            items = read_feed(body)
        except NewsError as error:
            problems[source] = str(error)
            continue
        except Exception as error:                                   # network: only the kind of failure
            problems[source] = f"connection failed ({type(error).__name__})"
            continue
        fetched.append((source, kind, items))
    try:
        with locked(store):
            seen = set()
            if store.exists():
                with open(store, newline="", encoding="utf-8") as h:
                    seen = {(r["source"], r["title"]) for r in csv.DictReader(h)}
            for source, kind, items in fetched:
                for title, link, when in items:
                    if (source, title) in seen:
                        continue
                    seen.add((source, title))
                    s, words = score(title)
                    new.append({"first_seen": now.isoformat(timespec="seconds"),
                                "published": when.isoformat(timespec="seconds") if when else "", "source": source,
                                "kind": kind, "title": title, "link": link, "score": s, "words": " ".join(words),
                                "tags": " ".join(tags(title, kind, names, held))})
            if new:
                fresh = not store.exists()
                with open(store, "a", newline="", encoding="utf-8") as h:
                    w = csv.DictWriter(h, fieldnames=FIELDS)
                    if fresh:
                        w.writeheader()
                    w.writerows(new)
    except NewsError as error:                                       # nothing was saved: say so, do not crash the caller
        return {"new": [], "problems": {**problems, "headline file": str(error)}}
    return {"new": new, "problems": problems}
