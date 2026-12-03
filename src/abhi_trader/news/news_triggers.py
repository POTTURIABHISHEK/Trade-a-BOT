"""
news_triggers.py

WHAT IT DOES : Decides, without any AI and at no cost, whether the saved headlines hold something HIGH IMPACT. Only
               then is Gemini asked (owner, 3 Dec 2026: "when high impact is there, then only trigger the Gemini key").
               Two kinds of trigger:
               - MARKET (NIFTY trades): a relevant headline since the previous close that names a high-impact event
                 and is strongly worded (score +-0.5 or beyond), or comes from an official feed (RBI, SEBI);
               - SHARE (long-term buys): a headline about that share in the last 30 days that names a serious event
                 (fraud, raid, default, insolvency, auditor or CFO quits, pledge invoked, SEBI order, ...).
WHY NEEDED   : AI runs only when triggered (docs/ARCHITECTURE.md section 12); quiet days cost nothing.
CHANGE IT    : the word lists below (note the change in docs/NEWS_PLAN.md).
BUILD STAGE  : 7 (News and AI)
STATUS       : BUILT (3 Dec 2026), tested with made-up headlines.
"""
import csv
import re
from datetime import datetime, timedelta
from pathlib import Path

STRONG = 0.5
SHARE_DAYS = 30
RELEVANT = ("market", "nifty", "position", "official", "global")
MARKET_EVENT = re.compile(
    r"crash|plunge|tumble|sell-?off|circuit|bloodbath|meltdown|rate (hike|cut)|repo|policy rate|emergency|\bwar\b|"
    r"attack|terror|sanction|tariff|budget|recession|default|lockdown|pandemic|election result|downgrade|"
    r"sebi (order|bans|curbs|restricts)|trading halt|halted|f&o (ban|curbs|rules)|stt|capital gains tax|"
    r"record high|all-time high|biggest (fall|gain|jump|drop)|\bfed\b", re.I)
SHARE_EVENT = re.compile(
    r"\bfraud|\braid(s|ed)?\b|\bdefault(s|ed)?\b|insolvency|\bnclt\b|auditor (resign|quits)|cfo (resign|quits)|"
    r"ceo (resign|quits)|pledge(d)? (shares )?invoked|invocation of pledge|downgrade|"
    r"sebi (order|bans|penalty|penalises|penalizes)|forensic audit|money laundering|\bed (raid|probe|searches)|"
    r"accounting (lapse|irregularit)|whistle-?blower|show.cause notice|licen[cs]e (cancel|suspend)", re.I)


def read(path: Path) -> list:
    if not Path(path).is_file():
        return []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def _when(row: dict, now: datetime):
    try:
        when = datetime.fromisoformat(row.get("published") or row["first_seen"])
    except (KeyError, ValueError, TypeError):
        return None
    return when.replace(tzinfo=now.tzinfo) if when.tzinfo is None and now.tzinfo else when


def _score(row: dict) -> float:
    try:
        return float(row.get("score") or 0)
    except ValueError:
        return 0.0


def market(rows: list, since: datetime, now: datetime) -> list:
    """Headlines since `since` that are high impact for the market, each with the reason it triggered."""
    out = []
    for r in rows:
        when, tags = _when(r, now), set(str(r.get("tags", "")).split())
        if when is None or not (since <= when <= now) or str(r.get("first_seen", "")) > now.isoformat():
            continue
        found = MARKET_EVENT.search(r.get("title", ""))
        if not (tags & set(RELEVANT)) or not found:
            continue
        if r.get("kind") == "official" or abs(_score(r)) >= STRONG:
            why = "official feed" if r.get("kind") == "official" else f"strong wording ({_score(r):+.2f})"
            out.append({**r, "trigger": f"'{found.group(0)}', {why}"})
    return out


def share(rows: list, symbol: str, now: datetime, days: int = SHARE_DAYS) -> list:
    """Headlines about one share in the last `days` days that name a serious event."""
    since, out = now - timedelta(days=days), []
    for r in rows:
        when = _when(r, now)
        if when is None or not (since <= when <= now) or f"stock:{symbol}" not in str(r.get("tags", "")).split():
            continue
        found = SHARE_EVENT.search(r.get("title", ""))
        if found:
            out.append({**r, "trigger": f"'{found.group(0)}'"})
    return out
