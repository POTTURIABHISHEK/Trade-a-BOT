"""Checks the record of orders and the positions worked out from it. Uses SQLite."""
from datetime import datetime
from decimal import Decimal

import pytest

from abhi_trader.portfolio.journal import Journal, JournalError
from abhi_trader.portfolio.positions import account_from_fills
from abhi_trader.shared.clock import INDIA, ReplayClock
from abhi_trader.shared.database import open_database

CLOCK = ReplayClock(datetime(2026, 11, 30, 10, 0, tzinfo=INDIA))


@pytest.fixture
def journal(tmp_path):
    database = open_database(tmp_path / "j.sqlite")
    yield Journal(database, CLOCK)
    database.close()


def plan(journal, intent="i1", side="BUY", quantity=10, **changes):
    values = dict(symbol="PRETEND", side=side, quantity=quantity, purpose="entry", order_type="LIMIT", limit_price="100")
    values.update(changes)
    return journal.plan_order("run", intent, **values)


def send(journal, intent="i1"):
    journal.change_state("run", intent, "sending")


def test_same_intent_cannot_create_a_second_order(journal):
    assert plan(journal) is True
    assert plan(journal) is False
    assert len(journal.open_orders()) == 1
    with pytest.raises(JournalError):
        plan(journal, quantity=11)


@pytest.mark.parametrize("changes", [
    {"quantity": 0}, {"quantity": 1.5}, {"side": "HOLD"}, {"order_type": "MARKET"}, {"limit_price": None},
    {"limit_price": "-1"}, {"order_type": "STOP"}, {"symbol": ""},
])
def test_bad_order_plans_are_refused_and_not_saved(journal, changes):
    with pytest.raises((JournalError, TypeError)):
        plan(journal, **changes)
    assert journal.open_orders() == [] and journal.events() == []


def test_an_unknown_order_can_never_be_sent_again(journal):
    plan(journal)
    send(journal)
    journal.change_state("run", "i1", "unknown", "no reply")
    with pytest.raises(JournalError):
        send(journal)


def test_filled_state_cannot_be_set_by_hand_and_needs_sending_first(journal):
    plan(journal)
    with pytest.raises(JournalError):
        journal.change_state("run", "i1", "filled")
    with pytest.raises(JournalError):
        journal.record_fill("run", "i1", "f1", 10, "100")


def test_partial_fills_repeats_and_overfill(journal):
    plan(journal)
    send(journal)
    assert journal.record_fill("run", "i1", "f1", 4, "100") is True
    assert journal.order("i1")["state"] == "partly_filled"
    assert journal.record_fill("run", "i1", "f1", 4, "100.00") is False          # same fill reported twice
    with pytest.raises(JournalError):
        journal.record_fill("run", "i1", "f1", 5, "100")                         # same ID, different values
    with pytest.raises(JournalError):
        journal.record_fill("run", "i1", "f2", 7, "100")                         # more than ordered
    journal.record_fill("run", "i1", "f3", 6, "101")
    assert journal.order("i1")["state"] == "filled" and journal.order("i1")["filled_quantity"] == 10
    assert journal.problems() == []


def test_filled_shares_cannot_be_hidden_by_a_later_state(journal):
    plan(journal)
    send(journal)
    journal.record_fill("run", "i1", "f1", 4, "100")
    journal.change_state("run", "i1", "unknown", "lost contact")
    for state in ("rejected", "accepted"):
        with pytest.raises(JournalError):
            journal.change_state("run", "i1", state)
    journal.change_state("run", "i1", "cancelled", "broker confirmed the rest is cancelled")
    assert journal.order("i1")["filled_quantity"] == 4 and journal.problems() == []


def test_a_late_fill_after_cancel_is_still_recorded(journal):
    plan(journal)
    send(journal)
    journal.change_state("run", "i1", "accepted")
    journal.change_state("run", "i1", "cancelled")
    assert journal.record_fill("run", "i1", "late", 3, "100") is True
    assert journal.order("i1")["filled_quantity"] == 3
    assert journal.problems() == []


def test_records_survive_closing_and_reopening(tmp_path):
    first = open_database(tmp_path / "j.sqlite")
    journal = Journal(first, CLOCK)
    plan(journal)
    send(journal)
    first.close()
    again = Journal(open_database(tmp_path / "j.sqlite"), CLOCK)
    assert again.order("i1")["state"] == "sending" and again.problems() == []


def test_a_failed_save_leaves_nothing_half_written(journal, monkeypatch):
    monkeypatch.setattr(journal, "_append", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("disk full")))
    with pytest.raises(RuntimeError):
        plan(journal)
    assert journal.db.run("SELECT * FROM orders") == []


@pytest.mark.parametrize("damage", [
    "UPDATE events SET details = '{}' WHERE seq = 1",
    "DELETE FROM events WHERE seq = 2",
    "UPDATE orders SET state = 'filled'",
    "UPDATE fills SET quantity = 9",
    "DELETE FROM fills",
])
def test_damaged_records_are_detected(journal, damage):
    plan(journal)
    send(journal)
    journal.record_fill("run", "i1", "f1", 4, "100")
    assert journal.problems() == []
    journal.db.run(damage)
    assert journal.problems()


def test_order_records_cannot_be_faked_through_record(journal):
    for kind in ("order_state", "order_planned", "fill"):
        with pytest.raises(JournalError):
            journal.record("run", kind, {})


def fill(side, quantity, price, charges="0", symbol="A"):
    return {"symbol": symbol, "side": side, "quantity": quantity, "price": Decimal(price), "charges": Decimal(charges)}


def test_bought_then_sold_profit_after_charges():
    account = account_from_fills(Decimal(60000), [fill("BUY", 40, "500", "20"), fill("SELL", 40, "506", "20")])
    assert account.holdings == {} and account.gross_profit == 240 and account.net_realised == 200
    assert account.available_cash == 60200


def test_short_trade_gains_when_price_falls_and_uses_cash():
    account = account_from_fills(Decimal(60000), [fill("SELL", 10, "100")])
    assert account.holdings["A"].quantity == -10 and account.available_cash == 59000
    account.apply(fill("BUY", 10, "90"))
    assert account.gross_profit == 100 and account.holdings == {}


def test_average_price_partial_close_and_reversal():
    account = account_from_fills(Decimal(60000), [fill("BUY", 10, "100"), fill("BUY", 10, "110"), fill("SELL", 5, "120")])
    assert account.holdings["A"].average_price == 105 and account.gross_profit == 75
    account.apply(fill("SELL", 20, "100"))
    assert account.holdings["A"].quantity == -5 and account.holdings["A"].average_price == 100
    assert account.gross_profit == 0
