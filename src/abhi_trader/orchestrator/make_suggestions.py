"""
make_suggestions.py

WHAT IT DOES : Runs the decision steps in order and returns trade suggestions, or "No trade" with the reasons.
WHY NEEDED   : One place decides the order of the checks, and records every decision.
CHANGE IT    : when you want to change what a suggestion shows or the order of the checks.
BUILD STAGE  : 6 (Risk, orders and protection)
STATUS       : BUILT (stage 6), tested with made-up rules and facts. It cannot run on a real day yet: no rule
               is approved, confidence numbers are not decided and no live data is connected.

It never sends an order. The owner places suggested trades.
"""
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from typing import NamedTuple

from ..risk.calculate_trade_size import loss_at_stop, quantity_for
from ..risk.check_limits import Exposure, allowance, verify_size
from ..risk.confidence_levels import APPROVED_DEFINITIONS, HIGH, level_for
from ..shared.clock import require_aware
from ..shared.money import round_price, to_decimal
from ..strategies.match_and_rank import Fact, match, read


class Suggestion(NamedTuple):
    symbol: str
    direction: str
    quantity: int
    entry_limit: Decimal
    stop: Decimal
    target: Decimal | None
    exit_rule: str
    confidence: str
    similar_trades: int
    loss_at_stop: Decimal
    rule: str
    rule_version: str
    conditions_passed: tuple
    made_at: datetime
    expires_at: datetime


class Decision(NamedTuple):
    suggestions: tuple               # empty means No trade
    no_trade_reasons: tuple          # why nothing at all may be suggested
    rejected: dict                   # symbol -> [reasons]


def _market_life(settings) -> timedelta:
    return timedelta(minutes=settings.times.entry_chart_minutes,
                     seconds=settings.data.candles.intraday_late_allowance_seconds)


def with_market_facts(facts_by_symbol: dict, market, settings) -> dict:
    """"market." facts come ONLY from the market condition. Any supplied by the caller are thrown away."""
    expires = market.as_of + _market_life(settings)
    ours = {name: Fact(value, market.as_of, expires) for name, value in market.rule_values().items()}
    return {symbol: {**{n: f for n, f in facts.items() if not n.startswith("market.")}, **ours}
            for symbol, facts in facts_by_symbol.items()}


def safety_blockers(market, settings, now: datetime) -> list:
    """Checks that apply to every rule."""
    if market is None:
        return ["the market condition is not known"]
    if market.as_of > now or now - market.as_of > _market_life(settings):
        return ["the market condition is old or from the future"]
    return list(market.blockers)


def _money_fact(facts, name, now):
    """A price as exact money, or None. Numbers are turned into text first."""
    value = read(facts, name, now)
    if value is None or isinstance(value, bool):
        return None
    try:
        number = to_decimal(str(value))
    except (ValueError, ArithmeticError):
        return None
    return number if number > 0 else None


def _prices(card, facts, now):
    """(entry limit, stop, price step), or a reason for no trade."""
    price, step = _money_fact(facts, "stock.price", now), _money_fact(facts, "stock.price_step", now)
    trigger = _money_fact(facts, card.plan.entry_price_fact, now)
    stop = _money_fact(facts, card.plan.stop_price_fact, now)
    if None in (price, step, trigger, stop):
        return "the price, price step, entry level or stop is not known"
    buy = card.direction == "buy"
    if not (stop < trigger if buy else stop > trigger):
        return "the stop is on the wrong side of the entry level"
    distance = trigger * to_decimal(str(card.plan.maximum_entry_distance_percent)) / 100
    limit = round_price(trigger + distance if buy else trigger - distance, step, "down" if buy else "up")
    stop = round_price(stop, step, "down" if buy else "up")       # away from the entry, so size is not too big
    if not (price >= trigger if buy else price <= trigger):
        return "the entry has not been triggered"
    if not (price <= limit if buy else price >= limit):
        return "the price has already moved too far: missed"
    return limit, stop, step


def _one(card, level, symbol, facts, state, costs, cap, settings, stop_reason, now):
    """((suggestion, its exposure), None) or (None, [reasons])."""
    if read(facts, "stock.data_usable", now) is not True:
        return None, ["the stock's data is not confirmed usable"]
    sector = read(facts, "stock.sector", now)
    allowed = allowance(state, level, symbol, sector, settings, now, stop_reason)
    if allowed.blockers:
        return None, list(allowed.blockers)
    liquidity = read(facts, "stock.maximum_quantity", now)
    if type(liquidity) is not int:
        return None, ["what liquidity allows is not known"]
    prices = _prices(card, facts, now)
    if isinstance(prices, str):
        return None, [prices]
    limit, stop, step = prices
    limits = (allowed.risk, state.available_cash, cap, liquidity, costs)
    quantity = quantity_for(card.direction, limit, stop, *limits)
    if quantity == 0:
        return None, ["not even one share fits the risk, cash, stock limit and liquidity"]
    problems = verify_size(quantity, card.direction, limit, stop, *limits)     # a second, separate look
    if problems:
        return None, problems
    loss = loss_at_stop(quantity, card.direction, limit, stop, costs)
    target = None
    if card.plan.target_in_risks is not None:
        buy = card.direction == "buy"
        reach = abs(limit - stop) * to_decimal(str(card.plan.target_in_risks))
        target = round_price(limit + reach if buy else limit - reach, step, "down" if buy else "up")
    # a suggestion never outlives the rule's own time or the last time for new entries
    last = min(card.use_until, time.fromisoformat(settings.times.no_new_intraday_entries_after))
    expires = min(now + timedelta(seconds=card.suggestion_lives_seconds),
                  datetime.combine(now.date(), last, tzinfo=now.tzinfo))
    suggestion = Suggestion(symbol, card.direction, quantity, limit, stop, target, card.plan.exit_rule, level,
                            card.evidence.similar_trades, loss, card.name, card.version,
                            tuple(c.text() for c in card.required), now, expires)
    return (suggestion, Exposure(symbol, sector, loss, Decimal(0), quantity * limit)), None


def make_suggestions(*, registry, facts_by_symbol: dict, market, state, costs, settings, stop_reason,
                     now: datetime, journal=None, run_id: str = "", definitions=APPROVED_DEFINITIONS) -> Decision:
    """`state` must include, as open exposures, earlier suggestions that have not expired or been ruled out."""
    require_aware(now)
    suggestions, rejected = [], {}
    blockers = safety_blockers(market, settings, now)
    if stop_reason:
        blockers.append(f"Stop is on: {stop_reason}")
    if state is None:
        blockers.append("the day's money and position figures are not known")
    if not registry.usable:
        blockers.append("there is no approved rule")
    cap = settings.risk.positions.max_rupees_per_stock
    if cap is None:
        blockers.append("the limit for one stock is not set (config/risk_limits.toml)")
    if costs is None:
        blockers.append("charges and slippage are not set")

    if market is not None:
        facts_by_symbol = with_market_facts(facts_by_symbol, market, settings)

    if not blockers:
        share_cards = tuple(c for c in registry.usable if c.option is None)   # option suggestions: not built
        matches = match(share_cards, facts_by_symbol, now)
        rejected = dict(matches.rejected)
        levels = {symbol: level_for(card.evidence, definitions) for symbol, card in matches.chosen.items()}
        # the better trades get the room first: high before the rest, then the rule order fixed by testing
        for symbol in sorted(matches.chosen, key=lambda s: (levels[s] != HIGH, matches.chosen[s].rank, s)):
            card = matches.chosen[symbol]
            made, problems = _one(card, levels[symbol], symbol, facts_by_symbol[symbol], state, costs, Decimal(cap),
                                  settings, stop_reason, now)
            if problems:
                rejected[symbol] = [f"{card.name}: {problem}" for problem in problems]
                continue
            suggestion, waiting = made
            suggestions.append(suggestion)
            # a waiting suggestion uses up room, so the next one in this pass cannot use it again
            after_pause = state.losing_trades_today >= settings.risk.daily.losing_trades_before_pause
            state = state._replace(open=state.open + (waiting,), new_trades_today=state.new_trades_today + 1,
                                   available_cash=state.available_cash - waiting.value,
                                   trades_since_pause=state.trades_since_pause + after_pause)

    decision = Decision(tuple(suggestions), tuple(blockers), rejected)
    if journal is not None:
        journal.record(run_id, "decision", _for_record(decision, facts_by_symbol, market, state, settings, now))
    return decision


def _plain(value):
    """Turns a value into something that can be saved as text without losing anything."""
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, date):
        return value.isoformat()
    if hasattr(value, "_asdict"):
        return _plain(value._asdict())
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted(_plain(v) for v in value)
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    return value


def _for_record(decision, facts_by_symbol, market, state, settings, now) -> dict:
    """What the decision was based on, as it was known at that moment."""
    return _plain({
        "at": now, "settings_code": settings.fingerprint(),
        "market": None if market is None else {n: f.value for n, f in market.factors.items()},
        "facts": {s: {n: [f.value, f.known_at, f.valid_until] for n, f in facts.items()}
                  for s, facts in facts_by_symbol.items()},
        "suggestions": decision.suggestions, "no_trade_reasons": decision.no_trade_reasons,
        "rejected": decision.rejected, "day_figures_after": state,
    })
