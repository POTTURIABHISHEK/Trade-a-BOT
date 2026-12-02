"""
confidence_levels.py

WHAT IT DOES : Gives High, Medium, Low or Unproven from a rule's measured results.
WHY NEEDED   : Confidence must be earned, not guessed.
CHANGE IT    : when the numbers that define each level are approved.
BUILD STAGE  : 6 (Risk, orders and protection)
STATUS       : PARTLY BUILT (stage 6). The numbers that define High, Medium and Low are NOT decided,
               so every rule is "unproven" in normal use, and unproven never gets a real trade.
"""
from typing import NamedTuple

HIGH, MEDIUM, LOW, UNPROVEN = "high", "medium", "low", "unproven"
TRADEABLE = (HIGH, MEDIUM)


class Definition(NamedTuple):
    level: str
    minimum_similar_trades: int
    minimum_profit_per_rupee_risked: float


APPROVED_DEFINITIONS = ()      # empty until fixed before testing and approved by the owner


def level_for(evidence, definitions=APPROVED_DEFINITIONS) -> str:
    """`definitions` are tried in the order given (highest level first)."""
    if not evidence.report or evidence.similar_trades <= 0 or evidence.profit_per_rupee_risked is None:
        return UNPROVEN
    for definition in definitions:
        if (evidence.similar_trades >= definition.minimum_similar_trades
                and evidence.profit_per_rupee_risked >= definition.minimum_profit_per_rupee_risked):
            return definition.level
    return UNPROVEN
