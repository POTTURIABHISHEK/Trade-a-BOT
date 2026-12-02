"""
unused_data_test.py

WHAT IT DOES : Applies the pass marks to the first period, and allows the unused final period only after a pass.
WHY NEEDED   : Helps expose rules that only fit the past.
CHANGE IT    : when you want to change the pass marks (numbers are in config/orb_test.toml).
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : PARTLY BUILT (stage 5, first part), tested with made-up trades. A saved record of every
               version tried is NOT built.

A pass means "worth testing on paper next". It does not mean the strategy will make money.
"""
from typing import NamedTuple


class Summary(NamedTuple):
    trades: int
    profit: float
    win_share: float | None
    largest_fall: float           # from the highest total so far, using closed trades only
    unknown_order_trades: int


class Verdict(NamedTuple):
    passed: bool
    checks: tuple                 # (what was checked, passed, the number found)


def largest_fall(profits: list) -> float:
    total = highest = fall = 0.0
    for value in profits:
        total += value
        highest = max(highest, total)
        fall = max(fall, highest - total)
    return fall


def summarise(trades: list) -> Summary:
    profits = [t.profit for t in trades]
    return Summary(len(trades), sum(profits), sum(p > 0 for p in profits) / len(profits) if profits else None,
                   largest_fall(profits), sum(t.order_unknown for t in trades))


def profit_without_best(trades: list, share: float) -> float:
    """Total after removing the best `share` of trades (at least one trade)."""
    if not trades:
        return 0.0
    drop = max(1, int(len(trades) * share + 0.999999))
    return sum(sorted(t.profit for t in trades)[:-drop])


def judge_first_period(normal: list, higher: list, settings) -> Verdict:
    """If this fails, the final period stays unopened."""
    marks = settings.pass_marks
    base, costly = summarise(normal), summarise(higher)
    checks = (
        ("first period: profit after costs", base.profit > 0, base.profit),
        ("first period: profit at higher costs", costly.profit > 0, costly.profit),
        ("first period: largest fall within limit", base.largest_fall <= marks.largest_fall_rupees, base.largest_fall),
    )
    return Verdict(all(c[1] for c in checks), checks)


def judge_both_periods(first: Verdict, first_normal: list, first_higher: list, final_normal: list,
                       final_higher: list, settings) -> Verdict:
    if not first.passed:
        raise ValueError("the first period did not pass: the final period must stay unopened")
    marks = settings.pass_marks
    for trades, low, high in ((first_normal + first_higher, settings.periods.develop_first, settings.periods.develop_last),
                              (final_normal + final_higher, settings.periods.final_first, settings.periods.final_last)):
        if any(not low <= t.day <= high for t in trades):
            raise ValueError("a trade lies outside its test period")
    both = first_normal + final_normal
    final, final_costly = summarise(final_normal), summarise(final_higher)
    rest = profit_without_best(both, marks.drop_best_share_of_trades)
    fall = largest_fall([t.profit for t in both])
    checks = first.checks + (
        ("final period: profit after costs", final.profit > 0, final.profit),
        ("final period: profit at higher costs", final_costly.profit > 0, final_costly.profit),
        ("enough trades in total", len(both) >= marks.minimum_trades_total, len(both)),
        ("enough trades in the final period", final.trades >= marks.minimum_trades_final, final.trades),
        ("profit without the best trades", rest > 0, rest),
        ("largest fall over both periods within limit", fall <= marks.largest_fall_rupees, fall),
    )
    return Verdict(all(c[1] for c in checks), checks)
