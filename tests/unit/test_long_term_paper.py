"""Checks the long-term PAPER trading record with made-up prices: waiting before the start, buying at the first
month-end, selling after 6 months with costs, never rewriting days already processed, and the append-only ledger."""
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "long_term"))
import paper_long_term as pl                                                # noqa: E402


def market(n_days=260, n_shares=12, start=date(2026, 11, 2), rise=0.001):
    days, d = [], start
    while len(days) < n_days:
        if d.weekday() < 5:
            days.append(d)
        d += timedelta(days=1)
    close = np.array([[100 * (1 + rise) ** i for _ in range(n_shares)] for i in range(n_days)])
    return {"dates": days, "close": close, "seg": np.zeros((n_days, n_shares), dtype=np.int16),
            "names": np.array([f"S{j}" for j in range(n_shares)]), "nifty": np.full(n_days, 20000.0)}


def fake_candidates(m, t):
    return list(range(len(m["names"])))


def test_waits_before_start_month_end(monkeypatch):
    monkeypatch.setattr(pl, "candidates", fake_candidates)
    m = market(n_days=15)                                       # 2 Nov - 20 Nov 2026: no month-end yet
    st = pl.new_state()
    assert pl.run(st, m) == [] and st["nifty_start"] is None and st["processed_through"] is None


def test_buys_at_start_then_sells_after_six_months(monkeypatch):
    monkeypatch.setattr(pl, "candidates", fake_candidates)
    m = market()
    st = pl.new_state()
    rows = pl.run(st, m)
    buys = [r for r in rows if r["action"] == "BUY"]
    assert buys[0]["day"] == "2026-11-30" and len([b for b in buys if b["day"] == "2026-11-30"]) == pl.SLOTS
    assert {b["share"] for b in buys[:pl.SLOTS]} == {f"S{j}" for j in range(pl.SLOTS)}
    sells = [r for r in rows if r["action"] == "SELL"]
    assert sells and sells[0]["day"] == "2027-05-31" and sells[0]["why"] == "held 6 months"
    entry = float(buys[0]["price"])
    exit_ = float(sells[0]["price"])
    assert abs(sells[0]["change"] - ((exit_ / entry) * (1 - pl.COST) ** 2 - 1)) < 1e-4
    assert abs(buys[0]["money"] - pl.CAPITAL / pl.SLOTS * (1 - pl.COST)) < 0.01


def test_second_run_adds_only_new_days(monkeypatch):
    monkeypatch.setattr(pl, "candidates", fake_candidates)
    m = market()
    cut = 80
    part = {k: (v[:cut] if k != "names" else v) for k, v in m.items()}
    st = pl.new_state()
    first = pl.run(st, part)
    second = pl.run(st, m)
    again = pl.run(st, m)
    whole = pl.run(pl.new_state(), m)
    assert again == [] and first + second == whole


def test_newest_day_waits_for_next_file(monkeypatch):
    monkeypatch.setattr(pl, "candidates", fake_candidates)
    m = market(n_days=21)                                       # ends on 30 Nov 2026 itself
    assert m["dates"][-1] == date(2026, 11, 30)
    st = pl.new_state()
    assert pl.run(st, m) == [] and st["nifty_start"] is None


def test_ledger_is_append_only(tmp_path):
    path = tmp_path / "paper_trades.csv"
    row = {"day": "2026-11-30", "action": "BUY", "slot": 0, "share": "S0", "price": 100, "money": 9970,
           "change": "", "why": "month-end momentum pick"}
    pl.append_rows([row], path)
    pl.append_rows([dict(row, slot=1)], path)
    got = pl.read_rows(path)
    assert [r["slot"] for r in got] == ["0", "1"] and path.read_text(encoding="utf-8").count("day,action") == 1


def test_stop_switch_blocks_new_buys_but_not_sells(monkeypatch):
    monkeypatch.setattr(pl, "candidates", fake_candidates)
    m = market()
    st = pl.new_state()
    held = pl.run(st, m)                                        # bought at the start, sold after 6 months, bought again
    stopped_state = pl.new_state()
    rows = pl.run(stopped_state, m, stopped="owner test")
    assert any(r["action"] == "BUY" for r in held)
    assert not any(r["action"] == "BUY" for r in rows) and all(s["pos"] is None for s in stopped_state["slots"])


def test_gemini_veto_skips_a_share_and_takes_the_next(monkeypatch):
    monkeypatch.setattr(pl, "candidates", fake_candidates)
    m = market()
    plain = pl.run(pl.new_state(), m)
    first = next(r["share"] for r in plain if r["action"] == "BUY")
    st = pl.new_state()
    rows = pl.run(st, m, veto=lambda share, day: "Gemini news veto: test" if share == first else None)
    bought = [r["share"] for r in rows if r["action"] == "BUY"]
    assert first not in bought and len(bought) == len([r for r in plain if r["action"] == "BUY"])
    assert st["newsSkips"][0]["share"] == first


def test_a_rerun_after_a_crash_does_not_book_twice(tmp_path, monkeypatch):
    monkeypatch.setattr(pl, "candidates", fake_candidates)
    rows = pl.run(pl.new_state(), market())
    path = tmp_path / "paper_trades.csv"
    pl.append_rows(rows, path)
    pl.append_rows(rows, path)                                  # the state was not saved: the same rows come again
    assert len(pl.read_rows(path)) == len(rows)
