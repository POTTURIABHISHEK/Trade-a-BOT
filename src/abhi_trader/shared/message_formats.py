"""
message_formats.py

WHAT IT DOES : Defines what each agent sends to the next, with time, expiry and status.
WHY NEEDED   : A broken or old message must be refused.
CHANGE IT    : when you want to add information to a message.
BUILD STAGE  : 2 (Foundation)
STATUS       : BUILT (stage 2).
"""
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .clock import require_aware


class Status(str, Enum):
    OK = "OK"
    DEGRADED = "DEGRADED"      # partly usable: can never approve a new entry
    FAILED = "FAILED"


class AgentMessage(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    run_id: str = Field(min_length=1)
    agent: str = Field(min_length=1)
    agent_version: str = Field(min_length=1)
    data_time: datetime          # how fresh the information is
    created_at: datetime
    expires_at: datetime
    status: Status
    result: dict = Field(default_factory=dict)
    reasons: tuple[str, ...] = ()
    input_refs: tuple[str, ...] = ()

    @field_validator("data_time", "created_at", "expires_at")
    @classmethod
    def _has_time_zone(cls, value):
        return require_aware(value)

    @model_validator(mode="after")
    def _times_make_sense(self):
        if self.data_time > self.created_at:
            raise ValueError("data_time is after the message was created")
        if self.expires_at <= self.created_at:
            raise ValueError("expires_at must be after created_at")
        if self.status is not Status.OK and not self.reasons:
            raise ValueError("a DEGRADED or FAILED message must say why")
        return self

    def problem(self, now: datetime) -> str | None:
        """Why the next step must refuse this message, or None if it may be read."""
        require_aware(now)
        if self.status is Status.FAILED:
            return "the sending step failed"
        if now < self.created_at:
            return "the message is from the future"
        if now >= self.expires_at:
            return "the message has expired"
        return None

    def may_support_new_entry(self, now: datetime) -> bool:
        return self.problem(now) is None and self.status is Status.OK
