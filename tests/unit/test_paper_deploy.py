"""Deployment protections of the paper day: a second window or a restart never takes a trade twice, a late start
takes no trade, only one window runs, every message is logged, and the preflight check reads the setup. Made-up
Kotak replies only; no network."""
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src"), str(Path(__file__).parent)]

import live_day_check as live  # noqa: E402
import live_paper_day as lpd  # noqa: E402
import paper_portfolio as pp  # noqa: E402
import paper_preflight as pf  # noqa: E402
import test_live_paper_day as base  # noqa: E402
import test_live_paper_trade as trade  # noqa: E402
from abhi_trader.sources.market_history import SourceError  # noqa: E402

places = base.places


def test_a_restarted_window_does_not_take_the_trade_twice(places):
    out, _ = trade.run(places, trade.Market(-1.2, trade.at(1)))
    assert [t["decision"] for t in out["portfolio"]] == ["taken"]
    booked = len(live.read_rows(pp.book(places)))
    out2, text = trade.run(places, trade.Market(-1.2, trade.at(1, 15, 10)))      # window started again at 15:10
    assert out2["portfolio"] == [] and out2["saved"] == []
    assert "already saved (an earlier window)" in text
    assert len(live.read_rows(pp.book(places))) == booked


def test_a_late_start_takes_no_trade(places):
    out, text = trade.run(places, trade.Market(-1.2, trade.at(1, 15, 20)))
    assert out["portfolio"] == [] and out["saved"] == []
    assert "no situation check and no trade today" in text and "Day done." in text
    assert live.read_rows(pp.book(places)) == []


def test_only_one_window_runs(places):
    first = lpd.one_window(places)
    try:
        with pytest.raises(SourceError, match="already running"):
            lpd.one_window(places)
    finally:
        first.close()
    lpd.one_window(places).close()                                  # free again once the first window closed


def test_every_message_goes_to_the_days_log(places):
    said = []
    note = lpd.logged(places, date(2026, 12, 3), said.append)
    note("DATA FLOW OK")
    assert said == ["DATA FLOW OK"]
    assert "DATA FLOW OK" in lpd.log_file(places, date(2026, 12, 3)).read_text(encoding="utf-8")


def test_preflight_reads_the_setup(places, monkeypatch):
    monkeypatch.setattr(pf, "check_estimate", lambda r: r.ok("estimate skipped in the test"))
    monkeypatch.setattr(pf, "check_git", lambda r: r.ok("git skipped in the test"))
    monkeypatch.setattr(pf, "check_machine", lambda r, p: r.ok("machine skipped in the test"))
    r = pf.run(places, trade.at(3))
    text = "\n".join(r.lines)
    assert r.stops == 0, text
    assert "all 23 cards it trades are attached" in text
    assert "type 2 day(s)" in text and "2026-12-01, 2026-12-02" in text            # history ends 30 Nov
    assert "ACCOUNT (paper): capital Rs 150,000" in text
