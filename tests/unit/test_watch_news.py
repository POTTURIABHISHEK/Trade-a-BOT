"""Checks the 24-hour news watcher: how often it reads, that a failure never stops it, that its status file tells the
truth, and that two collectors at once never save one headline twice. Uses pretend feeds and a pretend clock."""
import csv
import json
import os
import threading
import time
from datetime import datetime, timedelta

import pytest

from abhi_trader.dashboard.controls import Controls
from abhi_trader.news import watch_news as watch
from abhi_trader.shared.clock import INDIA
from abhi_trader.sources import news_feeds as news

FEED = b"<rss><channel><item><title>Nifty gains on strong inflows</title><link>http://x/1</link></item></channel></rss>"
MONDAY_10 = datetime(2026, 12, 7, 10, 0, tzinfo=INDIA)          # a weekday inside the fast hours
SETTINGS = watch.load_settings()


def test_the_default_settings_are_read_and_kept_inside_their_limits(tmp_path):
    assert (SETTINGS["fast_minutes"], SETTINGS["slow_minutes"]) == (5, 30)
    path = tmp_path / "s.toml"
    path.write_text("fast_minutes = 1\nslow_minutes = 9999\n", encoding="utf-8")
    low = watch.load_settings(path)
    assert (low["fast_minutes"], low["slow_minutes"]) == (5, 120)               # never faster than 5, never slower than 120
    path.write_text('fast_minutes = "soon"\nslow_minutes = 2\nfast_from = "late"\n', encoding="utf-8")
    odd = watch.load_settings(path)
    assert odd["fast_minutes"] == 5 and odd["slow_minutes"] == 5 and odd["fast_from"].hour == 8
    assert watch.load_settings(tmp_path / "missing.toml")["fast_minutes"] == 5   # no file: the defaults
    path.write_text("not [valid", encoding="utf-8")
    assert watch.load_settings(path)["slow_minutes"] == 30


def test_it_reads_often_on_market_days_and_less_often_otherwise():
    at = lambda day, hour, minute=0: datetime(2026, 12, day, hour, minute, tzinfo=INDIA)         # noqa: E731
    assert watch.interval_minutes(at(7, 10), SETTINGS) == 5          # Monday 10:00
    assert watch.interval_minutes(at(7, 8), SETTINGS) == 5           # the fast window starts at 08:00
    assert watch.interval_minutes(at(7, 16, 30), SETTINGS) == 5
    assert watch.interval_minutes(at(7, 16, 31), SETTINGS) == 30
    assert watch.interval_minutes(at(7, 3), SETTINGS) == 30          # night
    assert watch.interval_minutes(at(5, 10), SETTINGS) == 30         # Saturday
    assert watch.interval_minutes(at(6, 10), SETTINGS) == 30         # Sunday


def collector(news_count=2, problems=None):
    return lambda now: {"new": [{}] * news_count, "problems": problems or {}}


def test_a_round_writes_the_truth_to_the_state_file(tmp_path):
    state_file = tmp_path / "watch_state.json"
    state = watch.run_once(collector(3, {"RBI": "replied 503"}), MONDAY_10, state_file, 11, 5)
    saved = json.loads(state_file.read_text(encoding="utf-8"))
    assert saved == state
    assert saved["new_last"] == 3 and saved["new_today"] == 3 and saved["feeds_failed"] == 1 and saved["feeds_total"] == 11
    assert saved["last_success"] == saved["last_attempt"] == "2026-12-07T10:00:00+05:30" and saved["problems"] == {"RBI": "replied 503"}
    later = watch.run_once(collector(2), MONDAY_10 + timedelta(minutes=5), state_file, 11, 5)
    assert later["new_today"] == 5                                   # adds up through the day
    nextday = watch.run_once(collector(1), MONDAY_10 + timedelta(days=1), state_file, 11, 5)
    assert nextday["new_today"] == 1                                 # and starts again the next day


def test_when_every_feed_fails_the_last_success_is_not_moved(tmp_path):
    state_file = tmp_path / "watch_state.json"
    watch.run_once(collector(1), MONDAY_10, state_file, 2, 5)
    bad = {f"feed{i}": "connection failed" for i in range(2)}
    state = watch.run_once(collector(0, bad), MONDAY_10 + timedelta(minutes=5), state_file, 2, 5)
    assert state["feeds_failed"] == 2 and state["last_success"] == "2026-12-07T10:00:00+05:30"
    assert state["last_attempt"] == "2026-12-07T10:05:00+05:30"


def test_an_error_inside_the_collector_never_stops_the_watcher(tmp_path):
    def broken(now):
        raise RuntimeError("secret detail that must not be saved")
    state = watch.run_once(broken, MONDAY_10, tmp_path / "s.json", 11, 5)
    assert state["feeds_failed"] == 11 and state["problems"] == {"watcher": "RuntimeError"}
    assert "secret" not in (tmp_path / "s.json").read_text(encoding="utf-8")
    assert watch.run_once(broken, MONDAY_10, tmp_path / "no_such_folder" / ".." / "x" / "s.json", 11, 5)["new_last"] == 0


def test_the_loop_reads_again_and_again_with_the_right_waits(tmp_path):
    clock_values = iter([MONDAY_10, MONDAY_10.replace(hour=17), MONDAY_10.replace(hour=17, minute=30)])
    waits, calls = [], []
    watch.keep_collecting(lambda now: (calls.append(now), {"new": [], "problems": {}})[1], tmp_path / "s.json", 11, SETTINGS,
                          clock=lambda: next(clock_values), sleep=waits.append, rounds=3)
    assert len(calls) == 3 and waits == [5 * 60, 30 * 60]            # fast at 10:00, slow at 17:00; none after the last round
    assert json.loads((tmp_path / "s.json").read_text(encoding="utf-8"))["interval_minutes"] == 30


def test_the_loop_survives_a_collector_that_keeps_failing(tmp_path):
    calls = []

    def broken(now):
        calls.append(1)
        raise OSError("no network")
    watch.keep_collecting(broken, tmp_path / "s.json", 11, SETTINGS, clock=lambda: MONDAY_10, sleep=lambda s: None, rounds=4)
    assert len(calls) == 4


def test_the_dashboard_reads_the_state_file(tmp_path):
    controls = Controls(tmp_path)
    assert controls.news_watch() is None and controls.status()["newsWatch"] is None          # not running: unknown, not fine
    watch.run_once(collector(2), MONDAY_10, tmp_path / "data" / "news_live" / "watch_state.json", 11, 5)
    assert controls.status()["newsWatch"]["new_last"] == 2
    (tmp_path / "data" / "news_live" / "watch_state.json").write_text("[1]", encoding="utf-8")
    assert controls.news_watch() is None                              # a damaged file is not shown as a state


def feed_send(url):
    return 200, FEED


FEEDS = (("A", "u", "media"),)


def test_two_collectors_at_the_same_time_never_save_a_headline_twice(tmp_path):
    store = tmp_path / "headlines.csv"
    slow = lambda url: (time.sleep(0.05), (200, FEED))[1]              # noqa: E731  the feeds are read at the same moment
    results = []
    threads = [threading.Thread(target=lambda: results.append(news.collect(store, MONDAY_10, send=slow, feeds=FEEDS)))
               for _ in range(6)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    with open(store, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 1 and sum(len(r["new"]) for r in results) == 1
    assert not store.with_name("headlines.csv.lock").exists()           # the lock is always released


def test_a_lock_left_by_a_dead_program_is_taken_over(tmp_path):
    store = tmp_path / "headlines.csv"
    lock = store.with_name("headlines.csv.lock")
    lock.write_text("", encoding="utf-8")
    old = time.time() - 600
    os.utime(lock, (old, old))
    assert len(news.collect(store, MONDAY_10, send=feed_send, feeds=FEEDS)["new"]) == 1


def test_a_busy_file_is_reported_not_crashed_on(tmp_path, monkeypatch):
    store = tmp_path / "headlines.csv"
    store.with_name("headlines.csv.lock").write_text("", encoding="utf-8")        # a fresh lock held by someone else

    @news.contextmanager
    def impatient(path, wait=0.3, stale=120.0):
        with pytest.MonkeyPatch.context() as inner:
            inner.setattr(news.time, "monotonic", iter([0, 0, 99, 99]).__next__)
            inner.setattr(news.time, "sleep", lambda s: None)
            with original(path, wait, stale):
                yield
    original = news.locked
    monkeypatch.setattr(news, "locked", impatient)
    got = news.collect(store, MONDAY_10, send=feed_send, feeds=FEEDS)
    assert got["new"] == [] and "busy" in got["problems"]["headline file"]
    assert not store.exists()                                                   # nothing half-written
