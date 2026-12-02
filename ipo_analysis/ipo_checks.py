"""
ipo_checks.py

WHAT IT DOES : Applies the written IPO checks to figures the owner has confirmed, and words the result.
WHY NEEDED   : The same fixed rules judge every IPO. Code decides; an unknown figure never counts as good.
CHANGE IT    : only after changing docs/IPO_ANALYSIS_PLAN.md and getting the owner's approval.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT, tested with made-up figures. The limits are proposals, not tested on past IPOs.

The decision is APPLY or DENY (owner's choice, 30 Nov 2026). APPLY only for a "Mostly positive" result; everything
else, also missing figures, is DENY. It is NOT yet tested on past IPOs and does not predict the listing price.
"""
from typing import NamedTuple

GOOD, WATCH, CONCERN, SERIOUS = "Good", "Watch", "Concern", "Serious"
UNKNOWN, NOT_APPLY = "Unknown", "Does not apply"


class Check(NamedTuple):
    name: str
    mark: str
    why: str
    pages: str = ""


# the figures the owner fills in: key -> (kind, explanation)
FIELDS = {
    "revenue": ("three", "Sales (revenue from operations), last 3 full years, oldest first"),
    "profit_after_tax": ("three", "Profit after tax, same 3 years; a loss is negative"),
    "operating_cash_flow": ("three", "Net cash from operating activities, same 3 years; outflow is negative"),
    "borrowings": ("number", "Total borrowings, latest year end"),
    "net_worth": ("number", "Net worth, latest year end (same unit as borrowings)"),
    "return_on_net_worth_percent": ("number", "Return on net worth, latest full year, in percent"),
    "price_to_earnings_at_top_price": ("number", "Company's P/E at the TOP of the price band; 0 if it has no earnings"),
    "similar_companies_average_price_to_earnings": ("number", "Average P/E of the listed similar companies"),
    "offer_for_sale_percent_of_issue": ("number", "Existing owners' shares, as percent of the whole issue"),
    "promoter_holding_after_issue_percent": ("number", "Promoters' holding after the issue, in percent"),
    "general_purposes_percent_of_new_money": ("number", "General or unnamed purposes, percent of NEW money raised"),
    "top_ten_customers_percent_of_sales": ("number", "Largest 10 customers, percent of sales, latest year"),
    "legal_cases_amount": ("number", "Total amount in cases against company, promoters, directors (net worth's unit)"),
    "auditor_report": ("word", "One of: clean, attention, qualified, going concern"),
    "criminal_cases_against_promoters_or_directors": ("word", "yes or no"),
    "wilful_defaulter_or_barred": ("word", "yes or no"),
}
WORDS = {"auditor_report": ("clean", "attention", "qualified", "going concern"),
         "criminal_cases_against_promoters_or_directors": ("yes", "no"),
         "wilful_defaulter_or_barred": ("yes", "no")}
MUST_KNOW = ("Profit", "Cash from the business", "Price against similar companies", "Auditor's report",
             "Criminal cases", "Wilful defaulter or barred")


def confirmed(entries: dict, key: str):
    """(value, page) when the entry is complete, valid and has a page; otherwise (None, None)."""
    entry = entries.get(key)
    if not isinstance(entry, dict):
        return None, None
    value, page = entry.get("value"), entry.get("page")
    if type(page) is not int or page < 1:
        return None, None
    number = lambda v: type(v) in (int, float) and v == v and abs(v) != float("inf")
    kind = FIELDS[key][0]
    if kind == "three":
        good = isinstance(value, list) and len(value) == 3 and all(number(v) for v in value)
    elif kind == "number":
        good = number(value)
    else:
        value = value.strip().lower() if isinstance(value, str) else None
        good = value in WORDS[key]
    return (value, page) if good else (None, None)


def _at_most(value, good, watch):
    return GOOD if value <= good else WATCH if value <= watch else CONCERN


def _growth(revenue):
    first, middle, last = revenue
    if first <= 0 or last < 0:
        return None, "growth cannot be worked out from zero or negative sales"
    yearly = (last / first) ** 0.5 - 1
    mark = CONCERN if yearly < 0 or last < middle else GOOD if yearly >= 0.10 else WATCH
    return mark, f"{yearly:+.1%} a year over two years of growth; latest year {'lower' if last < middle else 'not lower'}"


def _profit(profit):
    if profit[2] <= 0:
        return SERIOUS, "no profit in the latest year"
    if min(profit) <= 0:
        return CONCERN, "a loss or no profit in an earlier year"
    return (WATCH, "profit in all 3 years, latest lower") if profit[2] < profit[1] else \
        (GOOD, "profit in all 3 years, latest not lower")


def _cash(cash, profit):
    positive = sum(v > 0 for v in cash)
    if sum(profit) <= 0:
        return CONCERN, f"cash positive in {positive} of 3 years; no total profit to compare with"
    share = sum(cash) / sum(profit)
    mark = CONCERN if positive < 2 or share < 0.40 else GOOD if share >= 0.70 else WATCH
    return mark, f"positive in {positive} of 3 years; total cash is {share:.0%} of total profit"


def run_checks(entries: dict, lender: bool = False) -> list:
    checks = []

    def add(name, keys, rule, lender_skips=False):
        if lender and lender_skips:
            checks.append(Check(name, NOT_APPLY, "this check does not suit banks and lenders"))
            return
        got = [confirmed(entries, k) for k in keys]
        if any(value is None for value, _page in got):
            missing = ", ".join(k for k, (value, _p) in zip(keys, got) if value is None)
            checks.append(Check(name, UNKNOWN, f"not confirmed (value and page needed): {missing}"))
            return
        mark, why = rule(*(value for value, _page in got))
        pages = ", ".join(str(p) for p in sorted({page for _value, page in got}))
        checks.append(Check(name, mark or UNKNOWN, why, pages))

    def debt(borrowed, worth):
        if worth <= 0:
            return SERIOUS, "net worth is zero or negative"
        if borrowed < 0:
            return None, "borrowings cannot be negative"
        return _at_most(borrowed / worth, 1, 2), f"debt is {borrowed / worth:.2f} times net worth"

    def price(own, others):
        if own <= 0:
            return CONCERN, "the company has no earnings to compare"
        if others <= 0:
            return None, "no usable average for similar companies"
        times = own / others
        mark = GOOD if times <= 1 else WATCH if times <= 1.25 else CONCERN
        return mark, f"P/E {own:g} against {others:g}: {times:.2f} times the similar companies"

    def share(text, good, watch):
        def rule(value):
            if not 0 <= value <= 100:
                return None, "a percent must be from 0 to 100"
            return _at_most(value, good, watch), f"{value:g}% {text}"
        return rule

    def holding(value):
        if not 0 <= value <= 100:
            return None, "a percent must be from 0 to 100"
        return GOOD if value >= 50 else WATCH if value >= 35 else CONCERN, f"promoters keep {value:g}%"

    def cases(amount, worth):
        if worth <= 0:
            return SERIOUS, "net worth is zero or negative"
        if amount < 0:
            return None, "an amount cannot be negative"
        return _at_most(amount / worth, 0.10, 0.25), f"cases equal {amount / worth:.0%} of net worth"

    add("Sales growth", ["revenue"], _growth)
    add("Profit", ["profit_after_tax"], _profit)
    add("Cash from the business", ["operating_cash_flow", "profit_after_tax"], _cash, lender_skips=True)
    add("Debt against net worth", ["borrowings", "net_worth"], debt, lender_skips=True)
    add("Return on net worth", ["return_on_net_worth_percent"],
        lambda v: (GOOD if v >= 15 else WATCH if v >= 8 else CONCERN, f"{v:g}% in the latest year"))
    add("Price against similar companies",
        ["price_to_earnings_at_top_price", "similar_companies_average_price_to_earnings"], price)
    add("Existing owners selling", ["offer_for_sale_percent_of_issue"],
        share("of the issue goes to existing owners, not the company", 25, 60))
    add("Promoters' holding after the issue", ["promoter_holding_after_issue_percent"], holding)
    add("Money for unnamed use", ["general_purposes_percent_of_new_money"], share("of new money", 25, 35))
    add("Dependence on 10 customers", ["top_ten_customers_percent_of_sales"], share("of sales", 40, 60))
    add("Legal and tax cases", ["legal_cases_amount", "net_worth"], cases)
    add("Auditor's report", ["auditor_report"],
        lambda v: ({"clean": GOOD, "attention": WATCH}.get(v, SERIOUS), v))
    add("Criminal cases", ["criminal_cases_against_promoters_or_directors"],
        lambda v: (SERIOUS if v == "yes" else GOOD, "criminal cases against promoters or directors: " + v))
    add("Wilful defaulter or barred", ["wilful_defaulter_or_barred"],
        lambda v: (SERIOUS if v == "yes" else GOOD, v))
    return checks


APPLY, DENY = "APPLY", "DENY"


def decision_of(result: str) -> str:
    """Only a clearly positive result is APPLY. Doubt, and anything unrecognised, is DENY."""
    return APPLY if result == "Mostly positive" else DENY


def result_of(checks: list, lender: bool = False) -> tuple:
    """(result, reason) in the order written in the plan."""
    serious = [c.name for c in checks if c.mark == SERIOUS]
    if serious:
        return "Serious concerns", "serious mark on: " + ", ".join(serious)
    done = [c for c in checks if c.mark in (GOOD, WATCH, CONCERN)]
    unknown = [c.name for c in checks if c.mark == UNKNOWN and c.name in MUST_KNOW]
    needed = 8 if lender else 10
    if unknown or len(done) < needed:
        return "Not enough information", (f"needed but unknown: {', '.join(unknown)}" if unknown
                                          else f"only {len(done)} checks could be done; {needed} are needed")
    concerns = sum(c.mark == CONCERN for c in done)
    good = sum(c.mark == GOOD for c in done)
    if concerns >= 3:
        return "Mostly negative", f"{concerns} concerns"
    if not concerns and good >= 0.6 * len(done):
        return "Mostly positive", f"{good} of {len(done)} checks good and no concern"
    return "Mixed", f"{good} good and {concerns} concern(s) out of {len(done)} checks"
