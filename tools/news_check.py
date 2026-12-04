"""
news_check.py

WHAT IT DOES : Collects headlines (src/abhi_trader/sources/news_feeds.py), then shows the NEWS VIEW: the tone of the
               relevant headlines first seen since the previous market close, counts of positive / negative /
               neutral, and the strongest headlines with the words that scored them and their tags. Each view is
               saved to data/news_live/news_views.csv so it can be scored against the day's real nature later.
WHY NEEDED   : The owner wants to see what news the tool takes and whether it works (docs/NEWS_PLAN.md).
CHANGE IT    : TONE_LINE (fixed in the plan before any result; a change needs a note there).
BUILD STAGE  : 3 (Sources) / 4 (Analysis)
STATUS       : BUILT. Shown and recorded only: it changes no day call and no situation.
RUN          : python -I tools/news_check.py        (also Live Day Check option 10, and Live Paper Day)
"""
import csv
import sys
from datetime import datetime, time, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import live_day_check as live                                               # noqa: E402
from abhi_trader.sources import news_feeds as news                         # noqa: E402

TONE_LINE = 0.15                 # tone >= +0.15 positive, <= -0.15 negative, else mixed (fixed 1 Dec 2026)
RELEVANT = ("market", "nifty", "position", "official", "global")
VIEW_FIELDS = ("made_at", "since", "headlines", "relevant", "positive", "negative", "neutral", "tone", "view",
               "position_headlines", "problems")


def folder(places) -> Path:
    return places.calls.parent.parent / "news_live"


def store(places) -> Path:
    return folder(places) / "headlines.csv"


def views_file(places) -> Path:
    return folder(places) / "news_views.csv"


def previous_close(now: datetime) -> datetime:
    """15:30 of the last weekday before today (before 15:30 today) or today (after)."""
    day = now.date()
    if now.time() < time(15, 30):
        day -= timedelta(days=1)
    while day.weekday() >= 5:
        day -= timedelta(days=1)
    return datetime.combine(day, time(15, 30), now.tzinfo)


def held(places, today) -> tuple:
    """Underlyings of open paper entries (all are NIFTY options today)."""
    path = places.calls.parent / "option_setups.csv"
    rows = live.read_rows(path)
    return ("NIFTY",) if any(r["expiry"] >= today.isoformat() for r in rows) else ()


def view(places, now: datetime, problems: dict = None) -> dict:
    since = previous_close(now)
    rows = []
    if store(places).exists():
        with open(store(places), newline="", encoding="utf-8") as h:
            rows = [r for r in csv.DictReader(h) if r["first_seen"] <= now.isoformat()
                    and since <= datetime.fromisoformat(r["published"] or r["first_seen"]) <= now]
    relevant = [r for r in rows if set(r["tags"].split()) & set(RELEVANT)]
    scored = [float(r["score"]) for r in relevant if float(r["score"]) != 0]
    tone = round(sum(scored) / len(scored), 3) if scored else 0.0
    v = "positive" if tone >= TONE_LINE else "negative" if tone <= -TONE_LINE else "mixed"
    out = {"made_at": now.isoformat(timespec="seconds"), "since": since.isoformat(timespec="minutes"),
           "headlines": len(rows), "relevant": len(relevant),
           "positive": sum(float(r["score"]) > 0 for r in relevant), "negative": sum(float(r["score"]) < 0 for r in relevant),
           "neutral": sum(float(r["score"]) == 0 for r in relevant), "tone": tone, "view": v,
           "position_headlines": sum("position" in r["tags"].split() for r in relevant),
           "problems": "; ".join(f"{k}: {t}" for k, t in (problems or {}).items())}
    live.append_row(views_file(places), VIEW_FIELDS, out)
    out["top"] = sorted((r for r in relevant if float(r["score"]) != 0),
                        key=lambda r: (-("position" in r["tags"]), -abs(float(r["score"])), r["first_seen"]))[:8]
    return out


def explain(v: dict) -> str:
    lines = [f"NEWS VIEW (shown and recorded only - it changes no call or situation): {v['view'].upper()}, "
             f"tone {v['tone']:+.2f}",
             f"  Since {v['since']}: {v['headlines']} headlines, {v['relevant']} relevant "
             f"({v['positive']} positive, {v['negative']} negative, {v['neutral']} neutral); "
             f"about our positions: {v['position_headlines']}."]
    for r in v["top"]:
        lines.append(f"  {float(r['score']):+.2f} [{r['source']}] {r['title'][:110]}")
        lines.append(f"        words: {r['words'] or '-'} | tags: {r['tags'] or '-'}")
    if v["problems"]:
        lines.append(f"  Feeds not read: {v['problems']}")
    return "\n".join(lines)


def collect_only(places, now: datetime, send=news.send_get) -> dict:
    """Reads the feeds and saves new headlines, without making the news view (used by the 24-hour watcher)."""
    return news.collect(store(places), now, send=send, held=held(places, now.date()))


def run(places, now: datetime, send=news.send_get) -> str:
    got = collect_only(places, now, send)
    return explain(view(places, now, got["problems"])) + f"\n  New headlines this time: {len(got['new'])}."


if __name__ == "__main__":
    print(run(live.Places(), datetime.now(live.INDIA)))
