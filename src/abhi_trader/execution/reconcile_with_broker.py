"""
reconcile_with_broker.py

WHAT IT DOES : Compares our records with the broker's orders, fills and positions, and lists every difference.
WHY NEEDED   : After a restart or lost reply, the broker is the fact.
CHANGE IT    : when you want to change what is compared.
BUILD STAGE  : 6 (Risk, orders and protection)
STATUS       : BUILT (stage 6) against the PRETEND broker only. Kotak's real replies have not been studied.

An empty list means they agree. It changes nothing: order_manager.sync() records what the broker reports.
"""
from ..portfolio.journal import FINISHED
from .order_manager import journal_positions


def differences(journal, broker) -> list:
    """Raises if the broker cannot be read, which safe_start treats as a block."""
    orders, positions = broker.orders(), broker.positions()
    found = []
    ours = {}
    for event in journal.events():
        if event["kind"] == "order_planned":
            ours[event["intent_id"]] = journal.order(event["intent_id"])
    for intent, order in ours.items():
        listed = [o for o in orders if o["client_id"] == intent]
        if len(listed) > 1:
            found.append(f"{intent}: the broker has it {len(listed)} times")
        elif not listed:
            if order["state"] not in FINISHED or order["filled_quantity"]:
                found.append(f"{intent}: the broker does not show it")
        else:
            theirs = listed[0]
            if theirs["filled"] != order["filled_quantity"]:
                found.append(f"{intent}: filled {order['filled_quantity']} by our records, {theirs['filled']} at the broker")
            if (theirs["status"] == "open") != (order["state"] not in FINISHED):
                found.append(f"{intent}: ours says {order['state']}, the broker says {theirs['status']}")
    found += [f"the broker has an order we do not know: {o['client_id']}" for o in orders if o["client_id"] not in ours]
    held = journal_positions(journal)
    for symbol in sorted(set(held) | set(positions)):
        if held.get(symbol, 0) != positions.get(symbol, 0):
            found.append(f"{symbol}: we hold {held.get(symbol, 0)}, the broker holds {positions.get(symbol, 0)}")
    return found


def check_at_start(manager):
    """The broker check that safe_start asks for: first take in what happened, then compare."""
    def broker_check(unfinished_orders):
        return manager.sync() + differences(manager.journal, manager.broker)
    return broker_check
