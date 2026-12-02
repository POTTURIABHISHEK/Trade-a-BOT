"""
settings.py

WHAT IT DOES : Reads the six files in config/ and refuses wrong, missing, unknown or contradicting values.
WHY NEEDED   : A typing mistake in a limit must stop the tool, not silently change how much money is risked.
CHANGE IT    : when you add a setting to a config file (add it here too, or loading will fail on purpose).
BUILD STAGE  : 2 (Foundation)
STATUS       : BUILT (stage 2). Real trading mode is refused until the release stages are built and approved.
"""
import hashlib
import json
import tomllib
from decimal import Decimal
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, model_validator

TIME = r"^([01]\d|2[0-3]):[0-5]\d$"


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class PerTradeRisk(_Strict):
    high_confidence: StrictInt = Field(gt=0)
    medium_confidence: StrictInt = Field(ge=0)
    low_confidence: Literal[0]
    unproven: Literal[0]


class Daily(_Strict):
    stop_new_trades_at_loss_rupees: StrictInt = Field(gt=0)
    max_new_trades: StrictInt = Field(ge=0)
    losing_trades_before_pause: StrictInt = Field(ge=1)
    extra_high_confidence_trades_after_pause: StrictInt = Field(ge=0)
    profits_increase_loss_room: Literal[False]


class Total(_Strict):
    pause_for_review_at_fall_rupees: StrictInt = Field(gt=0)


class Positions(_Strict):
    max_open: StrictInt = Field(ge=0)
    max_per_sector: StrictInt = Field(ge=1)
    max_rupees_per_stock: StrictInt | None = Field(default=None, gt=0)


class RiskLimits(_Strict):
    capital_rupees: StrictInt = Field(gt=0)
    use_borrowed_buying_power: Literal[False]      # approved rule: no borrowed buying power
    per_trade_risk_rupees: PerTradeRisk
    daily: Daily
    total: Total
    positions: Positions

    @model_validator(mode="after")
    def _limits_agree(self):
        risk, daily, total = self.per_trade_risk_rupees, self.daily, self.total
        if risk.medium_confidence > risk.high_confidence:
            raise ValueError("medium-confidence risk is larger than high-confidence risk")
        if risk.high_confidence > daily.stop_new_trades_at_loss_rupees:
            raise ValueError("one trade may risk more than the daily loss limit")
        if daily.stop_new_trades_at_loss_rupees > total.pause_for_review_at_fall_rupees:
            raise ValueError("the daily loss limit is larger than the total-fall limit")
        if total.pause_for_review_at_fall_rupees >= self.capital_rupees:
            raise ValueError("the total-fall limit is not smaller than the capital")
        if daily.extra_high_confidence_trades_after_pause > daily.max_new_trades:
            raise ValueError("more extra trades than the daily trade limit")
        return self


class SpeedTargets(_Strict):
    price_received_to_decision: StrictInt = Field(gt=0)
    decision_to_order_sent: StrictInt = Field(gt=0)
    news_and_ai_check: StrictInt = Field(gt=0)


class TradingTimes(_Strict):
    morning_report: str = Field(pattern=TIME)
    no_new_intraday_entries_after: str = Field(pattern=TIME)
    start_closing_intraday_trades: str = Field(pattern=TIME)
    entry_chart_minutes: StrictInt = Field(gt=0)
    speed_targets_seconds: SpeedTargets

    @model_validator(mode="after")
    def _times_in_order(self):
        if not self.morning_report < self.no_new_intraday_entries_after < self.start_closing_intraday_trades:
            raise ValueError("times must be in order: morning report, last entry, start closing")
        return self


class Entries(_Strict):
    default_order: Literal["limit"]
    urgent_order: Literal["price_capped"]          # plain market orders are not offered
    retries_after_missed_entry: StrictInt = Field(ge=0, le=1)
    trade_when_market_unclear: Literal[False]


class Exits(_Strict):
    move_stop_only_to_reduce_risk: Literal[True]
    reenter_same_stock_after_stop_same_day: StrictBool
    warn_at_fraction_of_planned_loss: float = Field(gt=0, lt=1)
    news_exit_needs_price_confirmation: StrictBool


class WatchLists(_Strict):
    universe: str = Field(min_length=1)
    max_positive_news_stocks: StrictInt = Field(ge=0)
    max_negative_news_stocks: StrictInt = Field(ge=0)


class TradingRules(_Strict):
    mode: Literal["paper"]                          # "real" is refused on purpose at this stage
    delivery: Literal["suggestions_only"]           # automatic orders are refused until their later stage
    first_segment: Literal["intraday_stocks"]
    entries: Entries
    exits: Exits
    watch_lists: WatchLists


class AiSettings(_Strict):
    provider: Literal["openai"]
    model: str
    backup_provider: Literal[""]
    deadline_seconds: StrictInt = Field(gt=0, le=60)
    warn_at_requests_per_day: StrictInt = Field(gt=0)
    stop_at_requests_per_day: StrictInt = Field(gt=0)
    monthly_money_limit: Decimal | None = None

    @model_validator(mode="after")
    def _warning_comes_first(self):
        if self.warn_at_requests_per_day >= self.stop_at_requests_per_day:
            raise ValueError("the AI warning count must be below the stop count")
        return self


class CandleChecks(_Strict):
    minimum_history_candles: StrictInt = Field(ge=2)
    intraday_late_allowance_seconds: StrictInt = Field(ge=0, le=600)
    flag_daily_move_percent: float = Field(gt=0, le=100)
    flag_intraday_move_percent: float = Field(gt=0, le=100)


class LiveQuoteChecks(_Strict):
    max_age_seconds: StrictInt = Field(gt=0, le=60)
    max_buy_sell_gap_percent: float = Field(gt=0, le=10)


class TwoSourceChecks(_Strict):
    max_price_difference_percent: float = Field(gt=0, le=10)


class DataChecks(_Strict):
    candles: CandleChecks
    live_quotes: LiveQuoteChecks
    two_sources: TwoSourceChecks


class IndicatorRules(_Strict):
    fast_average_days: StrictInt = Field(ge=2)
    slow_average_days: StrictInt = Field(ge=3)
    slope_days: StrictInt = Field(ge=1)
    efficiency_days: StrictInt = Field(ge=2)


class DirectionRules(_Strict):
    trend_min_efficiency: float = Field(gt=0, lt=1)
    sideways_max_efficiency: float = Field(gt=0, lt=1)
    sideways_max_average_gap_percent: float = Field(gt=0)
    max_one_day_share_of_trend: float = Field(gt=0, le=1)


class VolatilityRules(_Strict):
    history_days: StrictInt = Field(ge=20)
    calm_below_percentile: float = Field(gt=0, lt=100)
    high_from_percentile: float = Field(gt=0, lt=100)
    extreme_from_percentile: float = Field(gt=0, le=100)


class OpeningRules(_Strict):
    gap_percent: float = Field(gt=0)


class MovementRules(_Strict):
    minimum_candles: StrictInt = Field(ge=4)
    trend_min_efficiency: float = Field(gt=0, lt=1)
    trend_min_move_percent: float = Field(gt=0)
    flat_max_efficiency: float = Field(gt=0, lt=1)
    range_bound_max_range_percent: float = Field(gt=0)
    reversal_min_swing_percent: float = Field(gt=0)
    reversal_min_given_back: float = Field(gt=0, le=1)
    breakout_lookback_candles: StrictInt = Field(ge=3)
    reversal_max_start_crossings: StrictInt = Field(ge=0)


class ParticipationRules(_Strict):
    minimum_stocks: StrictInt = Field(ge=10)
    broad_share: float = Field(gt=0.5, lt=1)
    index_move_percent: float = Field(gt=0)


class StressRules(_Strict):
    day_move_percent: float = Field(gt=0)
    one_candle_move_percent: float = Field(gt=0)
    low_volume_ratio: float = Field(gt=0, lt=1)


class MarketRules(_Strict):
    indicators: IndicatorRules
    direction: DirectionRules
    volatility: VolatilityRules
    opening: OpeningRules
    movement: MovementRules
    participation: ParticipationRules
    stress: StressRules

    @model_validator(mode="after")
    def _numbers_agree(self):
        i, d, v, m = self.indicators, self.direction, self.volatility, self.movement
        if i.fast_average_days >= i.slow_average_days:
            raise ValueError("the fast average must use fewer days than the slow average")
        if d.sideways_max_efficiency >= d.trend_min_efficiency:
            raise ValueError("sideways and trend limits overlap")
        if not v.calm_below_percentile < v.high_from_percentile < v.extreme_from_percentile:
            raise ValueError("volatility limits are not in order")
        if m.flat_max_efficiency >= m.trend_min_efficiency:
            raise ValueError("flat and trend limits for movement overlap")
        return self


class Settings(_Strict):
    market: MarketRules
    data: DataChecks
    risk: RiskLimits
    times: TradingTimes
    rules: TradingRules
    ai: AiSettings

    def fingerprint(self) -> str:
        """Short code that changes when any setting changes. Recorded with every run."""
        text = json.dumps(self.model_dump(mode="json"), sort_keys=True)
        return hashlib.sha256(text.encode()).hexdigest()[:16]


class SettingsError(Exception):
    pass


FILES = {"risk": ("risk_limits.toml", RiskLimits), "times": ("trading_times.toml", TradingTimes),
         "rules": ("trading_rules.toml", TradingRules), "ai": ("ai_settings.toml", AiSettings),
         "data": ("data_checks.toml", DataChecks), "market": ("market_conditions.toml", MarketRules)}


def load_settings(config_dir: Path) -> Settings:
    loaded = {}
    for name, (file_name, model) in FILES.items():
        path = Path(config_dir) / file_name
        try:
            loaded[name] = model.model_validate(tomllib.loads(path.read_text(encoding="utf-8")))
        except Exception as error:
            raise SettingsError(f"{file_name}: {error}") from error
    return Settings(**loaded)
