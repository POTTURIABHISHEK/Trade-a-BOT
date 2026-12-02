"""
test_settings.py

WHAT IT DOES : Reads config/orb_test.toml and refuses missing, unknown or impossible values.
WHY NEEDED   : A typing mistake must stop a test, not quietly change its result.
CHANGE IT    : when you add a setting to config/orb_test.toml (add it here too).
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT (stage 5, first part), tested.
"""
import hashlib
import json
import tomllib
from datetime import date, time
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, model_validator


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Stocks(_Strict):
    universe_size: StrictInt = Field(ge=1)
    universe_lookback_days: StrictInt = Field(ge=1)
    minimum_price: float = Field(gt=0)
    minimum_daily_movement_percent: float = Field(ge=0)


class Signal(_Strict):
    first_candle_rule: Literal["widen_open"]      # the only rule the code has
    opening_minutes: StrictInt = Field(ge=1, le=60)
    volume_average_days: StrictInt = Field(ge=1)
    minimum_relative_volume: float = Field(ge=0)
    top_stocks: StrictInt = Field(ge=1)
    stop_share_of_daily_movement: float = Field(gt=0, lt=1)
    maximum_entry_jump_in_stops: float = Field(ge=0)
    last_entry_before: time
    close_from: time


class Limits(_Strict):
    capital_rupees: StrictInt = Field(gt=0)
    risk_per_trade_rupees: StrictInt = Field(gt=0)
    maximum_rupees_per_stock: StrictInt = Field(gt=0)
    maximum_open: StrictInt = Field(ge=1)
    maximum_new_trades_per_day: StrictInt = Field(ge=1)
    stop_new_trades_at_daily_loss_rupees: StrictInt = Field(gt=0)
    losing_trades_before_pause: StrictInt = Field(ge=1)


class Charges(_Strict):
    brokerage_per_order_rupees: float = Field(ge=0)
    brokerage_percent: float | None = Field(default=None, ge=0, lt=5)   # None: a flat amount per order
    securities_tax_sell_percent: float = Field(ge=0, lt=5)
    exchange_percent: float = Field(ge=0, lt=5)
    sebi_percent: float = Field(ge=0, lt=5)
    stamp_buy_percent: float = Field(ge=0, lt=5)
    gst_percent: float = Field(ge=0, lt=100)


class Slippage(_Strict):
    normal_percent_per_side: float = Field(ge=0, lt=5)
    higher_percent_per_side: float = Field(ge=0, lt=5)


class Periods(_Strict):
    develop_first: date
    develop_last: date
    final_first: date
    final_last: date


class PassMarks(_Strict):
    minimum_trades_total: StrictInt = Field(ge=1)
    minimum_trades_final: StrictInt = Field(ge=1)
    drop_best_share_of_trades: float = Field(gt=0, lt=1)
    largest_fall_rupees: StrictInt = Field(gt=0)


class TestSettings(_Strict):
    version: str = Field(min_length=1)
    approved_by_owner: StrictBool
    approved_fingerprint: str
    stocks: Stocks
    signal: Signal
    limits: Limits
    charges: Charges
    slippage: Slippage
    periods: Periods
    pass_marks: PassMarks

    @model_validator(mode="after")
    def _agree(self):
        p = self.periods
        if not p.develop_first < p.develop_last < p.final_first < p.final_last:
            raise ValueError("the two test periods overlap or are out of order")
        if not self.signal.last_entry_before < self.signal.close_from:
            raise ValueError("the last entry time must be before the closing time")
        if self.slippage.higher_percent_per_side <= self.slippage.normal_percent_per_side:
            raise ValueError("the higher slippage must be higher than the normal one")
        return self

    def fingerprint(self) -> str:
        """Changes when any rule changes (approval alone does not change it)."""
        data = self.model_dump(mode="json", exclude={"approved_by_owner", "approved_fingerprint"})
        return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:16]


def load_test_settings(path: Path) -> TestSettings:
    return TestSettings.model_validate(tomllib.loads(Path(path).read_text(encoding="utf-8")))
