"""
simulated_broker.py

WHAT IT DOES : Pretends to be the broker, including rejections, lost replies and partly filled orders.
WHY NEEDED   : Order handling must be proven without real money.
CHANGE IT    : when you want to make the pretend broker more realistic.
BUILD STAGE  : 6 (Risk, orders and protection)
STATUS       : BUILT (stage 6) for drills. It is NOT a picture of Kotak: Kotak's order types, replies and stop
               behaviour have not been checked. A triggered stop here always fills; a real one may not.

On purpose it does NOT block repeated or reversing orders, so the drills show that OUR code prevents them.
"""
from decimal import Decimal

OPEN, FILLED, CANCELLED, REJECTED = "open", "filled", "cancelled", "rejected"


class BrokerRejected(Exception):
    pass


class BrokerNoReply(Exception):
    """The reply was lost: the order may or may not have arrived."""


class SimulatedBroker:
    def __init__(self):
        self.book, self.trade_list = [], []
        # faults, switched on by a drill
        self.reject_purposes = set()       # for example {"STOP"}: reject orders of these types
        self.lose_next_reply = False       # the order arrives, the reply does not
        self.drop_next_order = False       # the order does not arrive, and there is no reply
        self.fail_cancel = False           # a cancel gets no reply and does nothing
        self.fill_on_cancel = False        # the order fills just before the cancel arrives
        self.offline = False

    def _check_online(self):
        if self.offline:
            raise BrokerNoReply("the broker cannot be reached")

    def place(self, client_id: str, symbol: str, side: str, quantity: int, order_type: str,
              limit_price=None, trigger_price=None):
        self._check_online()
        if self.drop_next_order:
            self.drop_next_order = False
            raise BrokerNoReply("no reply")
        status = REJECTED if order_type in self.reject_purposes else OPEN
        self.book.append({"client_id": client_id, "symbol": symbol, "side": side, "quantity": quantity,
                          "order_type": order_type, "limit_price": limit_price, "trigger_price": trigger_price,
                          "filled": 0, "status": status})
        if self.lose_next_reply:
            self.lose_next_reply = False
            raise BrokerNoReply("no reply")
        if status == REJECTED:
            raise BrokerRejected("rejected by the pretend broker")

    def _fill(self, order, quantity: int, price: Decimal):
        order["filled"] += quantity
        if order["filled"] == order["quantity"]:
            order["status"] = FILLED
        self.trade_list.append({"fill_id": f"sim-{len(self.trade_list) + 1}", "client_id": order["client_id"],
                                "symbol": order["symbol"], "side": order["side"], "quantity": quantity,
                                "price": price})

    def price_moves(self, symbol: str, price: Decimal, shares_available: int | None = None):
        """Fills the open orders that this price reaches, in the order they were placed."""
        left = shares_available
        for order in self.book:
            if order["symbol"] != symbol or order["status"] != OPEN or left == 0:
                continue
            buying = order["side"] == "BUY"
            if order["order_type"] == "STOP":
                trigger = Decimal(order["trigger_price"])
                reached = price >= trigger if buying else price <= trigger
            else:
                limit = Decimal(order["limit_price"])
                reached = price <= limit if buying else price >= limit
            if reached:
                quantity = order["quantity"] - order["filled"]
                if left is not None:
                    quantity = min(quantity, left)
                    left -= quantity
                self._fill(order, quantity, price)

    def cancel(self, client_id: str) -> str:
        """Returns the final status: "cancelled", or what the order had already become."""
        self._check_online()
        if self.fail_cancel:
            raise BrokerNoReply("no reply to the cancel")
        order = next((o for o in self.book if o["client_id"] == client_id), None)
        if order is None:
            raise BrokerNoReply("the broker does not show this order")
        if order["status"] == OPEN:
            if self.fill_on_cancel:
                self.fill_on_cancel = False
                self._fill(order, order["quantity"] - order["filled"],
                           Decimal(order["trigger_price"] or order["limit_price"]))
            else:
                order["status"] = CANCELLED
        return order["status"]

    def orders(self) -> list:
        self._check_online()
        return [dict(o) for o in self.book]

    def trades(self) -> list:
        self._check_online()
        return [dict(t) for t in self.trade_list]

    def positions(self) -> dict:
        self._check_online()
        held = {}
        for trade in self.trade_list:
            held[trade["symbol"]] = held.get(trade["symbol"], 0) + trade["quantity"] * (1 if trade["side"] == "BUY" else -1)
        return {symbol: quantity for symbol, quantity in held.items() if quantity}
