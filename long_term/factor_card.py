"""
factor_card.py

WHAT IT DOES : Puts a share's technical, fundamental, management-call and news factors together into one factor
               readout (each group with its counts), and holds the draft combining rule used only by its test.
WHY NEEDED   : The owner wants all the deciding factors in one place, each with its reason.
CHANGE IT    : only by changing docs/LONG_TERM_FACTORS_PLAN.md section 6 first.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT. The readout is shown. The verdict stays empty: the draft rule has not passed its test.
"""
from technical_factors import AGAINST, NEUTRAL, NOT_KNOWN, SUPPORTS

GROUPS = (("technical", "Technical (prices)"), ("fundamental", "Fundamental (results and ownership)"),
          ("calls", "Management calls and meetings"), ("news", "News"))
NO_VERDICT = ("No buy or not-buy verdict is shown. The rule that combines these factors has not passed its test, and "
              "the owner has not approved one (LONG_TERM_FACTORS_PLAN.md sections 6 and 7). Read each factor and its "
              "reason; they are measurements, not advice.")
TECH_KNOWN, TECH_SUPPORTS, TECH_AGAINST = 6, 5, 1
FUND_KNOWN, FUND_SUPPORTS = 8, 6
FUND_MUST_NOT_BE_AGAINST = ("debt", "cash", "pledge")


def counts(factors: list) -> dict:
    return {side: sum(1 for f in factors if f["side"] == side) for side in (SUPPORTS, AGAINST, NEUTRAL, NOT_KNOWN)}


def card(as_of: str, factors: list) -> dict:
    groups = []
    for key, name in GROUPS:
        mine = [f for f in factors if f["group"] == key]
        groups.append({"key": key, "name": name, "counts": counts(mine), "factors": mine})
    return {"asOf": as_of, "groups": groups, "verdict": None, "verdictNote": NO_VERDICT}


def technical_strong(factors: list):
    """Draft rule, technical side. None when too few factors are known."""
    c = counts([f for f in factors if f["group"] == "technical"])
    if c[SUPPORTS] + c[AGAINST] + c[NEUTRAL] < TECH_KNOWN:
        return None
    return c[SUPPORTS] >= TECH_SUPPORTS and c[AGAINST] <= TECH_AGAINST


def fundamental_strong(factors: list):
    mine = [f for f in factors if f["group"] == "fundamental"]
    c = counts(mine)
    if c[SUPPORTS] + c[AGAINST] + c[NEUTRAL] < FUND_KNOWN:
        return None
    bad = any(f["key"] in FUND_MUST_NOT_BE_AGAINST and f["side"] == AGAINST for f in mine)
    return c[SUPPORTS] >= FUND_SUPPORTS and not bad


def calls_and_news_clear(factors: list) -> bool:
    return not any(f["key"] in ("newsWarnings", "callTone") and f["side"] == AGAINST for f in factors)
