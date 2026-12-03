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


# ---------------------------------------------------------------- business rules, enforced whatever a card says
def test_the_stop_switch_blocks_new_paper_trades(places):
    from abhi_trader.orchestrator.stop_control import StopControl
    from abhi_trader.shared.clock import Clock
    StopControl(places.calls.parents[2] / "runtime" / "dry_run", Clock()).stop("owner test")
    out, text = trade.run(places, trade.Market(-1.2, trade.at(1)))
    assert [(t["decision"], t["reason"].startswith("Stop switch is on (owner test)")) for t in out["portfolio"]] == [
        ("skipped", True)]


def _one_saved(places):
    """Today's saved situation entry for trade I, from a real run, as take() gets it."""
    out, _ = trade.run(places, trade.Market(-1.2, trade.at(1)))
    return out["saved"]


def test_more_than_one_lot_is_refused(places):
    saved = [{**s, "lot": "130"} for s in _one_saved(places)]
    [row] = pp.take(places, saved, trade.at(2, 15, 5))
    assert (row["decision"], row["reason"]) == ("skipped", "business rule: 1 lot (65) per trade")


def test_a_trade_that_could_lose_more_than_31500_is_refused(places):
    saved = [{**s, "bought_strike": float(s["sold_strike"]) - 600} for s in _one_saved(places)]   # 600-point wing
    [row] = pp.take(places, saved, trade.at(2, 15, 5))
    assert row["decision"] == "skipped" and "above Rs 31,500 a trade" in row["reason"]


def test_no_new_trade_after_the_month_lost_20_percent(places, monkeypatch):
    saved = _one_saved(places)
    monkeypatch.setattr(pp, "month_result", lambda p, d: -30_000.0)
    [row] = pp.take(places, saved, trade.at(2, 15, 5))
    assert row["decision"] == "skipped" and "reached the -20% limit" in row["reason"]


def test_the_gemini_news_veto_blocks_only_against_the_trade(places):
    saved = _one_saved(places)
    [row] = pp.take(places, saved, trade.at(2, 15, 5), news_veto=lambda side: f"Gemini news veto ({side})")
    assert row["decision"] == "skipped" and row["reason"].startswith("Gemini news veto")
    [kept] = pp.take(places, saved, trade.at(3, 15, 5), news_veto=lambda side: None)
    assert kept["decision"] == "taken"                                   # no veto: the tested rules decide


def test_trade_sides_for_the_news_veto():
    assert pp.side_of([{"kind": "PE"}]) == "up" and pp.side_of([{"kind": "CE"}]) == "down"
    assert pp.side_of([{"kind": "PE"}, {"kind": "CE"}]) == "range"


# ---------------------------------------------------------------- soak: many days in a row, as deployed
def test_ten_trading_days_in_a_row_keep_every_business_rule(places):
    moves = [-1.2, 0.3, -0.4, 0.9, -0.2, 0.1, -1.5, 0.6, 0.2, -0.3]
    days = [1, 2, 3, 4, 7, 8, 9, 10, 11, 14]                    # Dec 2026 weekdays (no holiday among them)
    for d, move in zip(days, moves):
        prev = live.history(places)[-1]["close"]
        _, text = trade.run(places, trade.Market(move, trade.at(d), prev=prev))
        assert "Day done." in text, f"{d} Dec did not finish:\n{text[-800:]}"
        assert live.history(places)[-1]["day"] == f"2026-12-{d:02d}"          # each day's prices saved
        book = live.read_rows(pp.book(places))
        taken = [r for r in book if r["decision"] == "taken"]
        assert len({r["id"] for r in book}) == len(book)                      # never booked twice
        assert all(int(r["lot"]) == pp.LOT for r in taken)
        assert all(r["price_source"] == pp.LIVE for r in taken)               # only live bid / ask
        today = trade.at(d).date()
        assert pp.capital(pp.open_rows(places, today)) <= pp.CAPITAL         # within Rs 1.5 lakh every day
        for r in taken:
            loss = pp.worst_loss([(pp.legs(r), float(r["credit_after_charges"]), int(r["lot"]))])
            assert loss <= pp.MAX_LOSS_PER_TRADE
        held = pp.open_rows(places, today)
        marked = {m["id"] for m in live.read_rows(pp.mtm_file(places)) if m["day"] == today.isoformat()}
        assert {r["id"] for r in held if r["expiry"] > today.isoformat()} <= marked   # every open spread marked
    assert any(r["decision"] == "taken" for r in live.read_rows(pp.book(places)))
    assert any(r["result"] is not None for r in pp.settle(places))                  # expiries settled
