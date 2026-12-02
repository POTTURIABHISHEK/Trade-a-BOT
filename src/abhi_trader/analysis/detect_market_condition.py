"""
detect_market_condition.py

WHAT IT DOES : Describes the day on the seven agreed factors, or says unclear.
WHY NEEDED   : Each strategy is allowed only in certain conditions.
CHANGE IT    : when you want to add a market condition or change how it is measured (numbers are in config/market_conditions.toml).
BUILD STAGE  : 4 (Analysis)
STATUS       : BUILT (stage 4), tested with made-up prices. The numbers are PROPOSED. A description is not a
               prediction: it is NOT tested whether any condition helps trading. NOT used as inputs yet:
               GIFT Nifty, world markets, crude oil, dollar-rupee and institutional buying and selling.

A factor that cannot be known says "unknown" or "unclear" and gives the reason. It is never assumed normal.
"""
from datetime import datetime, timedelta
from typing import NamedTuple

from ..data_quality.check_data import check_candles
from ..shared.clock import require_aware
from ..shared.message_formats import AgentMessage, Status
from ..shared.settings import Settings
from .calculate_indicators import NORMAL_CLOSE, average, completed_candles, efficiency, previous_high_low

UNKNOWN, UNCLEAR = "unknown", "unclear"


class Factor(NamedTuple):
    value: str
    reason: str
    numbers: dict = {}


class MarketInputs(NamedTuple):
    as_of: datetime
    index_daily: list                       # NIFTY daily candles
    vix_daily: list                         # India VIX daily candles
    expected_days: list | None = None       # trading days that daily history should contain
    expected_last_day: object = None        # or just the newest day it must reach
    index_today: list = []                  # today's NIFTY candles
    candle_minutes: int = 5
    today_open: float | None = None         # known only once the market has opened
    today_open_time: datetime | None = None
    advancers: int | None = None            # stocks up and down now, from the watch list
    decliners: int | None = None
    events_today: list | None = None        # None: no calendar. Empty list: calendar says nothing special
    trading_halt: bool | None = None
    volume_ratio_now: float | None = None


class MarketCondition(NamedTuple):
    as_of: datetime
    view: str                    # "pre_open" or "live"
    factors: dict
    blockers: tuple              # why no new trade may be suggested

    @property
    def allows_new_trades(self) -> bool:
        return not self.blockers

    def value(self, name: str) -> str:
        return self.factors[name].value

    def rule_values(self) -> dict:
        """Facts for rule matching, named "market.<factor>". Unknown or unclear is None, so no test can pass on it."""
        return {f"market.{name}": None if factor.value in (UNKNOWN, UNCLEAR) else factor.value
                for name, factor in self.factors.items()}

    def to_message(self, run_id: str, now: datetime, lives_seconds: int) -> AgentMessage:
        return AgentMessage(run_id=run_id, agent="market_condition", agent_version="4", data_time=min(self.as_of, now),
                            created_at=now, expires_at=now + timedelta(seconds=lives_seconds),
                            status=Status.OK if self.allows_new_trades else Status.DEGRADED, reasons=self.blockers,
                            result={name: factor.value for name, factor in self.factors.items()})


def _usable_daily(candles, label, inputs, settings, needed, has_volume):
    """Cuts off the future, then asks the data gate. Returns (candles, why not usable or None)."""
    done = completed_candles(candles, None, inputs.as_of)
    if len(done) < needed:
        return done, f"{label}: only {len(done)} finished days, need {needed}"
    expected = None
    if inputs.expected_days is not None:
        # a day counts as expected only once it could have finished
        closed = inputs.as_of.time() >= NORMAL_CLOSE
        expected = [d for d in inputs.expected_days if d < inputs.as_of.date() or (closed and d == inputs.as_of.date())]
    verdict = check_candles(done, settings.data, interval_minutes=None, now=inputs.as_of, expected_days=expected,
                            expected_last_day=inputs.expected_last_day, window=needed, has_volume=has_volume, can_split=False)
    if not verdict.may_support_new_entry:
        return done, f"{label}: " + "; ".join(f"{f.code} ({f.detail})" for f in verdict.findings if f.level != "NOTE")
    return done, None


def _direction(inputs, settings) -> Factor:
    rules, parts = settings.market.direction, settings.market.indicators
    needed = max(parts.slow_average_days + parts.slope_days, parts.efficiency_days + 1)
    needed = max(needed, settings.data.candles.minimum_history_candles)
    candles, problem = _usable_daily(inputs.index_daily, "NIFTY daily", inputs, settings, needed, has_volume=False)
    if problem:
        return Factor(UNCLEAR, problem)
    closes = [c.close for c in candles]
    fast = average(closes, parts.fast_average_days)
    slow = average(closes, parts.slow_average_days)
    earlier_fast = average(closes[:-parts.slope_days], parts.fast_average_days)
    straight = efficiency(closes, parts.efficiency_days)
    gap = abs(fast / slow - 1) * 100
    numbers = {"close": closes[-1], "fast_average": fast, "slow_average": slow, "efficiency": straight, "average_gap_percent": gap}
    recent = closes[-(parts.efficiency_days + 1):]
    net = recent[-1] - recent[0]
    one_day = 0.0 if net == 0 else max((b - a) / net for a, b in zip(recent, recent[1:]))     # largest step the same way
    numbers["largest_one_day_share"] = one_day
    if straight >= rules.trend_min_efficiency:
        if one_day > rules.max_one_day_share_of_trend:
            return Factor(UNCLEAR, "most of the recent move happened in one day, which is not yet a trend", numbers)
        if closes[-1] > fast > slow and fast > earlier_fast:
            return Factor("bullish", "price above a rising fast average, which is above the slow average", numbers)
        if closes[-1] < fast < slow and fast < earlier_fast:
            return Factor("bearish", "price below a falling fast average, which is below the slow average", numbers)
    if straight <= rules.sideways_max_efficiency and gap <= rules.sideways_max_average_gap_percent:
        return Factor("sideways", "price is going nowhere and the two averages are close", numbers)
    return Factor(UNCLEAR, "the signals do not agree on bullish, bearish or sideways", numbers)


def _volatility(inputs, settings) -> Factor:
    rules = settings.market.volatility
    candles, problem = _usable_daily(inputs.vix_daily, "India VIX daily", inputs, settings, rules.history_days + 1, has_volume=False)
    if problem:
        return Factor(UNKNOWN, problem)
    newest, past = candles[-1].close, [c.close for c in candles[-(rules.history_days + 1):-1]]
    percentile = 100 * sum(1 for v in past if v < newest) / len(past)
    value = ("extreme" if percentile >= rules.extreme_from_percentile else "high" if percentile >= rules.high_from_percentile
             else "calm" if percentile < rules.calm_below_percentile else "normal")
    return Factor(value, f"VIX {newest:.2f} is above {percentile:.0f}% of the past {len(past)} days",
                  {"vix": newest, "percentile": percentile})


def _today(inputs):
    """Today's finished intraday candles only."""
    done = completed_candles(inputs.index_today, inputs.candle_minutes, inputs.as_of)
    return [c for c in done if c.time.date() == inputs.as_of.date()]


def _previous_close(inputs):
    done = [c for c in completed_candles(inputs.index_daily, None, inputs.as_of) if c.time.date() < inputs.as_of.date()]
    if not done:
        return None
    # the previous close must really be the previous one
    if inputs.expected_days is not None:
        needed = max([d for d in inputs.expected_days if d < inputs.as_of.date()], default=None)
        if needed is None or done[-1].time.date() != needed:
            return None
    elif inputs.expected_last_day is None or done[-1].time.date() < inputs.expected_last_day:
        return None
    return done[-1].close


def _intraday_problem(inputs, settings, candles):
    if not candles:
        return "no finished candle yet today"
    expected_start = candles[0].time.replace(hour=9, minute=15, second=0, microsecond=0)
    if candles[0].time > expected_start:
        return "the first candles of the day are missing"
    verdict = check_candles(candles, settings.data, interval_minutes=inputs.candle_minutes, now=inputs.as_of,
                            window=len(candles), has_volume=False, can_split=False)
    # a short day is normal early on, so the history-length rule does not apply to today's candles
    problems = [f for f in verdict.findings if f.level != "NOTE" and f.code != "not_enough_history"]
    return "; ".join(f"{f.code} ({f.detail})" for f in problems) or None


def _opening(inputs, settings) -> Factor:
    if inputs.today_open is None or inputs.today_open_time is None or inputs.today_open_time > inputs.as_of \
            or inputs.today_open_time.date() != inputs.as_of.date():
        return Factor(UNKNOWN, "today's opening price is not known yet")
    previous = _previous_close(inputs)
    if previous is None or inputs.today_open <= 0:
        return Factor(UNKNOWN, "the previous close is missing or old")
    gap = (inputs.today_open / previous - 1) * 100
    limit = settings.market.opening.gap_percent
    value = "gap_up" if gap >= limit else "gap_down" if gap <= -limit else "flat"
    return Factor(value, f"opened {gap:+.2f}% from the previous close", {"gap_percent": gap})


def _movement(inputs, settings, candles, problem) -> Factor:
    rules = settings.market.movement
    if problem:
        return Factor(UNKNOWN, problem)
    if len(candles) < rules.minimum_candles:
        return Factor(UNCLEAR, f"only {len(candles)} finished candles, need {rules.minimum_candles}")
    start, last = candles[0].open, candles[-1].close
    closes = [start] + [c.close for c in candles]
    move = (last / start - 1) * 100
    straight = efficiency(closes, len(closes) - 1)
    day_range = (max(c.high for c in candles) - min(c.low for c in candles)) / start * 100
    numbers = {"move_percent": move, "efficiency": straight, "range_percent": day_range}

    sides = [value > start for value in closes if value != start]
    crossings = sum(1 for a, b in zip(sides, sides[1:]) if a != b)
    extremes = (("rise", max(c.high for c in candles)), ("fall", min(c.low for c in candles)))
    for side, extreme in extremes if crossings <= rules.reversal_max_start_crossings else ():
        swing = abs(extreme - start) / start * 100
        given_back = (extreme - last) / (extreme - start) if extreme != start else 0
        if swing >= rules.reversal_min_swing_percent and given_back >= rules.reversal_min_given_back:
            return Factor("reversing", f"an early {side} of {swing:.2f}% was mostly given back", numbers)

    levels = previous_high_low(candles, rules.breakout_lookback_candles)
    if levels:
        before = closes[:-1]
        quiet = efficiency(before, rules.breakout_lookback_candles)
        if quiet is not None and quiet <= rules.flat_max_efficiency and (last > levels[0] or last < levels[1]):
            return Factor("breaking_out", "closed outside the range of a quiet stretch", numbers)
    if straight >= rules.trend_min_efficiency and abs(move) >= rules.trend_min_move_percent:
        return Factor("trending", f"a fairly straight move of {move:+.2f}%", numbers)
    if straight <= rules.flat_max_efficiency:
        if day_range <= rules.range_bound_max_range_percent:
            return Factor("range_bound", "going back and forth inside a narrow range", numbers)
        return Factor("choppy", "going back and forth with wide swings", numbers)
    return Factor(UNCLEAR, "no movement pattern is clear", numbers)


def _events(inputs) -> Factor:
    if inputs.events_today is None:
        return Factor(UNKNOWN, "no event calendar is connected")
    if not inputs.events_today:
        return Factor("normal", "the calendar lists nothing special today")
    return Factor("event_day", ", ".join(inputs.events_today))


def _participation(inputs, settings, candles) -> Factor:
    rules = settings.market.participation
    up, down = inputs.advancers, inputs.decliners
    if up is None or down is None or up < 0 or down < 0 or up + down < rules.minimum_stocks:
        return Factor(UNKNOWN, f"need counts for at least {rules.minimum_stocks} stocks")
    share = up / (up + down)
    previous = _previous_close(inputs)
    if candles and previous:
        move = (candles[-1].close / previous - 1) * 100
        if (move >= rules.index_move_percent and share < 0.5) or (move <= -rules.index_move_percent and share > 0.5):
            return Factor("driven_by_few", f"the index moved {move:+.2f}% but most stocks went the other way", {"share_up": share})
    value = "broad_up" if share >= rules.broad_share else "broad_down" if share <= 1 - rules.broad_share else "mixed"
    return Factor(value, f"{share:.0%} of counted stocks are up", {"share_up": share})


def _stress(inputs, settings, candles, problem) -> Factor:
    rules = settings.market.stress
    if inputs.trading_halt:
        return Factor("trading_halt", "trading is halted")
    previous = _previous_close(inputs)
    if candles and not problem:
        if previous:
            move = (candles[-1].close / previous - 1) * 100
            if abs(move) >= rules.day_move_percent:
                return Factor("sudden_crash_or_spike", f"the index is {move:+.2f}% from the previous close")
        one = (candles[-1].close / candles[-1].open - 1) * 100
        if abs(one) >= rules.one_candle_move_percent:
            return Factor("sudden_crash_or_spike", f"the newest candle moved {one:+.2f}%")
    if inputs.volume_ratio_now is not None and inputs.volume_ratio_now < rules.low_volume_ratio:
        return Factor("low_liquidity", f"volume is {inputs.volume_ratio_now:.0%} of usual")
    missing = [name for name, gone in (("trading halt status", inputs.trading_halt is None),
                                       ("usable candles", bool(problem) or not candles),
                                       ("previous close", previous is None),
                                       ("volume compared with usual", inputs.volume_ratio_now is None)) if gone]
    if missing:
        return Factor(UNKNOWN, "missing: " + ", ".join(missing))
    return Factor("normal", "no halt, sudden move or thin trading seen")


def detect_market_condition(inputs: MarketInputs, settings: Settings) -> MarketCondition:
    require_aware(inputs.as_of)
    market_open = (inputs.as_of.hour, inputs.as_of.minute) >= (9, 15)
    candles = _today(inputs)
    problem = _intraday_problem(inputs, settings, candles)
    factors = {
        "direction": _direction(inputs, settings),
        "volatility": _volatility(inputs, settings),
        "opening": _opening(inputs, settings),
        "movement": _movement(inputs, settings, candles, problem),
        "events": _events(inputs),
        "participation": _participation(inputs, settings, candles),
        "stress": _stress(inputs, settings, candles, problem),
    }
    view = "live" if market_open else "pre_open"
    # Only safety facts block every rule (approved 29 Nov 2026). Direction, volatility, opening, movement and
    # participation are facts for rules: when one is unknown, the rules that need it cannot match.
    blockers = []
    if factors["events"].value == UNKNOWN:
        blockers.append(f"events is unknown: {factors['events'].reason}")
    if view == "pre_open":
        blockers.append("this is an early view: the market has not opened")
    elif factors["stress"].value != "normal":
        blockers.append(f"stress is {factors['stress'].value}: {factors['stress'].reason}")
    return MarketCondition(inputs.as_of, view, factors, tuple(blockers))
