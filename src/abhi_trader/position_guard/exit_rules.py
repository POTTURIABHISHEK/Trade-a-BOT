"""
exit_rules.py

WHAT IT DOES : Decides whether an open trade must be closed now, and only lets a stop move to reduce risk.
WHY NEEDED   : A late exit, or a stop that is loosened, can increase a loss.
CHANGE IT    : when you want to change when trades are closed.
BUILD STAGE  : 6 (Risk, orders and protection)
STATUS       : PARTLY BUILT (stage 6): stop, target, closing time and confirmed bad news, tested with made-up
               prices. NOT built: trailing methods and strategy warning signs (no approved rule defines them).
               It only decides. Making sure there is never a second exit is the order manager's job.

The stop never waits for news or AI.
"""
from datetime import datetime, time
from decimal import Decimal
from typing import NamedTuple

EXIT, HOLD, UNKNOWN = "exit", "hold", "unknown"


class OpenTrade(NamedTuple):
    symbol: str
    direction: str                      # "buy" or "short"
    quantity: int
    entry_price: Decimal
    stop: Decimal
    target: Decimal | None = None
    close_after: datetime | None = None     # a time limit from the rule, if it has one


class Price(NamedTuple):
    value: Decimal
    at: datetime


class News(NamedTuple):
    reliable_and_high_impact: bool | None
    against_the_trade: bool | None
    price_confirms: bool | None         # how this is measured is not defined yet; None means not known


class ExitDecision(NamedTuple):
    action: str
    reason: str


def usable_price(price, now: datetime, max_age_seconds: int):
    """The price, or None when it is missing, impossible, from the future or too old."""
    if price is None or price.value is None or price.value <= 0:
        return None
    age = (now - price.at).total_seconds()
    return price.value if 0 <= age <= max_age_seconds else None


def decide_exit(trade: OpenTrade, price, now: datetime, start_closing: time, max_age_seconds: int,
                news=None) -> ExitDecision:
    if trade.direction not in ("buy", "short"):
        raise ValueError(f"unknown direction: {trade.direction}")
    sign = 1 if trade.direction == "buy" else -1
    current = usable_price(price, now, max_age_seconds)
    if current is not None and (current - trade.stop) * sign <= 0:
        return ExitDecision(EXIT, "the stop is hit")
    # time exits do not need a price
    if now.time() >= start_closing:
        return ExitDecision(EXIT, "it is time to close intraday trades")
    if trade.close_after is not None and now >= trade.close_after:
        return ExitDecision(EXIT, "the rule's time limit has passed")
    if news is not None and news.reliable_and_high_impact is True and news.against_the_trade is True \
            and news.price_confirms is True:
        return ExitDecision(EXIT, "reliable high-impact news is against the trade and the price confirms it")
    if current is None:
        return ExitDecision(UNKNOWN, "there is no fresh price: the stop and target cannot be checked")
    if trade.target is not None and (current - trade.target) * sign >= 0:
        return ExitDecision(EXIT, "the target is reached")
    return ExitDecision(HOLD, "no exit rule is met")


def move_stop(trade: OpenTrade, new_stop: Decimal, current_price: Decimal) -> OpenTrade:
    """A stop may move only towards less risk, and must stay on the protective side of the price."""
    sign = 1 if trade.direction == "buy" else -1
    if (new_stop - trade.stop) * sign < 0:
        raise ValueError("a stop may not be moved to allow more loss")
    if new_stop <= 0 or (current_price - new_stop) * sign <= 0:
        raise ValueError("the new stop is already beyond the current price")
    return trade._replace(stop=new_stop)
