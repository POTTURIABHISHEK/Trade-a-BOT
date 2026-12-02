"""
match_and_rank.py

WHAT IT DOES : Checks each rule's conditions against the known facts, and settles clashes between matches.
WHY NEEDED   : A rule trades only when every condition is really true.
CHANGE IT    : when you want to change how matches are compared.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT (stage 5), tested with made-up facts. No part of the tool collects live facts yet.

A condition is true, false or unknown. A fact that is missing, from the future, too old or of the wrong
kind is unknown. Unknown never counts as true, and an unknown "do not trade if" blocks the rule.
"""
import math
from datetime import datetime
from decimal import Decimal
from typing import NamedTuple

from ..shared.clock import require_aware


class Fact(NamedTuple):
    value: object                 # None means unknown
    known_at: datetime            # when the tool could first have known it
    valid_until: datetime         # from this moment it is too old


def read(facts: dict, name: str, now: datetime):
    """The fact's value, or None when it cannot be used."""
    fact = facts.get(name)
    if fact is None or fact.value is None:
        return None
    if require_aware(fact.known_at) > now or now >= require_aware(fact.valid_until):
        return None
    if isinstance(fact.value, (float, Decimal)) and not math.isfinite(fact.value):
        return None
    return fact.value


def check(condition, facts: dict, now: datetime):
    """True, False or None (unknown)."""
    value, wanted, test = read(facts, condition.fact, now), condition.value, condition.test
    if value is None:
        return None
    is_number = isinstance(value, (int, float, Decimal)) and not isinstance(value, bool)
    if test in ("in", "not_in"):
        if not isinstance(value, str):
            return None
        return (value in wanted) == (test == "in")
    if isinstance(wanted, bool):
        same_kind = isinstance(value, bool)
    elif isinstance(wanted, str):
        same_kind = isinstance(value, str)
    else:
        same_kind = is_number
    if not same_kind:
        return None
    if is_number:
        value, wanted = float(value), float(wanted)
    return {">=": lambda: value >= wanted, "<=": lambda: value <= wanted, ">": lambda: value > wanted,
            "<": lambda: value < wanted, "==": lambda: value == wanted, "!=": lambda: value != wanted}[test]()


def why_not(card, facts: dict, now: datetime) -> list:
    """Empty means the rule matches completely."""
    problems = []
    if not card.use_from <= now.time() < card.use_until:
        problems.append(f"outside the rule's time ({card.use_from:%H:%M} to {card.use_until:%H:%M})")
    for condition in card.required:
        result = check(condition, facts, now)
        if result is not True:
            problems.append(f"{'unknown' if result is None else 'not met'}: {condition.text()}")
    for condition in card.block_if:
        result = check(condition, facts, now)
        if result is not False:
            problems.append(f"{'cannot check' if result is None else 'blocked'}: do not trade if {condition.text()}")
    return problems


class Matches(NamedTuple):
    chosen: dict          # symbol -> rule card
    rejected: dict        # symbol -> [reasons]


def match(cards, facts_by_symbol: dict, now: datetime) -> Matches:
    """One trade at most for a stock. Buy and short together: none. Same direction: the best-ranked rule only."""
    require_aware(now)
    chosen, rejected = {}, {}
    for symbol in sorted(facts_by_symbol):
        passed, reasons = [], []
        for card in cards:
            problems = why_not(card, facts_by_symbol[symbol], now)
            if problems:
                reasons.append(f"{card.name}: " + "; ".join(problems))
            else:
                passed.append(card)
        if len({c.direction for c in passed}) > 1:
            rejected[symbol] = ["one rule says buy and another says short: no trade"]
        elif passed:
            chosen[symbol] = min(passed, key=lambda c: c.rank)
        else:
            rejected[symbol] = reasons or ["there is no approved rule"]
    return Matches(chosen, rejected)
