"""News segment (news_feeds.py, tools/news_check.py): reading, scoring, tags, first-seen, view. No network."""
import sys
from datetime import datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import live_day_check as live                                                 # noqa: E402
import news_check                                                             # noqa: E402
from abhi_trader.sources import news_feeds as news                           # noqa: E402

NOW = datetime(2026, 12, 1, 9, 5, tzinfo=live.INDIA)


def feed(*items):
    body = "".join(f"<item><title>{t}</title><link>https://x/{i}</link><pubDate>{d}</pubDate></item>"
                   for i, (t, d) in enumerate(items))
    return f'<?xml version="1.0"?><rss><channel>{body}</channel></rss>'.encode()


def test_score_shows_its_words():
    assert news.score("Sensex surges 800 pts, Nifty jumps") == (1.0, ["+surges", "+jumps"])
    assert news.score("Nifty falls as FPI outflows rise")[0] == pytest.approx(-0.333, abs=0.001)
    assert news.score("RBI policy meeting today") == (0.0, [])


def test_tags_say_why_it_matters():
    names = {"INFY": "Infosys Limited"}
    assert news.tags("Infosys shares rise; Nifty IT up", "media", names, ("NIFTY",)) == ["market", "nifty", "stock:INFY",
                                                                                       "position"]
    assert "official" in news.tags("Press release", "official", names)
    assert "global" in news.tags("Wall Street ends higher", "media", names)


def test_feed_reading_refuses_entities_and_unescapes():
    items = news.read_feed(feed(("S&amp;P 500 gains", "Tue, 01 Dec 2026 02:00:00 GMT")))
    assert items[0][0] == "S&P 500 gains" and items[0][2].hour == 2
    with pytest.raises(news.NewsError):
        news.read_feed(b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "b">]><rss></rss>')


def test_collect_keeps_each_headline_once_with_first_seen(tmp_path):
    store = tmp_path / "h.csv"
    body = feed(("Nifty rallies to record high", "Tue, 01 Dec 2026 03:00:00 GMT"))
    feeds = (("A", "u1", "media"), ("B", "u2", "media"))
    send = lambda url: (200, body) if url == "u1" else (500, b"")             # noqa: E731
    got = news.collect(store, NOW, send=send, feeds=feeds)
    assert len(got["new"]) == 1 and got["problems"] == {"B": "replied 500"}
    assert got["new"][0]["first_seen"] == NOW.isoformat(timespec="seconds") and "+rallies" in got["new"][0]["words"]
    assert news.collect(store, NOW, send=send, feeds=feeds)["new"] == []


def test_view_uses_only_news_since_the_previous_close(tmp_path):
    places = live.Places(tmp_path)
    body = feed(("Sensex crashes, Nifty plunges", "Mon, 30 Nov 2026 12:00:00 GMT"),     # 17:30 India: after close
                ("Nifty falls in early trade", "Mon, 30 Nov 2026 05:00:00 GMT"),        # 10:30 India: before
                ("Wall Street gains, Nasdaq surges", "Tue, 01 Dec 2026 01:00:00 GMT"))
    news.collect(news_check.store(places), NOW, send=lambda url: (200, body), feeds=(("A", "u", "media"),))
    v = news_check.view(places, NOW)
    assert v["headlines"] == 2 and v["positive"] == 1 and v["negative"] == 1 and v["view"] == "mixed"
    assert len(live.read_rows(news_check.views_file(places))) == 1
    assert "shown and recorded only" in news_check.explain(v)


def test_previous_close():
    assert news_check.previous_close(NOW).isoformat() == "2026-11-30T15:30:00+05:30"
    monday = datetime(2026, 11, 30, 9, 0, tzinfo=live.INDIA)
    assert news_check.previous_close(monday).isoformat() == "2026-11-27T15:30:00+05:30"
