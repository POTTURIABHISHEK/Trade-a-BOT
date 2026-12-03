"""
answer_formats.py

WHAT IT DOES : Defines the exact shape of Gemini's news answer and turns a raw answer into a checked one: only known
               fields, only allowed words, only authorised sources, and each event marked AUTHENTIC or not by code
               (never by the AI).
WHY NEEDED   : Badly formed answers must be rejected; the AI must not be able to mark its own claim as confirmed.
CHANGE IT    : when you want to add or remove a field in the AI answer (and the prompt in news/analyse_news.py).
BUILD STAGE  : 7 (News and AI)
STATUS       : BUILT (3 Dec 2026), tested.
"""
from abhi_trader.news import check_authenticity as auth

DIRECTIONS = ("positive", "negative", "unclear")
IMPACTS = ("high", "medium", "low")
SHAPE = """{"events": [{"what": "one plain sentence: what happened", "affects": "NIFTY or the NSE symbol",
"direction": "positive or negative or unclear (for the price of what it affects)", "impact": "high or medium or low",
"time": "when it was published, India time", "sources": ["full https address of each authorised page"]}],
"unconfirmed": ["points seen only in one press report or in no authorised source"],
"missing": "what could not be found"}"""


class FormatError(Exception):
    pass


def _text(value, most=300) -> str:
    return " ".join(value.split())[:most] if isinstance(value, str) else ""


def check_news(raw: dict, lists: dict | None = None, searched=None, supplied=()) -> dict:
    """The checked answer. Raises FormatError when it has no events list."""
    if not isinstance(raw, dict) or not isinstance(raw.get("events"), list):
        raise FormatError("the answer has no events list")
    lists = lists or auth.load()
    events = []
    for e in raw["events"][:20]:
        if not isinstance(e, dict) or not _text(e.get("what")):
            continue
        direction, impact = _text(e.get("direction"), 10).lower(), _text(e.get("impact"), 10).lower()
        sources = auth.keep_authorised(e.get("sources"), lists, searched, supplied)
        ok, why = auth.is_authentic(sources, lists)
        events.append({"what": _text(e.get("what")), "affects": _text(e.get("affects"), 40).upper() or "NIFTY",
                       "direction": direction if direction in DIRECTIONS else "unclear",
                       "impact": impact if impact in IMPACTS else "low", "time": _text(e.get("time"), 40),
                       "sources": sources, "authentic": ok, "why": why})
    unconfirmed = [_text(u) for u in raw.get("unconfirmed", []) if _text(u)][:10] \
        if isinstance(raw.get("unconfirmed"), list) else []
    return {"events": events, "unconfirmed": unconfirmed, "missing": _text(raw.get("missing"))}
