"""
money.py

WHAT IT DOES : Does exact money, price step and lot size calculations.
WHY NEEDED   : Rounding errors must not affect size or limits.
CHANGE IT    : when you want to change rounding rules.
BUILD STAGE  : 2 (Foundation)
STATUS       : BUILT (stage 2). Real price steps and lot sizes must come from the broker later; none are written here.
"""
from decimal import ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP, Decimal

PAISE = Decimal("0.01")


def to_decimal(value) -> Decimal:
    """Accepts text, whole numbers or Decimal. Floats are refused because they are not exact."""
    if isinstance(value, bool) or isinstance(value, float):
        raise TypeError(f"use text or Decimal for money, not {type(value).__name__}: {value!r}")
    number = Decimal(value)
    if not number.is_finite():
        raise ValueError(f"not a usable number: {value!r}")
    return number


def to_paise(value) -> Decimal:
    return to_decimal(value).quantize(PAISE, rounding=ROUND_HALF_UP)


def round_price(price, tick, direction: str) -> Decimal:
    """Moves a price onto the exchange's price step. direction is 'down' or 'up' and must be chosen on purpose."""
    price, tick = to_decimal(price), to_decimal(tick)
    if price <= 0 or tick <= 0:
        raise ValueError("price and price step must be above zero")
    rounding = {"down": ROUND_FLOOR, "up": ROUND_CEILING}[direction]
    return (price / tick).to_integral_value(rounding=rounding) * tick


def round_quantity_down(quantity, lot_size: int = 1) -> int:
    """Largest whole number of lots that does not exceed the quantity. Never rounds up."""
    if lot_size < 1:
        raise ValueError("lot size must be at least 1")
    quantity = to_decimal(quantity)
    if quantity <= 0:
        return 0
    return int(quantity // lot_size) * lot_size
