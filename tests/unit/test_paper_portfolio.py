"""The paper portfolio of the round-W1 system (tools/paper_portfolio.py) and the saved estimator ratios."""
import csv
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src")]

import live_day_check as live  # noqa: E402
import option_price_estimate as ope  # noqa: E402
import paper_portfolio as pp  # noqa: E402

NOW = datetime(2026, 12, 2, 15, 5, tzinfo=live.INDIA)
A1, A2 = "nifty_quiet_up_put_spread_3pct_400", "nifty_narrow_range_put_spread_3pct_400"
D = "nifty_leftover_mild_down_call_spread_1pct_400"
F_PUT = "nifty_leftover_narrow_range_iron_condor_put_1_5pct_300"
F_CALL = "nifty_leftover_narrow_range_iron_condor_call_2_5pct_300"


@pytest.fixture
def places(tmp_path):
    p = live.Places(tmp_path)
    p.nifty.parent.mkdir(parents=True)
    p.calls.parent.mkdir(parents=True, exist_ok=True)
    days, day = [], date(2026, 12, 1)
    while len(days) < 30:
        if day.weekday() < 5:
            days.append(day)
        day -= timedelta(days=1)
    for path, value in ((p.nifty, lambda i: 20000.0), (p.vix, lambda i: 15.0)):
        with open(path, "w", newline="") as handle:
            w = csv.writer(handle)
            w.writerow(["datetime", "open", "high", "low", "close", "volume"])
            for i, d in enumerate(days[::-1]):
                w.writerow([d.isoformat(), value(i), value(i), value(i), value(i), 0])
    return p


def saved(card, sold, bought, credit=1000.0, expiry="2026-12-15"):
    return {"card": card, "sold_strike": sold, "bought_strike": bought, "sold_price": 20.0, "bought_price": 5.0,
            "price_source": "typed real", "credit_after_charges": credit, "lot": 65, "expiry": expiry}


def test_several_situations_with_the_same_legs_are_one_trade(places):
    rows = pp.take(places, [saved(A1, 19500, 19100), saved(A2, 19500, 19100)], NOW)
    assert [(r["trade"], r["cards"], r["decision"]) for r in rows] == [("A", f"{A1} + {A2}", "taken")]
    assert float(rows[0]["capital_after"]) == 400 * 65 - 1000


def test_the_tested_order_decides_who_gets_the_capital(places):
    rows = pp.take(places, [saved(A1, 19500, 19100), saved(D, 20300, 20700, expiry="2026-12-08")], NOW)
    assert [r["trade"] for r in rows] == ["D", "A"]                                   # D ranks first


def test_an_iron_condor_is_taken_whole_or_not_at_all(places):
    assert pp.take(places, [saved(F_PUT, 19700, 19400)], NOW) == []                   # one half alone: nothing
    rows = pp.take(places, [saved(F_PUT, 19700, 19400, 800.0, "2026-12-08"),
                            saved(F_CALL, 20500, 20800, 700.0, "2026-12-08")], NOW)
    assert [(r["trade"], r["kind"], r["decision"]) for r in rows] == [("F", "PE", "taken"), ("F", "CE", "taken")]
    assert float(rows[-1]["capital_after"]) == 300 * 65 - 1500                        # the two sides offset


def test_no_trade_beyond_the_capital(places):
    for k in range(6):                                                                 # 6 x Rs 25,000 = 1.5 lakh
        pp.take(places, [saved(A1, 19500 - 50 * k, 19100 - 50 * k)], NOW)
    rows = pp.take(places, [saved(A1, 19200, 18800, expiry="2026-12-22"),
                            saved(D, 20300, 20700, expiry="2026-12-15")], NOW)
    d, a = rows
    assert d["decision"] == "taken"                       # a call spread on the same expiry needs no extra capital
    assert a["decision"] == "skipped" and "capital" in a["reason"]
    assert pp.capital(pp.open_rows(places, NOW.date())) <= pp.CAPITAL


def test_naked_puts_are_not_part_of_the_system(places):
    assert pp.take(places, [{**saved("nifty_put_sell_1pct", 19800, ""), "bought_strike": ""}], NOW) == []


def test_settled_result_and_page(places):
    pp.take(places, [saved(A1, 20100, 19700, 1000.0, "2026-12-01")], datetime(2026, 11, 24, 15, 5, tzinfo=live.INDIA))
    r = pp.settle(places)[0]
    assert r["settled_at"] == 20000.0
    assert r["result"] == pytest.approx(1000 - 100 * 65 - 0.00125 * 0)                # sold put 100 in the money
    page = pp.page_section(places)
    assert "Taken 1" in page and "2026-12" in page and "-3.67%" in page


def test_estimator_ratios_are_learned_once_and_saved(tmp_path, monkeypatch):
    options = tmp_path / "options.csv"
    options.write_text("x\n", encoding="utf-8")
    monkeypatch.setattr(ope, "OPTIONS", options)
    monkeypatch.setattr(ope, "SAVED_RATIOS", tmp_path / "ratios.json")
    calls = []

    def learn():
        calls.append(1)
        return {0: 0.9, 1: 1.1}, None
    assert ope._saved("put", learn) == {0: 0.9, 1: 1.1}
    assert ope._saved("put", learn) == {0: 0.9, 1: 1.1} and len(calls) == 1          # read back, not learned again
    options.write_text("changed file\n", encoding="utf-8")
    ope._saved("put", learn)
    assert len(calls) == 2                                                             # the option file changed
