"""
ipo_news.py

WHAT IT DOES : For each open or coming IPO, reads the latest news headlines about it from the Google News RSS search
               (titles and links only, no key), keeps the newest 8 from the last 30 days with their source and time,
               and notes what the headlines say about the price band and subscription.
WHY NEEDED   : The owner wants the IPO panel to show news while trading, from online sources (2 Dec 2026).
               Rules: docs/IPO_ANALYSIS_PLAN.md section 10, same feed kind as docs/NEWS_PLAN.md.
CHANGE IT    : when you want more or fewer headlines, or another approved feed.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (2 Dec 2026). Reading only: news never changes a score or a rating. A price band taken from a
               headline is marked as such; a subscription figure from a headline is shown, never scored.
"""
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from abhi_trader.sources import news_feeds  # noqa: E402

GN = news_feeds.GN
KEEP = 8
NEWS_NAME = "news.json"
BAND = re.compile(r"price band[^.]{0,60}?(?:rs\.?|₹|inr)\s*([\d,]+)\s*(?:-|–|to)\s*(?:rs\.?|₹|inr)?\s*([\d,]+)", re.I)
SUBSCRIBED = re.compile(r"(?:subscribed|subscription|booked)[^.;]{0,40}?(\d+(?:\.\d+)?)\s*(?:times|x)\b"
                        r"|(\d+(?:\.\d+)?)\s*(?:times|x)\s+(?:subscri|booked)", re.I)
INDIA = timezone(timedelta(hours=5, minutes=30))


def _when(published: str) -> str:
    """' at 10:47 on 03 Dec' in India time, or '' when the headline has no time."""
    try:
        return datetime.fromisoformat(published).astimezone(INDIA).strftime(" at %H:%M on %d %b")
    except ValueError:
        return ""


def headlines(company: str, now: datetime, send=news_feeds.send_get) -> list[dict]:
    """Newest first, at most KEEP, from the last 30 days, only those naming the company."""
    status, body = send(GN + quote(f'"{company}" IPO'))
    if status != 200:
        raise news_feeds.NewsError(f"news search answered {status}")
    first_word = company.split()[0].lower()
    out = []
    for title, link, when in news_feeds.read_feed(body):
        if when is not None and now - when > timedelta(days=30):
            continue
        if first_word not in title.lower() or not link.startswith("https://"):   # never a javascript: or other link
            continue
        tone, words = news_feeds.score(title)
        source = title.rsplit(" - ", 1)[1] if " - " in title else ""
        out.append({"title": title, "link": link, "source": source, "tone": tone, "words": words,
                    "published": when.isoformat() if when else ""})
    out.sort(key=lambda h: h["published"], reverse=True)
    return out[:KEEP]


def what_news_says(items: list[dict]) -> dict:
    """{'price_band': 'Rs 625 - Rs 657', 'band_from': title, 'subscription_news': '5.2x (title)'} when stated."""
    said: dict = {}
    for h in items:                                  # newest first: the first statement found is the latest
        band = BAND.search(h["title"])
        if band and "price_band" not in said:
            low, high = (int(x.replace(",", "")) for x in band.groups())
            if 0 < low <= high:
                said["price_band"] = f"Rs {low} - Rs {high}" if low != high else f"Rs {high}"
                said["band_from"] = h["title"]
        sub = SUBSCRIBED.search(h["title"])
        if sub and "subscription_news" not in said:
            said["subscription_news"] = (f"{sub.group(1) or sub.group(2)}x{_when(h.get('published', ''))}, "
                                         f"says: {h['title']}")
    return said


def update(live: dict[str, dict], base: Path, now: datetime | None = None, send=news_feeds.send_get,
           wait=time.sleep, say=print) -> dict[str, dict]:
    """Saves data/ipo/<folder>/news.json for each IPO; returns {folder: what the news says}. A feed problem for one
    IPO keeps its last saved news and does not stop the others."""
    now = now or datetime.now(timezone.utc)
    said_all = {}
    for folder, facts in sorted(live.items()):
        company = str(facts.get("company", "")).strip()
        if not company:
            continue
        try:
            items = headlines(company, now, send)
        except (OSError, news_feeds.NewsError) as problem:
            say(f"  news: {company}: not read this time ({problem})")
            continue
        said = what_news_says(items)
        (base / folder).mkdir(parents=True, exist_ok=True)
        (base / folder / NEWS_NAME).write_text(json.dumps({"readAt": now.isoformat(timespec="seconds"),
                                                           "items": items, "says": said}, indent=1), encoding="utf-8")
        said_all[folder] = said
        wait(1)
    return said_all
