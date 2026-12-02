"""
safe_start.py

WHAT IT DOES : The checks run at every start, before any new entry may happen.
WHY NEEDED   : After a crash the tool must find out what really happened before it does anything new.
CHANGE IT    : when you want to add a start-up check.
BUILD STAGE  : 2 (Foundation)
STATUS       : BUILT (stage 2). The broker comparison is NOT built (stage 6). Without it, entries stay blocked
               whenever any order is unfinished or no broker check is supplied.
               Rechecking settings and the Stop switch right before each order is the order manager's job.
"""
from dataclasses import dataclass

from ..portfolio.journal import Journal
from .stop_control import StopControl


@dataclass
class StartReport:
    blockers: list      # why new entries are blocked; empty means this start found no reason
    attention: list     # unfinished orders that need protection checks

    @property
    def start_checks_passed(self) -> bool:
        return not self.blockers


def safe_start(journal: Journal, stop: StopControl, run_id: str, settings_code: str, broker_check=None) -> StartReport:
    """broker_check(open_orders) must return a list of differences from the broker; an empty list means they agree."""
    blockers = []
    damaged = journal.problems()
    if damaged:
        # do not write into damaged records; report and block
        return StartReport([f"journal problem: {p}" for p in damaged], [])

    for order in journal.open_orders():
        if order["state"] == "planned":
            # "sending" is always saved before anything leaves, so a planned order was never sent
            journal.change_state(run_id, order["intent_id"], "cancelled", "found unsent at start")
        elif order["state"] == "sending":
            journal.change_state(run_id, order["intent_id"], "unknown", "program ended while sending; do not resend")
    unfinished = journal.open_orders()

    if broker_check is None:
        blockers.append("the broker has not been checked")
    else:
        try:
            blockers += [f"broker difference: {d}" for d in broker_check(unfinished)]
        except Exception as error:
            blockers.append(f"the broker check failed ({type(error).__name__})")
    unclear = [o["intent_id"] for o in journal.open_orders() if o["state"] == "unknown"]
    if unclear:
        blockers.append(f"orders with unknown result: {', '.join(unclear)}")
    reason = stop.stopped_reason()
    if reason:
        blockers.append(f"Stop is on: {reason}")

    attention = journal.open_orders()
    journal.record(run_id, "safe_start", {"settings_code": settings_code, "blockers": blockers,
                                          "unfinished_orders": [o["intent_id"] for o in attention]})
    return StartReport(blockers, attention)
