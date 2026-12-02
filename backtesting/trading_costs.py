"""
trading_costs.py

WHAT IT DOES : Calculates intraday share charges and makes each fill worse by an assumed slippage.
WHY NEEDED   : A profit before costs can be a loss after them.
CHANGE IT    : when broker or tax charges change (numbers are in config/orb_test.toml).
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : PARTLY BUILT (stage 5, first part): intraday shares only. Delay is not modelled separately.
               Rates confirmed by the owner from Kotak's charges page (1 Dec 2026); contract-note rounding
               is not copied. Slippage is an assumption, not a measurement.
"""


def round_trip_charges(buy_value: float, sell_value: float, charges) -> float:
    """Rupees for one buy order plus one sell order, in either order (long or short)."""
    # brokerage_percent None means a flat amount per order (Kotak intraday and F&O: Rs 10, owner, 1 Dec 2026);
    # otherwise the lower of the flat amount and the percentage of the order
    percent = getattr(charges, "brokerage_percent", None)
    brokerage = sum(charges.brokerage_per_order_rupees if percent is None
                    else min(charges.brokerage_per_order_rupees, value * percent / 100)
                    for value in (buy_value, sell_value))
    both = buy_value + sell_value
    exchange = both * charges.exchange_percent / 100
    sebi = both * charges.sebi_percent / 100
    tax = sell_value * charges.securities_tax_sell_percent / 100
    stamp = buy_value * charges.stamp_buy_percent / 100
    gst = (brokerage + exchange + sebi) * charges.gst_percent / 100
    return brokerage + exchange + sebi + tax + stamp + gst


def worse_price(price: float, buying: bool, slippage_percent: float) -> float:
    return price * (1 + slippage_percent / 100) if buying else price * (1 - slippage_percent / 100)
