"""
journal.py

WHAT IT DOES : Saves every decision and order before and after acting.
WHY NEEDED   : Needed to recover after a crash and to explain each trade.
CHANGE IT    : when you want to record more detail.
BUILD STAGE  : 2 (Foundation)
STATUS       : BUILT (stage 2), tested with SQLite only. It records orders; it cannot send any.

How it protects you
  * The plan is saved BEFORE an order may be sent.
  * One intent ID can create only one order, so a repeated request cannot make a second one.
  * An order whose result is unknown can never go back to "sending".
  * Each record carries a code built from the one before it, so an edited or removed middle record is
    detected. Removing the newest records, or rewriting the whole chain on purpose, is NOT detected.
"""
import hashlib
import json
from decimal import Decimal

from ..shared.clock import Clock
from ..shared.database import Database
from ..shared.money import to_decimal

SIDES = {"BUY", "SELL"}
PURPOSES = {"entry", "stop", "exit"}
ORDER_TYPES = {"LIMIT", "PRICE_CAPPED", "STOP"}

# which state may follow which
NEXT_STATES = {
    "planned": {"sending", "cancelled"},
    "sending": {"accepted", "partly_filled", "filled", "rejected", "unknown"},
    "accepted": {"partly_filled", "filled", "cancelled", "rejected", "unknown"},
    "partly_filled": {"filled", "cancelled", "unknown"},
    "unknown": {"accepted", "partly_filled", "filled", "rejected", "cancelled"},
    "filled": set(),
    "rejected": set(),
    "cancelled": set(),
}
FINISHED = {state for state, following in NEXT_STATES.items() if not following}

TABLES = [
    """CREATE TABLE IF NOT EXISTS events (
        seq INTEGER PRIMARY KEY, at TEXT NOT NULL, run_id TEXT NOT NULL, kind TEXT NOT NULL,
        intent_id TEXT, details TEXT NOT NULL, previous_code TEXT NOT NULL, code TEXT NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS orders (
        intent_id TEXT PRIMARY KEY, plan TEXT NOT NULL, state TEXT NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS fills (
        fill_id TEXT PRIMARY KEY, intent_id TEXT NOT NULL REFERENCES orders(intent_id),
        quantity INTEGER NOT NULL, price TEXT NOT NULL, charges TEXT NOT NULL, seq INTEGER NOT NULL)""",
]


class JournalError(Exception):
    pass


def _text(details: dict) -> str:
    def convert(value):
        if isinstance(value, Decimal):
            return str(value)
        raise TypeError(f"cannot record a {type(value).__name__}")
    return json.dumps(details, sort_keys=True, separators=(",", ":"), default=convert)


def _code(*parts) -> str:
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()


class Journal:
    def __init__(self, database: Database, clock: Clock):
        self.db, self.clock = database, clock
        for table in TABLES:
            self.db.run(table)

    # ---- records ----
    def _append(self, run_id: str, kind: str, details: dict, intent_id: str | None = None) -> int:
        """Call only inside a transaction."""
        last = self.db.run("SELECT seq, code FROM events ORDER BY seq DESC LIMIT 1")
        seq, previous = (last[0][0] + 1, last[0][1]) if last else (1, "")
        at, body = self.clock.now().isoformat(), _text(details)
        code = _code(seq, at, run_id, kind, intent_id, body, previous)
        self.db.run("INSERT INTO events VALUES (?,?,?,?,?,?,?,?)",
                    (seq, at, run_id, kind, intent_id, body, previous, code))
        return seq

    def record(self, run_id: str, kind: str, details: dict) -> int:
        """A decision, warning or step. Never put passwords, tokens or account numbers in details."""
        if kind.startswith(("order_", "fill")):
            raise JournalError("order records are made only by the order methods")
        with self.db.transaction():
            return self._append(run_id, kind, details)

    def events(self, run_id: str | None = None) -> list[dict]:
        sql, values = "SELECT seq, at, run_id, kind, intent_id, details FROM events", ()
        if run_id is not None:
            sql, values = sql + " WHERE run_id = ?", (run_id,)
        return [{"seq": r[0], "at": r[1], "run_id": r[2], "kind": r[3], "intent_id": r[4], "details": json.loads(r[5])}
                for r in self.db.run(sql + " ORDER BY seq", values)]

    # ---- orders ----
    def plan_order(self, run_id: str, intent_id: str, *, symbol: str, side: str, quantity: int,
                   purpose: str, order_type: str, limit_price=None, trigger_price=None) -> bool:
        """Saves the plan. Returns False if this exact plan already exists (do NOT send it again)."""
        if not intent_id or not symbol:
            raise JournalError("intent ID and symbol are required")
        if side not in SIDES or purpose not in PURPOSES or order_type not in ORDER_TYPES:
            raise JournalError(f"unknown side, purpose or order type: {side}, {purpose}, {order_type}")
        if type(quantity) is not int or quantity <= 0:
            raise JournalError("quantity must be a whole number above zero")
        prices = {"limit_price": limit_price, "trigger_price": trigger_price}
        for name, price in prices.items():
            if price is not None:
                if to_decimal(price) <= 0:
                    raise JournalError(f"{name} must be above zero")
                prices[name] = str(to_decimal(price))
        if order_type in {"LIMIT", "PRICE_CAPPED"} and prices["limit_price"] is None:
            raise JournalError("this order type needs a limit price")
        if order_type == "STOP" and prices["trigger_price"] is None:
            raise JournalError("a stop order needs a trigger price")
        plan = _text({"symbol": symbol, "side": side, "quantity": quantity, "purpose": purpose,
                      "order_type": order_type, **prices})
        with self.db.transaction():
            existing = self.db.run("SELECT plan FROM orders WHERE intent_id = ?", (intent_id,))
            if existing:
                if existing[0][0] != plan:
                    raise JournalError(f"intent ID {intent_id} was already used for a different order")
                return False
            self.db.run("INSERT INTO orders VALUES (?,?,?)", (intent_id, plan, "planned"))
            self._append(run_id, "order_planned", json.loads(plan), intent_id)
        return True

    def order(self, intent_id: str) -> dict:
        rows = self.db.run("SELECT plan, state FROM orders WHERE intent_id = ?", (intent_id,))
        if not rows:
            raise JournalError(f"no order with intent ID {intent_id}")
        filled = self.db.run("SELECT COALESCE(SUM(quantity), 0) FROM fills WHERE intent_id = ?", (intent_id,))
        return {"intent_id": intent_id, **json.loads(rows[0][0]), "state": rows[0][1], "filled_quantity": int(filled[0][0])}

    def open_orders(self) -> list[dict]:
        """Every order that is not finished."""
        ids = [r[0] for r in self.db.run("SELECT intent_id, state FROM orders ORDER BY intent_id") if r[1] not in FINISHED]
        return [self.order(i) for i in ids]

    def _move(self, run_id: str, intent_id: str, new_state: str, details: dict) -> None:
        order = self.order(intent_id)
        current = order["state"]
        if new_state not in NEXT_STATES[current]:
            raise JournalError(f"order {intent_id} cannot go from {current} to {new_state}")
        if new_state in {"rejected", "accepted"} and order["filled_quantity"]:
            raise JournalError(f"order {intent_id} already has filled shares, so it cannot become {new_state}")
        self.db.run("UPDATE orders SET state = ? WHERE intent_id = ?", (new_state, intent_id))
        self._append(run_id, "order_state", {"from": current, "to": new_state, **details}, intent_id)

    def change_state(self, run_id: str, intent_id: str, new_state: str, reason: str = "") -> None:
        if new_state in {"partly_filled", "filled"}:
            raise JournalError("filled states come only from record_fill, so quantities always match")
        with self.db.transaction():
            self._move(run_id, intent_id, new_state, {"reason": reason})

    def confirm_partly_filled(self, run_id: str, intent_id: str) -> None:
        """For an unknown order that already has fills, once the broker shows the rest is still working."""
        with self.db.transaction():
            order = self.order(intent_id)
            if order["state"] != "unknown" or not 0 < order["filled_quantity"] < order["quantity"]:
                raise JournalError(f"order {intent_id} is not an unknown order with part of it filled")
            self._move(run_id, intent_id, "partly_filled", {"reason": "seen working at the broker"})

    def record_fill(self, run_id: str, intent_id: str, fill_id: str, quantity: int, price, charges="0") -> bool:
        """Returns False if this fill was already recorded. A late fill on a cancelled order is still recorded."""
        price, charges = to_decimal(price), to_decimal(charges)
        if type(quantity) is not int or quantity <= 0 or price <= 0 or charges < 0:
            raise JournalError("fill quantity and price must be above zero, charges zero or more")
        with self.db.transaction():
            seen = self.db.run("SELECT intent_id, quantity, price, charges FROM fills WHERE fill_id = ?", (fill_id,))
            if seen:
                if (seen[0][0], seen[0][1], Decimal(seen[0][2]), Decimal(seen[0][3])) != (intent_id, quantity, price, charges):
                    raise JournalError(f"fill ID {fill_id} was already used with different values")
                return False
            order = self.order(intent_id)
            if order["state"] not in {"sending", "accepted", "partly_filled", "unknown", "cancelled"}:
                raise JournalError(f"a fill is impossible for an order that is {order['state']}")
            total = order["filled_quantity"] + quantity
            if total > order["quantity"]:
                raise JournalError(f"fills ({total}) would exceed the order quantity ({order['quantity']})")
            seq = self._append(run_id, "fill", {"fill_id": fill_id, "quantity": quantity, "price": price,
                                                "charges": charges}, intent_id)
            self.db.run("INSERT INTO fills VALUES (?,?,?,?,?,?)",
                        (fill_id, intent_id, quantity, str(price), str(charges), seq))
            if order["state"] != "cancelled":
                new_state = "filled" if total == order["quantity"] else "partly_filled"
                if new_state != order["state"]:
                    self._move(run_id, intent_id, new_state, {"reason": "fill"})
        return True

    def fills(self) -> list[dict]:
        rows = self.db.run("SELECT f.fill_id, f.intent_id, f.quantity, f.price, f.charges, o.plan "
                           "FROM fills f JOIN orders o ON o.intent_id = f.intent_id ORDER BY f.seq")
        result = []
        for fill_id, intent_id, quantity, price, charges, plan in rows:
            plan = json.loads(plan)
            result.append({"fill_id": fill_id, "intent_id": intent_id, "symbol": plan["symbol"], "side": plan["side"],
                           "quantity": quantity, "price": Decimal(price), "charges": Decimal(charges)})
        return result

    # ---- health ----
    def problems(self) -> list[str]:
        """Empty list means the records agree with each other."""
        found, previous, expected = [], "", 1
        planned, states, fills = {}, {}, {}
        for seq, at, run_id, kind, intent_id, body, previous_code, code in self.db.run("SELECT * FROM events ORDER BY seq"):
            if seq != expected or previous_code != previous or code != _code(seq, at, run_id, kind, intent_id, body, previous_code):
                found.append(f"record chain is broken at record {seq}")
                break
            previous, expected = code, seq + 1
            details = json.loads(body)
            if kind == "order_planned":
                planned[intent_id], states[intent_id] = body, "planned"
            elif kind == "order_state":
                states[intent_id] = details["to"]
            elif kind == "fill":
                fills[details["fill_id"]] = (intent_id, details["quantity"], details["price"], details["charges"])
        if found:
            return found
        if {r[0]: (r[1], r[2]) for r in self.db.run("SELECT * FROM orders")} != {i: (planned[i], states[i]) for i in planned}:
            found.append("the order table does not match the record history")
        if {r[0]: tuple(r[1:5]) for r in self.db.run("SELECT * FROM fills")} != fills:
            found.append("the fill table does not match the record history")
        return found
