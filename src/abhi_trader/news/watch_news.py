"""
watch_news.py

WHAT IT DOES : Collects news continuously and removes repeats: every few minutes on market days and every half hour
               at other times (config/news_watch.toml) it reads the approved RSS feeds and saves each new headline
               once. After every round it writes data/news_live/watch_state.json (when it last read the feeds, how
               many were new, which feeds failed), so the System screen can say whether news is really being collected.
               A feed that fails, or any error, never stops the loop.
WHY NEEDED   : News must be ready before an urgent decision (owner, 4 Dec 2026: collect around the clock, not only at
               the paper checks). It uses no AI and costs nothing; Gemini is still asked only on a high-impact trigger.
CHANGE IT    : how often, in config/news_watch.toml; which feeds, in sources/news_feeds.py.
BUILD STAGE  : 7 (News and AI)
STATUS       : BUILT (4 Dec 2026), tested with pretend feeds and a pretend clock. Collecting only: it changes no
               decision and sends no order. Started by deploy/aws/serve.py on the server.

The loop is meant for a background thread; `rounds` limits it in tests.
"""
import json
import os
import time
import tomllib
from datetime import datetime, time as dtime
from pathlib import Path

from ..shared.clock import INDIA

CONFIG = Path(__file__).resolve().parents[3] / "config" / "news_watch.toml"
STATE_NAME = "watch_state.json"
DEFAULTS = {"fast_minutes": 5, "slow_minutes": 30, "fast_from": "08:00", "fast_to": "16:30"}
LEAST_MINUTES, MOST_MINUTES = 5, 120                    # never faster than the sites can take, never so slow it is useless


def _minutes(value, fallback: int) -> int:
    try:
        return min(max(int(value), LEAST_MINUTES), MOST_MINUTES)
    except (TypeError, ValueError):
        return fallback


def _clock_time(value, fallback: str) -> dtime:
    try:
        return dtime.fromisoformat(str(value))
    except ValueError:
        return dtime.fromisoformat(fallback)


def load_settings(path: Path = CONFIG) -> dict:
    """The settings with every number kept inside its limits; a missing or damaged file gives the defaults."""
    try:
        raw = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, tomllib.TOMLDecodeError):
        raw = {}
    fast = _minutes(raw.get("fast_minutes", DEFAULTS["fast_minutes"]), DEFAULTS["fast_minutes"])
    slow = max(fast, _minutes(raw.get("slow_minutes", DEFAULTS["slow_minutes"]), DEFAULTS["slow_minutes"]))
    return {"fast_minutes": fast, "slow_minutes": slow,
            "fast_from": _clock_time(raw.get("fast_from"), DEFAULTS["fast_from"]),
            "fast_to": _clock_time(raw.get("fast_to"), DEFAULTS["fast_to"])}


def interval_minutes(now: datetime, settings: dict) -> int:
    """The wait before the next round: fast on weekdays inside the fast hours, slow otherwise."""
    fast = now.weekday() < 5 and settings["fast_from"] <= now.timetz().replace(tzinfo=None) <= settings["fast_to"]
    return settings["fast_minutes"] if fast else settings["slow_minutes"]


def read_state(path: Path) -> dict | None:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def write_state(path: Path, state: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".new")
    temporary.write_text(json.dumps(state), encoding="utf-8")
    os.replace(temporary, path)                          # appears all at once


def run_once(collect, now: datetime, state_file: Path, feed_count: int, minutes: int = 0) -> dict:
    """One round. `collect(now)` returns {"new": [...], "problems": {feed: text}}. Never raises."""
    try:
        got = collect(now)
        problems, new = dict(got.get("problems") or {}), len(got.get("new") or [])
        failed = min(len(problems), feed_count)
    except Exception as error:                           # the loop must survive anything
        problems, new, failed = {"watcher": f"{type(error).__name__}"}, 0, feed_count
    before = read_state(state_file) or {}
    today = now.date().isoformat()
    ok_now = failed < feed_count
    state = {"last_attempt": now.isoformat(timespec="seconds"),
             "last_success": now.isoformat(timespec="seconds") if ok_now else before.get("last_success"),
             "new_last": new, "today": today,
             "new_today": (before.get("new_today", 0) if before.get("today") == today else 0) + new,
             "feeds_total": feed_count, "feeds_failed": failed,
             "problems": {str(k)[:60]: str(v)[:120] for k, v in list(problems.items())[:12]},
             "interval_minutes": minutes}
    try:
        write_state(state_file, state)
    except OSError:
        pass                                             # the headlines are saved; only the status note is missing
    return state


def keep_collecting(collect, state_file: Path, feed_count: int, settings: dict | None = None, clock=None,
                    sleep=time.sleep, rounds: int | None = None) -> None:
    """Reads the feeds now, then again and again, for ever (meant for a background thread)."""
    settings = settings or load_settings()
    clock = clock or (lambda: datetime.now(INDIA))
    while rounds is None or rounds > 0:
        now = clock()
        wait = interval_minutes(now, settings)
        run_once(collect, now, state_file, feed_count, wait)
        if rounds is not None:
            rounds -= 1
            if rounds <= 0:
                break
        sleep(wait * 60)
