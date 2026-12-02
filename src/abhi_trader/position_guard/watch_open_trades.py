"""
watch_open_trades.py

WHAT IT DOES : Checks every open trade once: what to do now, and which warnings to show.
WHY NEEDED   : Open trades need attention even when news or AI is slow, and one bad trade must not hide others.
CHANGE IT    : when you want to change what is checked for each open trade.
BUILD STAGE  : 6 (Risk, orders and protection)
STATUS       : PARTLY BUILT (stage 6), tested with made-up prices. It must be given the prices; no live feed
               is connected and nothing calls it repeatedly yet.

In the suggestions-first phase the result is advice: the owner closes the trade at the broker.
"""
from datetime import datetime, time
from typing import NamedTuple

from .exit_rules import EXIT, UNKNOWN, decide_exit
from .price_warnings import warnings_for


class Advice(NamedTuple):
    symbol: str
    action: str                # exit, hold or unknown
    reason: str
    warnings: tuple

    @property
    def urgent(self) -> bool:
        return self.action in (EXIT, UNKNOWN)


def watch(trades, prices: dict, now: datetime, settings, news: dict | None = None) -> list:
    """Exits come first in the list, then trades that cannot be checked."""
    start_closing = time.fromisoformat(settings.times.start_closing_intraday_trades)
    max_age = settings.data.live_quotes.max_age_seconds
    share = settings.rules.exits.warn_at_fraction_of_planned_loss
    result = []
    for trade in trades:
        try:
            item = (news or {}).get(trade.symbol)
            price = prices.get(trade.symbol)
            decision = decide_exit(trade, price, now, start_closing, max_age, item)
            found = warnings_for(trade, price, now, max_age, share, item)
            result.append(Advice(trade.symbol, decision.action, decision.reason, tuple(found)))
        except Exception as error:               # a broken record must never stop the other trades being checked
            result.append(Advice(trade.symbol, UNKNOWN,
                                 f"could not check this trade ({type(error).__name__}): check it at the broker", ()))
    return sorted(result, key=lambda a: {EXIT: 0, UNKNOWN: 1}.get(a.action, 2))
