"""
strategy_registry.py

WHAT IT DOES : Reads the rule cards in strategies/approved/ and hands over only the ones that may be used.
WHY NEEDED   : Only approved strategies may trade, and a changed rule must lose its approval.
CHANGE IT    : when you want to add information to a rule card.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT (stage 5). Three option cards (NIFTY put sale and two bull put spreads), status "paper" (owner, 1 Dec 2026), NOT
               approved. make_suggestions skips option cards; tools/situation_check.py shows them as paper situations.

A card is one .toml file. It is usable only when status is "approved", approved_by_owner is true and
approved_fingerprint matches the card as it stands. A badly written card stops loading altogether.
"""
import hashlib
import json
import tomllib
from datetime import time
from pathlib import Path
from typing import Literal, NamedTuple

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, model_validator

TESTS = (">=", "<=", ">", "<", "==", "!=", "in", "not_in")
APPROVED_FOLDER = Path(__file__).resolve().parent / "approved"
NOT_CLEAR_FOLDER = Path(__file__).resolve().parent / "not_clear"     # detached: failed the real-price check, never read


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Condition(_Strict):
    fact: str = Field(min_length=1)
    test: Literal[TESTS]
    value: StrictBool | StrictInt | float | str | tuple[str, ...]

    @model_validator(mode="after")
    def _value_fits_the_test(self):
        if (self.test in ("in", "not_in")) != isinstance(self.value, tuple):
            raise ValueError(f"{self.fact}: 'in' and 'not_in' need a list; other tests need one value")
        if self.test in (">=", "<=", ">", "<") and isinstance(self.value, (bool, str)):
            raise ValueError(f"{self.fact}: {self.test} needs a number")
        return self

    def text(self) -> str:
        return f"{self.fact} {self.test} {list(self.value) if isinstance(self.value, tuple) else self.value}"


class TradePlan(_Strict):
    entry_price_fact: str = Field(min_length=1)       # the price at which the entry is triggered
    stop_price_fact: str = Field(min_length=1)
    maximum_entry_distance_percent: float = Field(ge=0, le=5)
    target_in_risks: float | None = Field(default=None, gt=0)   # none: the exit rule decides
    exit_rule: str = Field(min_length=1)


class OptionPlan(_Strict):
    """For "sell_put" / "sell_call": which NIFTY option is sold, how it is protected and when it ends."""
    underlying: Literal["NIFTY"]
    strike_below_percent: float | None = Field(default=None, gt=0, le=10)   # sell_put: sold put this far below NIFTY,
                                                                            # rounded down to 50 points
    strike_above_percent: float | None = Field(default=None, gt=0, le=10)   # sell_call: sold call this far above,
                                                                            # rounded up to 50 points
    protection_points: StrictInt = Field(ge=0)           # 0 = naked; else the bought option this far further out
    expiry: Literal["nearest_weekly", "second_weekly", "third_weekly"]   # second = the weekly expiry after the nearest one
    hold: Literal["to_expiry"]
    lot_size: StrictInt = Field(gt=0)


class Evidence(_Strict):
    similar_trades: StrictInt = Field(ge=0)
    versions_tried: StrictInt = Field(ge=1)
    report: str                                        # the file that shows the test results
    profit_per_rupee_risked: float | None = None
    real_price_clear: StrictBool = False               # option cards: passed tools/real_price_check.py (real prices,
                                                       # profit in 2022-24 and 2025-26, also at 2 points per fill)


class RuleCard(_Strict):
    name: str = Field(pattern=r"^[a-z][a-z0-9_]+$")
    version: str = Field(min_length=1)
    status: Literal["draft", "tested", "paper", "approved", "paused", "removed"]
    source: str = Field(min_length=1)
    direction: Literal["buy", "short", "sell_put", "sell_call"]
    rank: StrictInt = Field(ge=1)                      # 1 is first; fixed from test results beforehand
    use_from: time
    use_until: time
    suggestion_lives_seconds: StrictInt = Field(gt=0, le=900)
    approved_by_owner: StrictBool = False
    approved_fingerprint: str = ""
    required: tuple[Condition, ...] = Field(min_length=1)
    block_if: tuple[Condition, ...] = ()
    plan: TradePlan
    evidence: Evidence
    option: OptionPlan | None = None

    @model_validator(mode="after")
    def _times_in_order(self):
        if not self.use_from < self.use_until:
            raise ValueError("use_from must be before use_until")
        if (self.direction in ("sell_put", "sell_call")) != (self.option is not None):
            raise ValueError("directions sell_put and sell_call need an [option] section, and only they may have one")
        if self.option is not None:
            below, above = self.option.strike_below_percent, self.option.strike_above_percent
            if self.direction == "sell_put" and (below is None or above is not None):
                raise ValueError("sell_put needs strike_below_percent and no strike_above_percent")
            if self.direction == "sell_call" and (above is None or below is not None):
                raise ValueError("sell_call needs strike_above_percent and no strike_below_percent")
        return self

    def fingerprint(self) -> str:
        """Changes when anything in the card changes, except the approval fields and the status."""
        data = self.model_dump(mode="json", exclude={"approved_by_owner", "approved_fingerprint", "status"})
        return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:16]

    def why_not_usable(self) -> str | None:
        if self.status != "approved":
            return f"status is {self.status}"
        if not self.approved_by_owner:
            return "the owner has not approved it"
        if self.approved_fingerprint != self.fingerprint():
            return "it changed after it was approved"
        return None


class Registry(NamedTuple):
    usable: tuple            # best rank first
    not_usable: dict         # name -> reason


class RuleCardError(Exception):
    pass


def load_registry(folder: Path = APPROVED_FOLDER) -> Registry:
    cards = []
    for path in sorted(Path(folder).glob("*.toml")):
        try:
            cards.append(RuleCard.model_validate(tomllib.loads(path.read_text(encoding="utf-8"))))
        except Exception as error:
            raise RuleCardError(f"{path.name}: {error}") from error
    usable = sorted((c for c in cards if c.why_not_usable() is None), key=lambda c: c.rank)
    for what, values in (("name", [c.name for c in cards]), ("rank", [c.rank for c in usable])):
        if len(values) != len(set(values)):
            raise RuleCardError(f"two rule cards have the same {what}")
    return Registry(tuple(usable), {c.name: c.why_not_usable() for c in cards if c.why_not_usable()})
