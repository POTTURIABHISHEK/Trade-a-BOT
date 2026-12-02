"""News -> stock check (tools/news_stocks.py): news finds candidates; TRADE only with day + a tested stock situation."""
import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import live_day_check as live                                                 # noqa: E402
import news_check                                                             # noqa: E402
import news_stocks as ns                                                      # noqa: E402
from abhi_trader.sources import news_feeds as news                           # noqa: E402

NOW = datetime(2026, 12, 1, 11, 20, tzinfo=live.INDIA)


def load(places, *titles):
    body = ("<rss><channel>" + "".join(f"<item><title>{t}</title><pubDate>Tue, 01 Dec 2026 04:00:00 GMT</pubDate></item>"
                                       for t in titles) + "</channel></rss>").encode()
    news.collect(news_check.store(places), NOW, send=lambda url: (200, body), feeds=(("A", "u", "media"),))


def test_names_are_matched_longest_first():
    assert ns.stocks_in("SBI Life shares jump") == ["SBILIFE"]
    assert ns.stocks_in("SBI, HDFC Bank lead gains") == ["HDFCBANK", "SBIN"]
    assert ns.stocks_in("L&T bags order; Titanic film") == ["LT"]
    assert ns.stocks_in("itc is not a name in lower case") == []


def test_candidates_need_two_clear_headlines(tmp_path):
    places = live.Places(tmp_path)
    load(places, "Infosys shares surge on deal", "Infosys jumps 4%", "Wipro falls", "TCS results today")
    got = {c["symbol"]: c for c in ns.candidates(places, NOW)}
    assert set(got) == {"INFY"} and got["INFY"]["news_side"] == "bullish" and got["INFY"]["headlines"] == 2


def test_no_trade_without_a_tested_stock_situation(tmp_path):
    places = live.Places(tmp_path)
    load(places, "Infosys shares surge on deal", "Infosys jumps 4%")
    rows = ns.decide(places, NOW, "bullish", {"INFY": 1500.0})
    assert rows[0]["agrees"] == "yes" and rows[0]["situation"] == "none tested" and rows[0]["decision"] == "WATCH"
    assert "never the final condition" in ns.explain(rows)


def test_trade_only_when_news_day_and_situation_all_align(tmp_path, monkeypatch):
    places = live.Places(tmp_path)
    load(places, "Infosys shares surge on deal", "Infosys jumps 4%")
    monkeypatch.setattr(ns, "stock_situations", lambda: [SimpleNamespace(name="tested_buy", direction="buy")])
    assert ns.decide(places, NOW, "bullish")[0]["decision"] == "TRADE"
    assert ns.decide(places, NOW, "bearish")[0]["decision"] == "WATCH"               # the day disagrees
    assert ns.decide(places, NOW, None)[0]["decision"] == "WATCH"                    # no day call yet


def test_recorded_once_a_day_and_closing_move_filled(tmp_path):
    places = live.Places(tmp_path)
    load(places, "Infosys shares surge on deal", "Infosys jumps 4%")
    ns.decide(places, NOW, None, {"INFY": 1500.0})
    ns.decide(places, NOW, "bullish", {"INFY": 1510.0})
    rows = live.read_rows(ns.file(places))
    assert len(rows) == 1 and rows[0]["price_found"] == "1500.0"
    assert ns.record_close(places, "2026-12-01", {"INFY": 1530.0}) == 1
    assert live.read_rows(ns.file(places))[0]["move_percent"] == "2.0"
