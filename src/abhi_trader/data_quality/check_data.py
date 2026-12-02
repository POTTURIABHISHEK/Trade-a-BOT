"""
check_data.py

WHAT IT DOES : Rejects old, missing, repeated, impossible or disagreeing data.
WHY NEEDED   : A good rule with bad data still makes a bad trade.
CHANGE IT    : when you want to change how old or incomplete data may be (numbers are in config/data_checks.toml).
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT (stage 3), tested with made-up and saved data. Not tested on a live feed.
               NOT checked: splits and bonuses (no corporate-action list yet), official holidays (the caller
               must say which day or days are expected) and options data.

Every finding is one of:
  FAIL     the data must not be used
  DOUBT    something needs explaining: no new entry may rely on it
  NOTE     worth knowing, does not block
"""
from datetime import datetime, timedelta
from typing import NamedTuple

from ..shared.clock import require_aware
from ..shared.message_formats import AgentMessage, Status
from ..shared.settings import DataChecks

FAIL, DOUBT, NOTE = "FAIL", "DOUBT", "NOTE"
ROUNDING = 1e-6          # allows tiny float rounding in saved prices, as a share of the price


class Finding(NamedTuple):
    level: str
    code: str
    detail: str


class Verdict(NamedTuple):
    findings: tuple

    @property
    def status(self) -> Status:
        levels = {f.level for f in self.findings}
        return Status.FAILED if FAIL in levels else Status.DEGRADED if DOUBT in levels else Status.OK

    @property
    def may_support_new_entry(self) -> bool:
        return self.status is Status.OK

    @property
    def codes(self) -> set:
        return {f.code for f in self.findings}

    def to_message(self, run_id: str, data_time: datetime, now: datetime, lives_seconds: int) -> AgentMessage:
        return AgentMessage(run_id=run_id, agent="data_quality", agent_version="3", data_time=min(data_time, now),
                            created_at=now, expires_at=now + timedelta(seconds=lives_seconds), status=self.status,
                            reasons=tuple(f"{f.code}: {f.detail}" for f in self.findings),
                            result={"may_support_new_entry": self.may_support_new_entry})


def _collect(raw: list) -> Verdict:
    """Joins repeats of the same problem into one finding with a count."""
    grouped = {}
    for level, code, detail in raw:
        grouped.setdefault((level, code), []).append(detail)
    return Verdict(tuple(Finding(level, code, d[0] if len(d) == 1 else f"{len(d)} times, first: {d[0]}")
                         for (level, code), d in grouped.items()))


def _candle_problems(c) -> list:
    found, when = [], c.time.isoformat(sep=" ")
    if min(c.open, c.high, c.low, c.close) <= 0:
        found.append((FAIL, "price_not_above_zero", when))
    else:
        slack = c.close * ROUNDING
        if c.high < c.low - slack:
            found.append((FAIL, "high_below_low", when))
        elif not (c.low - slack <= c.open <= c.high + slack and c.low - slack <= c.close <= c.high + slack):
            found.append((FAIL, "open_or_close_outside_range", when))
    if c.volume < 0:
        found.append((FAIL, "negative_volume", when))
    return found


def check_candles(candles: list, rules: DataChecks, *, interval_minutes: int | None, now: datetime,
                  unreadable: list = (), expected_days: list | None = None, expected_last_day=None,
                  window: int | None = None, has_volume: bool = True, can_split: bool = True) -> Verdict:
    """
    Checks the newest `window` candles (default: the minimum history length), which is what a decision would use.
    interval_minutes None means daily candles.
    expected_days: trading days that should be present. expected_last_day: the newest day a daily file must reach.
    For daily data one of these two must be given, otherwise freshness cannot be judged and the check fails.
    For intraday data `now` is used: the newest finished candle must be recent enough.
    has_volume False: an index or VIX, where an empty volume means nothing.
    can_split False: an index or VIX, where a large move cannot be a split or bonus.
    """
    require_aware(now)
    limits = rules.candles
    window = window or limits.minimum_history_candles
    raw = [(FAIL, "unreadable_rows", f"line {n}: {why}") for n, why in unreadable]
    if len(candles) < limits.minimum_history_candles:
        raw.append((FAIL, "not_enough_history", f"{len(candles)} candles, need {limits.minimum_history_candles}"))
    if not candles:
        return _collect(raw + [(FAIL, "no_data", "no candles")])

    times = [c.time for c in candles]
    if len(set(times)) != len(times):
        raw.append((FAIL, "repeated_time", "the same candle time appears more than once"))
    if any(b < a for a, b in zip(times, times[1:])):
        raw.append((FAIL, "out_of_order", "candle times go backwards"))

    recent = candles[-window:]
    for c in recent:
        raw += _candle_problems(c)

    limit = limits.flag_daily_move_percent if interval_minutes is None else limits.flag_intraday_move_percent
    for before, after in zip(recent, recent[1:]):
        if before.close > 0:
            move = (after.close / before.close - 1) * 100
            if can_split and abs(move) > limit:
                raw.append((DOUBT, "large_price_move",
                            f"{after.time:%Y-%m-%d %H:%M} moved {move:+.1f}%: check for a split, bonus or real news"))

    zero = sum(1 for c in recent if c.volume == 0) if has_volume else 0
    if zero:
        raw.append((NOTE if zero < len(recent) / 10 else DOUBT, "zero_volume", f"{zero} of {len(recent)} candles"))

    last = candles[-1]
    if interval_minutes is None:
        if last.time.date() > now.date():
            raw.append((FAIL, "from_the_future", str(last.time.date())))
        if expected_days is None and expected_last_day is None:
            raw.append((FAIL, "freshness_unknown", "no expected trading day was supplied"))
        if expected_last_day is not None and last.time.date() < expected_last_day:
            raw.append((FAIL, "too_old", f"ends {last.time.date()}, needs {expected_last_day}"))
        if expected_days is not None:
            first = recent[0].time.date()
            have = {c.time.date() for c in recent}
            newest_needed = max([d for d in expected_days if d <= now.date()], default=None)
            if newest_needed and last.time.date() < newest_needed:
                raw.append((FAIL, "too_old", f"ends {last.time.date()}, needs {newest_needed}"))
            for day in expected_days:
                if first <= day <= last.time.date() and day not in have:
                    raw.append((FAIL, "missing_day", str(day)))
    else:
        length = timedelta(minutes=interval_minutes)
        if last.time + length > now:
            raw.append((FAIL, "unfinished_or_future_candle",
                        f"the candle starting {last.time:%Y-%m-%d %H:%M} is not finished yet"))
        # age counts from the candle's close; the next one is overdue after one more interval plus the allowance
        elif now - (last.time + length) > length + timedelta(seconds=limits.intraday_late_allowance_seconds):
            raw.append((FAIL, "too_old", f"newest candle started {last.time:%Y-%m-%d %H:%M}"))
        for before, after in zip(recent, recent[1:]):
            if before.time.date() == after.time.date() and after.time - before.time > length:
                raw.append((FAIL, "missing_candle", f"gap after {before.time:%Y-%m-%d %H:%M}"))
        if expected_days is not None:
            have = {c.time.date() for c in recent}
            for day in expected_days:
                if recent[0].time.date() < day < last.time.date() and day not in have:
                    raw.append((FAIL, "missing_day", str(day)))
    return _collect(raw)


def check_quote(quote, rules: DataChecks, now: datetime) -> Verdict:
    """One live quote, checked just before it is relied on."""
    require_aware(now)
    limits = rules.live_quotes
    raw = []
    if quote is None:
        return _collect([(FAIL, "no_data", "no quote")])
    if quote.last_price <= 0:
        raw.append((FAIL, "price_not_above_zero", quote.symbol))
    if quote.bid <= 0 or quote.ask <= 0:
        raw.append((FAIL, "no_buy_or_sell_price", quote.symbol))
    elif quote.ask < quote.bid:
        raw.append((FAIL, "buy_price_above_sell_price", f"{quote.symbol}: bid {quote.bid}, ask {quote.ask}"))
    else:
        gap = (quote.ask - quote.bid) / ((quote.ask + quote.bid) / 2) * 100
        if gap > limits.max_buy_sell_gap_percent:
            raw.append((DOUBT, "wide_buy_sell_gap", f"{quote.symbol}: {gap:.2f}%"))
    if quote.exchange_time is None:
        raw.append((FAIL, "freshness_unknown", f"{quote.symbol}: no exchange update time"))
    else:
        # exchange times are whole seconds, so up to one second "ahead" is allowed
        age = (now - quote.exchange_time).total_seconds()
        if age < -1:
            raw.append((FAIL, "from_the_future", f"{quote.symbol}: {-age:.0f} seconds ahead (check the clocks)"))
        elif age > limits.max_age_seconds:
            raw.append((FAIL, "too_old", f"{quote.symbol}: {age:.0f} seconds"))
    return _collect(raw)


def check_two_sources(first: float | None, second: float | None, rules: DataChecks, label: str = "") -> Verdict:
    if first is None or second is None or first <= 0 or second <= 0:
        return _collect([(FAIL, "source_missing", label)])
    difference = abs(first - second) / min(first, second) * 100
    if difference > rules.two_sources.max_price_difference_percent:
        return _collect([(FAIL, "sources_disagree", f"{label}: {first} and {second} differ by {difference:.2f}%")])
    return Verdict(())
