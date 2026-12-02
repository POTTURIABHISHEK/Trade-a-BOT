"""
calculate_trade_size.py

WHAT IT DOES : Calculates the quantity from risk, stop distance, charges, cash and liquidity.
WHY NEEDED   : Wrong size is how a small mistake becomes a big loss.
CHANGE IT    : when you want to change the size formula (amounts are in config/risk_limits.toml).
BUILD STAGE  : 6 (Risk, orders and protection)
STATUS       : BUILT (stage 6), tested with made-up prices. Charge rates are supplied by the caller;
               confirmed current rates are NOT recorded yet. Intraday shares only, not options.

The loss at the stop includes charges and assumed slippage. A real loss can be larger.
"""
from decimal import Decimal
from typing import NamedTuple

from ..shared.money import to_decimal

HUNDRED = Decimal(100)


class Costs(NamedTuple):
    """All values are Decimal. Percentages are of the value of one side."""
    brokerage_per_order_rupees: Decimal
    brokerage_percent: Decimal
    securities_tax_sell_percent: Decimal
    exchange_percent: Decimal
    sebi_percent: Decimal
    stamp_buy_percent: Decimal
    gst_percent: Decimal
    slippage_percent_per_side: Decimal

    @classmethod
    def from_text(cls, **values):
        costs = cls(**{name: to_decimal(value) for name, value in values.items()})
        if any(value < 0 for value in costs):
            raise ValueError("a cost cannot be negative")
        return costs

    def charges(self, buy_value: Decimal, sell_value: Decimal) -> Decimal:
        brokerage = sum(min(self.brokerage_per_order_rupees, value * self.brokerage_percent / HUNDRED)
                        for value in (buy_value, sell_value))
        both = buy_value + sell_value
        exchange_and_sebi = both * (self.exchange_percent + self.sebi_percent) / HUNDRED
        return (brokerage + exchange_and_sebi + sell_value * self.securities_tax_sell_percent / HUNDRED
                + buy_value * self.stamp_buy_percent / HUNDRED
                + (brokerage + exchange_and_sebi) * self.gst_percent / HUNDRED)


def check_prices(direction: str, entry: Decimal, stop: Decimal):
    if direction not in ("buy", "short"):
        raise ValueError(f"unknown direction: {direction}")
    if entry <= 0 or stop <= 0 or (stop >= entry if direction == "buy" else stop <= entry):
        raise ValueError(f"for a {direction}, the stop {stop} is on the wrong side of the entry {entry}")


def loss_at_stop(quantity: int, direction: str, entry: Decimal, stop: Decimal, costs: Costs) -> Decimal:
    """Money lost if the entry fills at `entry` and the stop is hit, with slippage on both sides and charges."""
    check_prices(direction, entry, stop)
    slip = costs.slippage_percent_per_side / HUNDRED
    if direction == "buy":
        bought, sold = entry * (1 + slip) * quantity, stop * (1 - slip) * quantity
    else:
        sold, bought = entry * (1 - slip) * quantity, stop * (1 + slip) * quantity
    return bought - sold + costs.charges(bought, sold)


def quantity_for(direction: str, entry: Decimal, stop: Decimal, allowed_risk: Decimal, cash: Decimal,
                 per_stock_cap: Decimal, liquidity_quantity: int, costs: Costs) -> int:
    """The largest quantity that fits the risk, the cash, the per-stock cap and the liquidity. 0 means skip."""
    check_prices(direction, entry, stop)
    if allowed_risk <= 0 or cash <= 0 or per_stock_cap <= 0 or liquidity_quantity <= 0:
        return 0
    low, high = 0, min(int(min(cash, per_stock_cap) // entry), int(allowed_risk // abs(entry - stop)),
                       int(liquidity_quantity))
    while low < high:                      # the loss grows with the quantity, so halving finds the edge
        middle = (low + high + 1) // 2
        if loss_at_stop(middle, direction, entry, stop, costs) <= allowed_risk:
            low = middle
        else:
            high = middle - 1
    return low
