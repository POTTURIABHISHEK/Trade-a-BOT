"""
test_ipo_online.py

WHAT IT DOES : Checks the online parts of the IPO panel with made-up replies: news headlines per IPO (and what they
               say about price band and subscription), new IPOs found in SEBI's list with their bid dates, today's
               status from the dates, and the hourly / new-day refresh timer.
WHY NEEDED   : The owner wants the IPO panel to work from the internet every day (docs/IPO_ANALYSIS_PLAN.md
               section 10); a wrong date or a stale status would show a closed IPO as open.
CHANGE IT    : when ipo_news.py, sebi_filings.discover, refresh_ipos.status_on or the dashboard timer change.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT. No website is contacted.
"""
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ipo_analysis"))
sys.path.insert(0, str(ROOT / "tools"))
import ipo_news                                                              # noqa: E402
import open_dashboard                                                        # noqa: E402
import refresh_ipos                                                          # noqa: E402
import sebi_filings as sf                                                    # noqa: E402

NOW = datetime(2026, 12, 2, 12, 0, tzinfo=timezone.utc)
FEED = b"""<?xml version="1.0"?><rss><channel>
<item><title>Encube Ethicals IPO price band fixed at Rs 625-657 per share - Economic Times</title><link>https://x/1</link>
<pubDate>Wed, 02 Dec 2026 10:00:00 GMT</pubDate></item>
<item><title>Encube Ethicals IPO Day 1: issue subscribed 2.5 times - Moneycontrol</title><link>https://x/2</link>
<pubDate>Wed, 02 Dec 2026 11:00:00 GMT</pubDate></item>
<item><title>Some other company IPO opens - Mint</title><link>https://x/3</link><pubDate>Wed, 02 Dec 2026 09:00:00 GMT</pubDate></item>
<item><title>Encube Ethicals old story - Mint</title><link>https://x/4</link><pubDate>Mon, 02 Mar 2026 09:00:00 GMT</pubDate></item>
</channel></rss>"""


def test_news_keeps_recent_headlines_about_the_company_and_reads_band_and_subscription(tmp_path):
    asked = []
    send = lambda url: asked.append(url) or (200, FEED)
    said = ipo_news.update({"encube": {"company": "Encube Ethicals"}}, tmp_path, now=NOW, send=send,
                           wait=lambda s: None, say=lambda m: None)
    assert "%22Encube%20Ethicals%22%20IPO" in asked[0]
    saved = json.loads((tmp_path / "encube" / "news.json").read_text(encoding="utf-8"))
    assert [h["link"] for h in saved["items"]] == ["https://x/2", "https://x/1"]      # newest first, others left out
    assert said["encube"]["price_band"] == "Rs 625 - Rs 657"
    assert said["encube"]["subscription_news"].startswith("2.5x")


def test_a_news_problem_keeps_the_old_news(tmp_path):
    def broken(url):
        raise OSError("offline")
    assert ipo_news.update({"encube": {"company": "Encube Ethicals"}}, tmp_path, now=NOW, send=broken,
                           wait=lambda s: None, say=lambda m: None) == {}


def test_bid_dates_from_the_prospectus_text():
    text = ("ANCHOR INVESTOR BID/ OFFER OPENS AND CLOSES ON WEDNESDAY, DECEMBER 02, 2026 BID/ OFFER OPENS ON THURSDAY,\n"
            "DECEMBER 03, 2026 BID/ OFFER CLOSES ON(1) MONDAY, DECEMBER 07, 2026")
    assert sf.bid_dates(text) == ("2026-12-03", "2026-12-07")
    assert sf.bid_dates("BID/ISSUE OPENS ON Friday, December 4, 2026 BID/ISSUE CLOSES ON Tuesday, December 8, 2026^") == \
        ("2026-12-04", "2026-12-08")
    assert sf.bid_dates("no programme here") == ("", "")


def test_new_ipos_found_on_sebi_only_while_bidding_has_not_closed(tmp_path, monkeypatch):
    rows = [{"date": "2026-12-01", "title": "MEHTA HITECH INDUSTRIES LIMITED - RHP", "detail": "https://www.sebi.gov.in/d1",
             "pdf": "https://www.sebi.gov.in/a.pdf"},
            {"date": "2026-11-20", "title": "Old Closed Limited - RHP", "detail": "https://www.sebi.gov.in/d2",
             "pdf": "https://www.sebi.gov.in/b.pdf"},
            {"date": "2026-11-30", "title": "Travelstack Tech Limited - RHP", "detail": "https://www.sebi.gov.in/d3",
             "pdf": "https://www.sebi.gov.in/c.pdf"}]
    dates = {b"%PDF a": ("2026-12-08", "2026-12-10"), b"%PDF b": ("2026-11-25", "2026-11-27")}
    monkeypatch.setattr(sf, "pdf_text", lambda body: body)
    monkeypatch.setattr(sf, "bid_dates", lambda text: dates[text])
    got = lambda link: b"%PDF a" if link.endswith("a.pdf") else b"%PDF b"
    found = sf.discover(rows, {"travelstack_tech": {"company": "Travelstack Tech"}}, tmp_path, "2026-12-02",
                        lambda name: name.lower().replace(" ", "_"), get=got, wait=lambda s: None, say=lambda m: None)
    assert list(found) == ["mehta_hitech_industries"]
    assert found["mehta_hitech_industries"] | {} == {**found["mehta_hitech_industries"], "company": "Mehta Hitech Industries",
                                                    "status": "Upcoming", "open_date": "2026-12-08", "price_band": ""}


def test_status_comes_from_the_dates_not_the_saved_word():
    saved = {"status": "Open", "open_date": "2026-12-01", "close_date": "2026-12-03", "listing_date": "2026-12-08"}
    assert refresh_ipos.status_on(saved, date(2026, 12, 2)) == "Open"
    assert refresh_ipos.status_on(saved, date(2026, 12, 4)) == "Closed"
    assert refresh_ipos.status_on(saved, date(2026, 12, 8)) == "Listed"
    assert refresh_ipos.status_on({"status": "Upcoming"}, date(2026, 12, 4)) == "Upcoming"


def test_refresh_runs_hourly_and_right_after_midnight():
    clock, runs = [datetime(2026, 12, 2, 23, 58)], []
    open_dashboard.keep_ipos_fresh(lambda: runs.append(clock[0].strftime("%d %H:%M")), 60, now=lambda: clock[0],
                                   sleep=lambda s: clock.__setitem__(0, clock[0] + timedelta(seconds=s)), rounds=125)
    assert runs == ["03 00:00", "03 01:00", "03 02:00"]


def test_news_subscription_reads_booked_wording_and_keeps_the_time():
    import ipo_news
    said = ipo_news.what_news_says([
        {"title": "Matangi Rubber IPO booked 47x so far on Day 3; should you apply? - Moneycontrol.com",
         "published": "2026-12-03T05:17:31+00:00"},
        {"title": "Matangi Rubber IPO Subscribed 31.21x on Day 2 - Rediff", "published": "2026-12-02T14:55:13+00:00"},
        {"title": "Matangi Rubber IPO Day 3: Check subscription status", "published": "2026-12-03T03:25:12+00:00"}])
    assert said["subscription_news"].startswith("47x at 10:47 on 03 Dec,")
