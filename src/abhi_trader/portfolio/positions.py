"""
positions.py

WHAT IT DOES : Keeps current cash, positions and profit or loss.
WHY NEEDED   : Limits depend on knowing the true position.
CHANGE IT    : when you want to change how profit or loss is calculated.
BUILD STAGE  : 2 (Foundation)
STATUS       : BUILT (stage 2). Worked out from recorded fills using average price, intraday stocks only.
               NOT included: unrealised profit or loss (needs live prices) and comparison with the broker (stage 6).
               The broker's records, not these, are the fact.
"""
from dataclasses import dataclass, field
from decimal import Decimal


@dataclass
class Holding:
    quantity: int = 0                 # above zero: bought; below zero: sold short
    average_price: Decimal = Decimal("0")


@dataclass
class Account:
    capital: Decimal
    holdings: dict = field(default_factory=dict)
    gross_profit: Decimal = Decimal("0")      # closed quantity only
    charges: Decimal = Decimal("0")

    @property
    def net_realised(self) -> Decimal:
        return self.gross_profit - self.charges

    @property
    def money_in_positions(self) -> Decimal:
        """Bought and short positions both use money, because nothing is borrowed."""
        return sum((abs(h.quantity) * h.average_price for h in self.holdings.values()), Decimal("0"))

    @property
    def available_cash(self) -> Decimal:
        return self.capital + self.net_realised - self.money_in_positions

    def apply(self, fill: dict) -> None:
        change = fill["quantity"] if fill["side"] == "BUY" else -fill["quantity"]
        price = fill["price"]
        holding = self.holdings.get(fill["symbol"], Holding())
        old = holding.quantity
        if old == 0 or (old > 0) == (change > 0):                       # opening or adding
            total = abs(old) + abs(change)
            holding.average_price = (holding.average_price * abs(old) + price * abs(change)) / total
        else:                                                           # reducing, closing or reversing
            closed = min(abs(old), abs(change))
            direction = 1 if old > 0 else -1
            self.gross_profit += (price - holding.average_price) * closed * direction
            if abs(change) > abs(old):
                holding.average_price = price
        holding.quantity = old + change
        self.charges += fill["charges"]
        if holding.quantity:
            self.holdings[fill["symbol"]] = holding
        else:
            self.holdings.pop(fill["symbol"], None)


def account_from_fills(capital: Decimal, fills: list[dict]) -> Account:
    account = Account(capital=capital)
    for fill in fills:
        account.apply(fill)
    return account
