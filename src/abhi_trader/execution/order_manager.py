"""
order_manager.py

WHAT IT DOES : Sends, tracks, protects and closes orders: no repeats, no second exit, unknown results held.
WHY NEEDED   : Orders can be rejected, partly filled or lost, and a wrong repeat can open an unwanted trade.
CHANGE IT    : when you want to change how orders are protected or closed.
BUILD STAGE  : 6 (Risk, orders and protection)
STATUS       : BUILT (stage 6) against the PRETEND broker only. It refuses every other broker. Nothing here
               can reach Kotak. Not built: modifying an order in place and automatic retry timing.

Rules it keeps
  * The plan is saved before anything is sent; one intent ID is sent at most once.
  * A lost reply makes the order "unknown". It is never sent again by itself.
  * Before an exit, the stop is cancelled and the cancel is confirmed. Both are never left working.
  * Stop blocks new entries only. Protection and exits are never blocked by it or by the entry limits.
"""
from datetime import datetime, timedelta
from decimal import Decimal
from typing import NamedTuple

from ..orchestrator.stop_control import ENTRY
from ..portfolio.journal import FINISHED, Journal, JournalError
from .simulated_broker import CANCELLED, OPEN, REJECTED, BrokerRejected, SimulatedBroker


class OrdersNotAllowed(Exception):
    pass


class EntryBlocked(Exception):
    pass


class Result(NamedTuple):
    ok: bool                  # False means the owner must look at this now
    message: str


def journal_positions(journal: Journal) -> dict:
    """{symbol: shares}. Above zero: bought. Below zero: sold short."""
    held = {}
    for fill in journal.fills():
        held[fill["symbol"]] = held.get(fill["symbol"], 0) + fill["quantity"] * (1 if fill["side"] == "BUY" else -1)
    return {symbol: quantity for symbol, quantity in held.items() if quantity}


class OrderManager:
    def __init__(self, journal: Journal, broker, stop, clock, run_id: str, *,
                 max_entries_per_minute: int, max_entries_per_day: int):
        if type(broker) is not SimulatedBroker:
            raise OrdersNotAllowed("only the pretend broker may be used at this stage")
        self.journal, self.broker, self.stop, self.clock, self.run_id = journal, broker, stop, clock, run_id
        self.per_minute, self.per_day = max_entries_per_minute, max_entries_per_day
        self._start_passed = False

    def allow_entries(self, start_report) -> None:
        """Entries stay blocked until a safe start with a broker check has passed."""
        self._start_passed = start_report.start_checks_passed

    # ---- reading ----
    def position(self, symbol: str) -> int:
        return journal_positions(self.journal).get(symbol, 0)

    def open_orders(self, symbol=None, purpose=None) -> list:
        return [o for o in self.journal.open_orders()
                if (symbol is None or o["symbol"] == symbol) and (purpose is None or o["purpose"] == purpose)]

    def _planned(self) -> list:
        return [e for e in self.journal.events() if e["kind"] == "order_planned"]

    def _next_id(self, symbol: str, purpose: str) -> str:
        prefix = f"{symbol}-{self.clock.now():%Y%m%d}-{purpose}-"
        return prefix + str(1 + sum(e["intent_id"].startswith(prefix) for e in self._planned()))

    # ---- sending ----
    def _send(self, intent_id, symbol, side, quantity, purpose, order_type, limit_price=None, trigger_price=None) -> str:
        new = self.journal.plan_order(self.run_id, intent_id, symbol=symbol, side=side, quantity=quantity,
                                      purpose=purpose, order_type=order_type, limit_price=limit_price,
                                      trigger_price=trigger_price)
        if not new:
            return self.journal.order(intent_id)["state"]              # already handled: never send again
        self.journal.change_state(self.run_id, intent_id, "sending")   # saved before anything leaves
        try:
            self.broker.place(intent_id, symbol, side, quantity, order_type, limit_price, trigger_price)
        except BrokerRejected as error:
            self.journal.change_state(self.run_id, intent_id, "rejected", str(error))
        except Exception as error:                                     # anything else: we cannot know what happened
            self.journal.change_state(self.run_id, intent_id, "unknown", type(error).__name__)
        else:
            self.journal.change_state(self.run_id, intent_id, "accepted")
        return self.journal.order(intent_id)["state"]

    def place_entry(self, intent_id: str, symbol: str, direction: str, quantity: int, limit_price) -> str:
        side = {"buy": "BUY", "short": "SELL"}[direction]
        if any(e["intent_id"] == intent_id for e in self._planned()):
            return self._send(intent_id, symbol, side, quantity, "entry", "LIMIT", limit_price)
        if not self._start_passed:
            raise EntryBlocked("the start checks have not passed")
        problems = self.sync()
        if problems:
            raise EntryBlocked("records and broker are not clear: " + "; ".join(problems))
        if any(o["state"] == "unknown" for o in self.open_orders()):
            raise EntryBlocked("an order's result is unknown")
        if self.position(symbol) or self.open_orders(symbol):
            raise EntryBlocked(f"{symbol} already has a position or an unfinished order")
        entries = [datetime.fromisoformat(e["at"]) for e in self._planned() if e["details"]["purpose"] == "entry"]
        now = self.clock.now()
        if sum(now - at < timedelta(minutes=1) for at in entries) >= self.per_minute:
            raise EntryBlocked("too many entry orders in one minute")
        if sum(at.date() == now.date() for at in entries) >= self.per_day:
            raise EntryBlocked("too many entry orders today")
        if not self.stop.allows(ENTRY):                                # asked last, just before sending
            raise EntryBlocked(f"Stop is on: {self.stop.stopped_reason()}")
        return self._send(intent_id, symbol, side, quantity, "entry", "LIMIT", limit_price)

    # ---- learning what happened ----
    def sync(self) -> list:
        """Takes fills and states from the broker. Returns what is still unclear (empty: all clear)."""
        try:
            orders, trades = self.broker.orders(), self.broker.trades()
        except Exception as error:
            return [f"the broker cannot be reached ({type(error).__name__})"]
        ours = {e["intent_id"] for e in self._planned()}
        problems = []
        for trade in trades:
            if trade["client_id"] not in ours:
                problems.append(f"the broker shows a fill for an order we do not know: {trade['client_id']}")
                continue
            try:
                self.journal.record_fill(self.run_id, trade["client_id"], trade["fill_id"], trade["quantity"],
                                         trade["price"])
            except JournalError as error:
                problems.append(f"a fill could not be recorded: {error}")
        for order in self.journal.open_orders():
            intent, state = order["intent_id"], order["state"]
            listed = [o for o in orders if o["client_id"] == intent]
            if len(listed) != 1:
                if state not in ("planned", "unknown"):
                    self.journal.change_state(self.run_id, intent, "unknown", "the broker does not show it once")
                if state != "planned":
                    problems.append(f"{intent}: the broker shows it {len(listed)} times")
                continue
            status = listed[0]["status"]
            if status in (CANCELLED, REJECTED):
                final = "rejected" if status == REJECTED and not order["filled_quantity"] else "cancelled"
                if state == "sending" and final == "cancelled":
                    self.journal.change_state(self.run_id, intent, "unknown", "cancelled while sending")
                self.journal.change_state(self.run_id, intent, final, "seen at the broker")
            elif listed[0]["status"] != OPEN:
                continue                                     # filled: the fills themselves finish the order
            elif state in ("sending", "unknown") and not order["filled_quantity"]:
                self.journal.change_state(self.run_id, intent, "accepted", "seen at the broker")
            elif state == "unknown" and listed[0]["filled"] == order["filled_quantity"]:
                self.journal.confirm_partly_filled(self.run_id, intent)
        return problems

    def confirm_never_received(self, intent_id: str, confirm: str) -> None:
        """Only a person may call this, after looking at the broker. It frees an unknown order."""
        if confirm != "NOT AT BROKER":
            raise PermissionError("type NOT AT BROKER exactly")
        if self.journal.order(intent_id)["state"] != "unknown":
            raise OrdersNotAllowed("only an unknown order can be closed this way")
        if any(o["client_id"] == intent_id for o in self.broker.orders()):
            raise OrdersNotAllowed("the broker does show this order")
        self.journal.change_state(self.run_id, intent_id, "rejected", "owner confirmed it never reached the broker")

    def _cancel(self, order: dict) -> bool:
        """True only when the order is certainly finished."""
        intent = order["intent_id"]
        try:
            status = self.broker.cancel(intent)
        except Exception as error:
            if self.journal.order(intent)["state"] not in FINISHED | {"unknown"}:
                self.journal.change_state(self.run_id, intent, "unknown", f"cancel: {type(error).__name__}")
            return False
        self.sync()                                                     # records any fill that came first
        if self.journal.order(intent)["state"] not in FINISHED and status == CANCELLED:
            self.journal.change_state(self.run_id, intent, "cancelled", "cancel confirmed")
        return self.journal.order(intent)["state"] in FINISHED

    def cancel_unfilled_entries(self, symbol=None) -> list:
        """For the Stop button. Returns the orders whose cancel could not be confirmed."""
        return [o["intent_id"] for o in self.open_orders(symbol, "entry") if not self._cancel(o)]

    # ---- protection and exits ----
    def _disagreement(self, symbol: str) -> str | None:
        """A stop or exit sized from wrong records could open a new trade the other way."""
        try:
            theirs = self.broker.positions().get(symbol, 0)
        except Exception:
            return "the broker cannot be reached: use the broker's own app"
        ours = self.position(symbol)
        if ours != theirs:
            return (f"our records show {ours} shares and the broker shows {theirs}: nothing more was sent; "
                    "check at the broker")
        return None

    def _closing_has_begun(self, symbol: str) -> bool:
        """Has a stop or exit filled since the newest entry for this stock was planned?"""
        purposes, begun = {}, False
        for event in self.journal.events():
            if event["kind"] == "order_planned" and event["details"]["symbol"] == symbol:
                purposes[event["intent_id"]] = event["details"]["purpose"]
                if event["details"]["purpose"] == "entry":
                    begun = False
            elif event["kind"] == "fill" and purposes.get(event["intent_id"]) in ("stop", "exit"):
                begun = True
        return begun

    def _place_stop(self, symbol: str, quantity: int, stop_price) -> str:
        side = "SELL" if self.position(symbol) > 0 else "BUY"
        return self._send(self._next_id(symbol, "stop"), symbol, side, quantity, "stop", "STOP",
                          trigger_price=stop_price)

    def protect(self, symbol: str, stop_price, exit_limit) -> Result:
        """Makes the working stops cover exactly the shares held. If the stop is rejected, closes the trade
        using `exit_limit` as the price cap."""
        stop_price = Decimal(str(stop_price))
        problems = self.sync()
        if any("reached" in p for p in problems):
            return Result(False, "the broker cannot be reached: check the stop at the broker yourself")
        if self._closing_has_begun(symbol) and self.cancel_unfilled_entries(symbol):
            return Result(False, "the trade began closing but its unfilled entry could not be cancelled: check now")
        wrong = self._disagreement(symbol)
        if wrong:
            return Result(False, wrong)
        held = self.position(symbol)
        if self.open_orders(symbol, "exit"):
            return Result(True, "an exit is working: no stop is added beside it")
        stops = self.open_orders(symbol, "stop")
        if any(o["state"] == "unknown" for o in stops):
            return Result(False, "a stop's result is unknown: no second stop was sent; check at the broker")
        side = "SELL" if held > 0 else "BUY"
        if stops and held:
            tightest = [Decimal(o["trigger_price"]) for o in stops if o["side"] == side]
            if tightest and (stop_price < max(tightest) if held > 0 else stop_price > min(tightest)):
                return Result(False, "refused: that would move the stop to allow more loss")
        covered = sum(o["quantity"] - o["filled_quantity"] for o in stops)
        if stops and (covered > abs(held) or any(o["side"] != side or Decimal(o["trigger_price"]) != stop_price
                                                 for o in stops)):
            if [o for o in stops if not self._cancel(o)]:
                return Result(False, "an old stop could not be cancelled: no new stop was sent; check at the broker")
            held, covered = self.position(symbol), 0
        uncovered = abs(held) - covered
        if uncovered <= 0:
            return Result(True, "no shares are held" if not held else "all shares have a stop")
        state = self._place_stop(symbol, uncovered, stop_price)
        if state == "rejected":
            closing = self.close_position(symbol, exit_limit, restore_stop=False)
            return Result(False, f"the stop was REJECTED; closing the trade: {closing.message}")
        if state == "unknown":
            return Result(False, "the stop's result is unknown: check at the broker now")
        return Result(True, f"stop placed for {uncovered} shares")

    def close_position(self, symbol: str, limit_price, restore_stop: bool = True) -> Result:
        problems = self.sync()
        if any("reached" in p for p in problems):
            return Result(False, "the broker cannot be reached: use the broker's own app")
        entry_left = self.cancel_unfilled_entries(symbol)
        wrong = self._disagreement(symbol)                  # checked before the working stop is touched
        if wrong:
            return Result(False, wrong)
        working = self.open_orders(symbol, "stop") + self.open_orders(symbol, "exit")
        if any(o["state"] == "unknown" for o in working):
            return Result(False, "a stop or exit has an unknown result: no exit sent; check at the broker first")
        if self.open_orders(symbol, "exit"):
            return Result(False, "an exit is already working: no second one was sent")
        old_stop = None
        for order in self.open_orders(symbol, "stop"):
            old_stop = order["trigger_price"]
            if not self._cancel(order):
                return Result(False, "the stop's cancel is not confirmed: no exit sent; check at the broker")
        wrong = self._disagreement(symbol)                  # and again after the cancels
        if wrong:
            return Result(False, wrong)
        held = self.position(symbol)
        if not held:
            return Result(not entry_left, "no shares are held" + (": but an entry may still fill" if entry_left else ""))
        state = self._send(self._next_id(symbol, "exit"), symbol, "SELL" if held > 0 else "BUY", abs(held),
                           "exit", "PRICE_CAPPED", limit_price)
        if state == "rejected":
            if restore_stop and old_stop is not None:
                if self._place_stop(symbol, abs(held), old_stop) == "accepted":
                    return Result(False, "the exit was REJECTED; the stop is working again")
                return Result(False, "the exit was REJECTED and the stop could not be confirmed: act in the broker's app now")
            return Result(False, "the exit was REJECTED and there is NO stop: close it in the broker's app now")
        if state == "unknown":
            return Result(False, "the exit's result is unknown: do not send another; check at the broker now")
        note = "; an entry may still fill" if entry_left else ""
        return Result(not entry_left, "exit sent; until it fills there is no stop at the broker" + note)

    def reprice_exit(self, symbol: str, new_limit) -> Result:
        """For an exit that did not fill: cancel it (confirmed), then send one for what is left."""
        self.sync()
        for order in self.open_orders(symbol, "exit"):
            if order["state"] == "unknown" or not self._cancel(order):
                return Result(False, "the working exit could not be confirmed as cancelled: no new one sent")
        return self.close_position(symbol, new_limit)
