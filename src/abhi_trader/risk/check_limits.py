"""
check_limits.py

WHAT IT DOES : Checks daily loss, total fall, position, sector and trade-count limits, and re-checks a size.
WHY NEEDED   : It has the final say on every new trade.
CHANGE IT    : when you want to add a new kind of limit (amounts are in config/risk_limits.toml).
BUILD STAGE  : 6 (Risk, orders and protection)
STATUS       : BUILT (stage 6), tested with made-up positions. The day's figures must be supplied by the caller;
               nothing reads them from a broker yet.

Any figure that is not known blocks new trades.
"""
from datetime import date, time
from decimal import Decimal
from typing import NamedTuple

from .calculate_trade_size import loss_at_stop
from .confidence_levels import HIGH, TRADEABLE

MARKET_OPEN = time(9, 15)


class Exposure(NamedTuple):
    """An open trade, or a suggestion that is still waiting."""
    symbol: str
    sector: str
    planned_risk: Decimal
    current_loss: Decimal          # 0 when it is not losing
    value: Decimal


class DayState(NamedTuple):
    day: date
    net_realised_today: Decimal | None        # after charges; below zero is a loss
    account_value: Decimal | None
    highest_account_value: Decimal | None
    available_cash: Decimal | None            # after money already in positions
    open: tuple | None                        # Exposure for each open trade
    new_trades_today: int | None
    losing_trades_today: int | None
    trades_since_pause: int | None            # taken after the losing-trade pause began
    stopped_out_today: frozenset | None
    paused_for_review: bool | None            # stays true until the owner clears it


class Allowance(NamedTuple):
    risk: Decimal             # 0 when anything blocks
    blockers: tuple


def daily_room(state: DayState, settings) -> Decimal:
    """Limit, minus today's net realised loss, minus what open trades may still lose. Profit adds no room."""
    lost = max(Decimal(0), -state.net_realised_today)
    at_risk = sum((max(e.planned_risk, e.current_loss) for e in state.open), Decimal(0))
    return Decimal(settings.risk.daily.stop_new_trades_at_loss_rupees) - lost - at_risk


def allowance(state: DayState, level: str, symbol: str, sector, settings, now, stop_reason) -> Allowance:
    unknown = [name for name, value in state._asdict().items() if value is None]
    if unknown:
        return Allowance(Decimal(0), (f"not known: {', '.join(unknown)}",))
    risk, daily, positions = settings.risk.per_trade_risk_rupees, settings.risk.daily, settings.risk.positions
    blockers = []
    if stop_reason:
        blockers.append(f"Stop is on: {stop_reason}")
    if state.day != now.date():
        blockers.append("the day's figures are from another day")
    if not MARKET_OPEN <= now.time() < time.fromisoformat(settings.times.no_new_intraday_entries_after):
        blockers.append("outside the time for new entries")
    if level not in TRADEABLE:
        blockers.append(f"confidence is {level}: only high and medium may trade")
    if state.paused_for_review:
        blockers.append("paused until the owner has reviewed")
    if state.highest_account_value - state.account_value >= settings.risk.total.pause_for_review_at_fall_rupees:
        blockers.append("the account has fallen too far from its highest value: pause for review")
    if len(state.open) >= positions.max_open:
        blockers.append("the most open positions are already in use")
    if any(e.symbol == symbol for e in state.open):
        blockers.append(f"{symbol} is already open or waiting")
    if symbol in state.stopped_out_today and not settings.rules.exits.reenter_same_stock_after_stop_same_day:
        blockers.append(f"{symbol} already hit its stop today")
    if not sector:
        blockers.append("the stock's sector is not known")
    elif sum(e.sector == sector for e in state.open) >= positions.max_per_sector:
        blockers.append(f"the limit for the sector {sector} is reached")
    if state.new_trades_today >= daily.max_new_trades:
        blockers.append("the most new trades for today are already taken")
    if state.losing_trades_today >= daily.losing_trades_before_pause:
        if level != HIGH:
            blockers.append("after the losing trades, only a high-confidence trade may follow")
        elif state.trades_since_pause >= daily.extra_high_confidence_trades_after_pause:
            blockers.append("the extra trade after the losing trades is already used")
    room = daily_room(state, settings)
    if room <= 0:
        blockers.append("no room is left under the daily loss limit")
    if blockers:
        return Allowance(Decimal(0), tuple(blockers))
    per_trade = Decimal({"high": risk.high_confidence, "medium": risk.medium_confidence}[level])
    return Allowance(min(per_trade, room), ())


def verify_size(quantity: int, direction: str, entry: Decimal, stop: Decimal, allowed_risk: Decimal,
                cash: Decimal, per_stock_cap: Decimal, liquidity_quantity: int, costs) -> list:
    """A second look at a proposed size. Empty list means it fits."""
    if type(quantity) is not int or quantity <= 0:
        return ["the quantity is not a whole number above zero"]
    problems = []
    if loss_at_stop(quantity, direction, entry, stop, costs) > allowed_risk:
        problems.append("the loss at the stop is above the allowed risk")
    if quantity * entry > cash:
        problems.append("it needs more than the available cash")
    if quantity * entry > per_stock_cap:
        problems.append("it is above the limit for one stock")
    if quantity > liquidity_quantity:
        problems.append("it is above what liquidity allows")
    return problems
