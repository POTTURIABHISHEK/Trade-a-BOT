"""
price_warnings.py

WHAT IT DOES : Raises warnings about an open trade: no fresh price, half the planned loss, unconfirmed bad news.
WHY NEEDED   : This is part of the first safeguard: tell the owner before the stop is reached.
CHANGE IT    : when you want to change when a warning is raised (the half-loss share is in config/trading_rules.toml).
BUILD STAGE  : 6 (Risk, orders and protection)
STATUS       : PARTLY BUILT (stage 6), tested with made-up prices. NOT built: flickering, sharp or erratic
               moves, unusual volume, thinning buyers or sellers and big-player activity. How to measure
               them is not decided, and no live price feed is connected.
"""
from decimal import Decimal

from .exit_rules import usable_price


def warnings_for(trade, price, now, max_age_seconds: int, warn_at_share_of_loss: float, news=None) -> list:
    found = []
    current = usable_price(price, now, max_age_seconds)
    if current is None:
        found.append("no fresh price: check this trade and its stop at the broker yourself")
    else:
        planned = abs(trade.entry_price - trade.stop)
        against = (trade.entry_price - current) * (1 if trade.direction == "buy" else -1)
        # once the stop has moved past the entry there is no planned loss left to warn about
        losing_side = (trade.entry_price - trade.stop) * (1 if trade.direction == "buy" else -1) > 0
        if losing_side and against >= planned * Decimal(str(warn_at_share_of_loss)):
            found.append("half of the planned loss is reached: check the time, market and sector")
    if news is not None and news.against_the_trade is not False and news.price_confirms is not True \
            and news.reliable_and_high_impact is not False:
        found.append("there may be important news against this trade and the price has not confirmed it: watch closely")
    return found
