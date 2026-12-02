"""
news_factors.py

WHAT IT DOES : Works out two news factors of a share from the saved, already-scored headlines (news tone over 90 days,
               and serious-event warnings), quoting the headlines used.
WHY NEEDED   : News about a company is one of the long-term deciding factors the owner asked for.
CHANGE IT    : only by changing docs/LONG_TERM_FACTORS_PLAN.md section 5 first.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT, tested with made-up headlines. Headlines are saved only from 1 Dec 2026, so most shares have none.

Uses the headline's first_seen time, so nothing seen after the as-of day is used.
"""
import csv
import re
from datetime import date, datetime, timedelta
from pathlib import Path

from technical_factors import AGAINST, NEUTRAL, NOT_KNOWN, SUPPORTS, factor

GROUP = "news"
DAYS, FEWEST = 90, 3
SOURCE = "saved headlines (data/news_live/headlines.csv), scored as in NEWS_PLAN.md"
WARNING = re.compile(
    r"\bfraud|\braid(s|ed)?\b|\bdefault(s|ed)?\b|insolvency|\bnclt\b|auditor (resign|quits)|cfo (resign|quits)|"
    r"pledge(d)? (shares )?invoked|invocation of pledge|downgrade|sebi (order|bans|penalty|penalises|penalizes)|"
    r"forensic audit|money laundering|\bed (raid|probe|searches)", re.I)


def read_headlines(path: Path) -> dict:
    """{SYMBOL: [(first_seen date, score, title, source, link)]}."""
    out = {}
    if not path.is_file():
        return out
    with open(path, newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            try:
                seen = datetime.fromisoformat(row["first_seen"]).date()
                score = float(row["score"])
            except (KeyError, ValueError, TypeError):
                continue
            for tag in (row.get("tags") or "").split():
                if tag.startswith("stock:"):
                    out.setdefault(tag[6:].upper(), []).append(
                        (seen, score, row.get("title", ""), row.get("source", ""), row.get("link", "")))
    return out


def _item(h) -> dict:
    return {"day": h[0].isoformat(), "score": h[1], "text": h[2], "source": h[3]}


def all_factors(items: list, as_of: date) -> list:
    since = as_of - timedelta(days=DAYS)
    recent = sorted((h for h in items if since < h[0] <= as_of), key=lambda h: h[0], reverse=True)
    out = []
    if len(recent) < FEWEST:
        out.append(factor("newsTone", "News tone (90 days)", None, NOT_KNOWN,
                          f"{len(recent)} headline(s) about this share in 90 days; {FEWEST} needed", group=GROUP,
                          source=SOURCE))
    else:
        x = sum(h[1] for h in recent) / len(recent)
        s = SUPPORTS if x >= 0.3 else AGAINST if x <= -0.3 else NEUTRAL
        f = factor("newsTone", "News tone (90 days)", round(x, 4), s, f"average score of {len(recent)} headlines",
                   f"{x:+.2f}", group=GROUP, source=SOURCE)
        f["quotes"] = {"positive": [_item(h) for h in recent if h[1] > 0][:3],
                       "caution": [_item(h) for h in recent if h[1] < 0][:3]}
        out.append(f)
    warned = [h for h in recent if WARNING.search(h[2])]
    if not recent:
        out.append(factor("newsWarnings", "Serious-event news", None, NOT_KNOWN, "no saved headline in 90 days",
                          group=GROUP, source=SOURCE))
    elif warned:
        f = factor("newsWarnings", "Serious-event news", len(warned), AGAINST,
                   f"{len(warned)} headline(s) with a serious-event word", f"{len(warned)}", group=GROUP, source=SOURCE)
        f["quotes"] = {"positive": [], "caution": [_item(h) for h in warned[:3]]}
        out.append(f)
    else:
        out.append(factor("newsWarnings", "Serious-event news", 0, NEUTRAL,
                          f"none in {len(recent)} saved headline(s)", "none", group=GROUP, source=SOURCE))
    return out
