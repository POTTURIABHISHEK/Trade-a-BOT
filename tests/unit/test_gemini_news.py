"""Checks the Gemini gateway, authorised sources, high-impact triggers, the news analyst and its veto.
Google is never contacted: every reply is made up."""
import csv
import io
import json
import sys
from datetime import date, datetime
from pathlib import Path

import pytest

from abhi_trader.ai import answer_formats as formats
from abhi_trader.ai import gemini_gateway as gemini
from abhi_trader.news import analyse_news as news_ai
from abhi_trader.news import check_authenticity as auth
from abhi_trader.news import news_triggers as triggers
from abhi_trader.shared.clock import INDIA

ROOT = Path(__file__).resolve().parents[2]
NOW = datetime(2026, 12, 3, 14, 50, tzinfo=INDIA)
LISTS = auth.load()
FIELDS = ("first_seen", "published", "source", "kind", "title", "link", "score", "words", "tags")


def headlines(folder: Path, rows: list) -> Path:
    path = folder / "headlines.csv"
    with open(path, "w", newline="", encoding="utf-8") as handle:
        w = csv.DictWriter(handle, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({"first_seen": NOW.replace(hour=9).isoformat(), "published": NOW.replace(hour=9).isoformat(),
                        "source": "ET Markets", "kind": "media", "link": "https://economictimes.indiatimes.com/a",
                        "score": "0", "words": "", "tags": "market", **r})
    return path


class Pretend:
    """A made-up Gemini: counts calls and answers with `events`."""

    def __init__(self, events, searched=None):
        self.events, self.searched, self.calls = events, searched, 0

    def __call__(self, prompt):
        self.calls += 1
        return "```json\n" + json.dumps({"events": self.events, "unconfirmed": [], "missing": ""}) + "\n```"

    def factory(self, today):
        return self


CRASH = {"title": "Sensex crash: markets plunge as RBI announces emergency rate hike", "score": "-1"}
NSE = "https://www.nseindia.com/companies-listing/corporate-filings-announcements"
RBI = "https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=1"


# ------------------------------------------------------------------ authorised sources
def test_authorised_sources_and_authenticity():
    assert auth.kind_of("https://www.nseindia.com/x", LISTS) == "official"
    assert auth.kind_of("https://archives.nseindia.com/x", LISTS) == "official"
    assert auth.kind_of("https://www.livemint.com/x", LISTS) == "press"
    assert auth.kind_of("https://nseindia.com.evil.example/x", LISTS) is None
    assert auth.kind_of("https://randomblog.example.com/x", LISTS) is None
    assert auth.is_authentic([NSE], LISTS)[0] is True
    assert auth.is_authentic(["https://www.livemint.com/a"], LISTS)[0] is False          # one press outlet only
    assert auth.is_authentic(["https://www.livemint.com/a", "https://www.livemint.com/b"], LISTS)[0] is False
    assert auth.is_authentic(["https://www.livemint.com/a", "https://www.reuters.com/b"], LISTS)[0] is True


def test_a_source_google_did_not_read_is_dropped():
    kept = auth.keep_authorised([NSE, "https://www.livemint.com/a", "https://blog.example.com/x"], LISTS,
                                searched=["livemint.com"])
    assert kept == ["https://www.livemint.com/a"]
    assert auth.keep_authorised([NSE], LISTS, searched=[], supplied=["https://www.nseindia.com/other"]) == [NSE]


def test_the_answer_cannot_mark_itself_authentic():
    checked = formats.check_news({"events": [
        {"what": "Rumour", "affects": "nifty", "direction": "negative", "impact": "high", "authentic": True,
         "sources": ["https://blog.example.com/x"]},
        {"what": "RBI hike", "direction": "sideways", "impact": "huge", "sources": [RBI]}]}, LISTS)
    rumour, hike = checked["events"]
    assert rumour["authentic"] is False and rumour["sources"] == [] and rumour["affects"] == "NIFTY"
    assert hike["authentic"] is True and (hike["direction"], hike["impact"]) == ("unclear", "low")
    with pytest.raises(formats.FormatError):
        formats.check_news({"summary": "no events list"}, LISTS)


# ------------------------------------------------------------------ triggers: Gemini only on high impact
def test_only_high_impact_headlines_trigger(tmp_path):
    rows = triggers.read(headlines(tmp_path, [
        CRASH,
        {"title": "Nifty ends slightly higher in quiet trade", "score": "0.5"},             # no high-impact event
        {"title": "Markets crash on war fears", "score": "-0.2"},                          # weak wording, media
        {"title": "RBI keeps repo rate unchanged", "kind": "official", "tags": "official market"},
        {"title": "Fed cut lifts world stocks", "score": "0.6", "tags": ""},              # not relevant to us
        {"title": "Old crash", "score": "-1", "published": "2026-11-20T10:00:00+05:30"}]))  # before the last close
    hits = triggers.market(rows, news_ai.previous_close(NOW), NOW)
    assert [h["title"] for h in hits] == [CRASH["title"], "RBI keeps repo rate unchanged"]


def test_quiet_news_never_calls_gemini(tmp_path):
    headlines(tmp_path, [{"title": "Nifty ends slightly higher in quiet trade", "score": "0.5"}])
    pretend = Pretend([])
    result = news_ai.market_check(NOW, folder=tmp_path, ask_factory=pretend.factory)
    assert result["state"] == "no trigger" and pretend.calls == 0 and news_ai.veto(result, "up") is None
    assert not (tmp_path / "gemini_checks.csv").exists()


# ------------------------------------------------------------------ the veto
def test_authentic_high_impact_news_against_the_trade_blocks_it(tmp_path):
    headlines(tmp_path, [CRASH])
    pretend = Pretend([{"what": "RBI raised the repo rate in an emergency meeting", "affects": "NIFTY",
                        "direction": "negative", "impact": "high", "sources": [RBI]}], searched=["rbi.org.in"])
    result = news_ai.market_check(NOW, folder=tmp_path, ask_factory=pretend.factory, lists=LISTS)
    assert result["state"] == "checked" and pretend.calls == 1
    assert "Gemini news veto" in news_ai.veto(result, "up")                 # a sold put spread needs NIFTY up
    assert "Gemini news veto" in news_ai.veto(result, "range")              # a condor needs a quiet market
    assert news_ai.veto(result, "down") is None                             # bad news does not block a bearish trade
    again = news_ai.market_check(NOW, folder=tmp_path, ask_factory=pretend.factory, lists=LISTS)
    assert pretend.calls == 1 and "reused" in again["state"]                 # no newer news: no second request
    assert "AUTHENTIC" in news_ai.explain(result)


@pytest.mark.parametrize("event", [
    {"what": "x", "direction": "negative", "impact": "high", "sources": ["https://www.livemint.com/a"]},   # 1 outlet
    {"what": "x", "direction": "negative", "impact": "medium", "sources": [RBI]},                          # not high
    {"what": "x", "direction": "negative", "impact": "high", "sources": ["https://blog.example.com/a"]}])  # not listed
def test_unconfirmed_or_minor_news_blocks_nothing(tmp_path, event):
    headlines(tmp_path, [CRASH])
    result = news_ai.market_check(NOW, folder=tmp_path, ask_factory=Pretend([event]).factory, lists=LISTS)
    assert news_ai.veto(result, "up") is None


def test_gemini_down_or_garbled_blocks_nothing(tmp_path):
    headlines(tmp_path, [CRASH])

    def down(today):
        raise gemini.AiError("no Gemini key")
    result = news_ai.market_check(NOW, folder=tmp_path, ask_factory=down, lists=LISTS)
    assert result["state"] == "not available" and news_ai.veto(result, "up") is None
    garbled = news_ai.market_check(NOW, folder=tmp_path, ask_factory=lambda t: (lambda p: "Sorry."), lists=LISTS)
    assert garbled["state"] == "not available" and news_ai.veto(garbled, "up") is None


def test_share_check_only_on_a_serious_event_about_that_share(tmp_path):
    headlines(tmp_path, [{"title": "SEBI order against Acme promoters over fraud", "tags": "stock:ACME"},
                         {"title": "Acme wins a big order", "tags": "stock:ACME"}])
    pretend = Pretend([{"what": "SEBI barred the promoters", "affects": "ACME", "direction": "negative",
                        "impact": "high", "sources": ["https://www.sebi.gov.in/enforcement/orders/x.html"]}])
    assert news_ai.share_check("OTHER", NOW, folder=tmp_path, ask_factory=pretend.factory)["state"] == "no trigger"
    assert pretend.calls == 0
    result = news_ai.share_check("ACME", NOW, folder=tmp_path, ask_factory=pretend.factory, lists=LISTS)
    assert pretend.calls == 1 and "SEBI barred" in news_ai.veto(result, "up")


# ------------------------------------------------------------------ the gateway
class Reply(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_gateway_sends_the_key_in_the_header_only_and_reads_grounding(tmp_path):
    sent = {}

    def opener(request, timeout):
        sent.update(url=request.full_url, key=request.get_header("X-goog-api-key"), body=json.loads(request.data))
        return Reply(json.dumps({"candidates": [{"content": {"parts": [{"text": '{"events": []}'}]},
                                                 "groundingMetadata": {"groundingChunks": [
                                                     {"web": {"uri": "https://redirect", "title": "nseindia.com"}}]}}]
                                 }).encode())
    counter = gemini.Counter(tmp_path / "count.json", 1, "2026-12-03")
    ask = gemini.Asker("AIza-test", "gemini-test", 5, counter=counter, opener=opener)
    assert ask("hello") == '{"events": []}' and ask.searched == ["nseindia.com"]
    assert sent["key"] == "AIza-test" and "AIza-test" not in sent["url"] + json.dumps(sent["body"])
    assert sent["body"]["tools"] == [{"google_search": {}}] and "gemini-test" in sent["url"]
    with pytest.raises(gemini.AiError, match="requests already made today"):
        ask("again")


def test_when_search_is_refused_gemini_reads_only_the_given_authorised_pages(tmp_path):
    sent = []

    def opener(request, timeout):
        body = json.loads(request.data)
        sent.append(body)
        if body["tools"] == [{"google_search": {}}]:
            import urllib.error
            raise urllib.error.HTTPError(request.full_url, 429, "quota", {}, io.BytesIO(b'{"error": {"message": "q"}}'))
        return Reply(json.dumps({"candidates": [{"content": {"parts": [{"text": "ok"}]}, "urlContextMetadata": {
            "urlMetadata": [{"retrievedUrl": RBI, "urlRetrievalStatus": "URL_RETRIEVAL_STATUS_SUCCESS"},
                            {"retrievedUrl": NSE, "urlRetrievalStatus": "URL_RETRIEVAL_STATUS_ERROR"}]}}]}).encode())
    counter = gemini.Counter(tmp_path / "count.json", 5, "2026-12-03")
    ask = gemini.Asker("k", "m", 5, counter=counter, opener=opener)
    assert ask("q", urls=[RBI, NSE]) == "ok" and ask.searched == ["www.rbi.org.in"] and counter.count == 2
    assert sent[1]["tools"] == [{"url_context": {}}] and RBI in sent[1]["contents"][0]["parts"][0]["text"]
    with pytest.raises(gemini.AiError, match="429"):
        ask("q")                                                  # no pages given: the refusal is reported


def test_gateway_empty_answer_and_missing_key(tmp_path):
    ask = gemini.Asker("k", "m", 5, opener=lambda r, timeout: Reply(b'{"candidates": [{"finishReason": "SAFETY"}]}'))
    with pytest.raises(gemini.AiError, match="SAFETY"):
        ask("x")
    (tmp_path / ".env").write_text("OPENAI_API_KEY=\n", encoding="utf-8")
    with pytest.raises(gemini.AiError, match="GEMINI_API_KEY"):
        gemini.asker("2026-12-03", env_file=tmp_path / ".env", count_file=tmp_path / "c.json")


def test_ai_settings_name_gemini_and_hold_no_key():
    cfg = gemini.settings()
    assert cfg["provider"] == "gemini" and cfg["model"].startswith("gemini") and "api_key" not in cfg


# ------------------------------------------------------------------ the veto inside paper trading
def test_long_term_veto_skips_only_recent_buys(monkeypatch):
    sys.path.insert(0, str(ROOT / "long_term"))
    import paper_long_term as pl
    blocked = {"state": "checked", "about": "ACME", "events": [
        {"what": "fraud", "affects": "ACME", "direction": "negative", "impact": "high", "authentic": True}]}
    calls = []

    def check(share, now):
        calls.append(share)
        return blocked
    monkeypatch.setattr("builtins.print", lambda *a, **k: None)
    assert "Gemini news veto" in pl.news_veto("ACME", NOW.date(), NOW, check)
    assert pl.news_veto("ACME", date(2026, 11, 1), NOW, check) is None and calls == ["ACME"]
