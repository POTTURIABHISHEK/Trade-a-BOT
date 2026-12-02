"""Checks time, money, messages and settings."""
import shutil
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from pydantic import ValidationError

from abhi_trader.shared.clock import INDIA, ReplayClock
from abhi_trader.shared.message_formats import AgentMessage, Status
from abhi_trader.shared.money import round_price, round_quantity_down, to_decimal, to_paise
from abhi_trader.shared.settings import SettingsError, load_settings

CONFIG = Path(__file__).resolve().parents[2] / "config"
T = datetime(2026, 11, 30, 10, 0, tzinfo=INDIA)


def test_replay_clock_moves_only_forward_and_needs_a_time_zone():
    clock = ReplayClock(T)
    clock.advance(5)
    assert clock.now() == T + timedelta(seconds=5)
    with pytest.raises(ValueError):
        clock.advance(-1)
    with pytest.raises(ValueError):
        ReplayClock(datetime(2026, 11, 30, 10, 0))


def test_money_is_exact_and_refuses_floats():
    assert to_decimal("0.1") + to_decimal("0.2") == Decimal("0.3")
    assert to_paise("10.005") == Decimal("10.01")
    for bad in (0.1, True):
        with pytest.raises(TypeError):
            to_decimal(bad)
    with pytest.raises(ValueError):
        to_decimal("NaN")


def test_price_steps_and_lots():
    assert round_price("100.07", "0.05", "down") == Decimal("100.05")
    assert round_price("100.07", "0.05", "up") == Decimal("100.10")
    assert round_price("100.05", "0.05", "up") == Decimal("100.05")
    assert round_quantity_down("40.99") == 40
    assert round_quantity_down("129", 65) == 65
    assert round_quantity_down("64", 65) == 0
    assert round_quantity_down("-3") == 0


def message(**changes):
    values = dict(run_id="r", agent="a", agent_version="1", data_time=T, created_at=T,
                  expires_at=T + timedelta(seconds=30), status=Status.OK)
    values.update(changes)
    return AgentMessage(**values)


def test_only_a_fresh_ok_message_can_support_an_entry():
    assert message().may_support_new_entry(T)
    assert not message().may_support_new_entry(T + timedelta(seconds=30))
    assert not message().may_support_new_entry(T - timedelta(seconds=1))
    assert not message(status=Status.DEGRADED, reasons=("slow",)).may_support_new_entry(T)
    assert message(status=Status.FAILED, reasons=("x",)).problem(T) == "the sending step failed"


@pytest.mark.parametrize("changes", [
    {"data_time": T + timedelta(seconds=1)}, {"expires_at": T}, {"status": Status.FAILED},
    {"created_at": datetime(2026, 11, 30, 10, 0)}, {"surprise": 1}, {"run_id": ""},
])
def test_broken_messages_are_refused(changes):
    with pytest.raises(ValidationError):
        message(**changes)


def test_the_real_settings_load_and_match_the_approved_values():
    settings = load_settings(CONFIG)
    assert settings.rules.mode == "paper"
    assert settings.risk.capital_rupees == 60000
    assert settings.risk.per_trade_risk_rupees.high_confidence == 300
    assert settings.risk.daily.stop_new_trades_at_loss_rupees == 900
    assert settings.risk.total.pause_for_review_at_fall_rupees == 6000
    assert settings.ai.deadline_seconds == 20
    assert len(settings.fingerprint()) == 16


@pytest.mark.parametrize("file, old, new", [
    ("risk_limits.toml", "high_confidence = 300", "high_confidence = 3000"),         # above daily limit
    ("risk_limits.toml", "high_confidence = 300", 'high_confidence = "300"'),        # text, not a number
    ("risk_limits.toml", "max_open = 2", "max_opne = 2"),                           # typing mistake
    ("risk_limits.toml", "use_borrowed_buying_power = false", "use_borrowed_buying_power = true"),
    ("risk_limits.toml", "low_confidence = 0", "low_confidence = 50"),
    ("trading_rules.toml", 'mode = "paper"', 'mode = "real"'),
    ("trading_rules.toml", 'delivery = "suggestions_only"', 'delivery = "automatic_orders"'),
    ("trading_rules.toml", 'urgent_order = "price_capped"', 'urgent_order = "market"'),
    ("trading_times.toml", 'start_closing_intraday_trades = "15:10"', 'start_closing_intraday_trades = "14:00"'),
    ("ai_settings.toml", "stop_at_requests_per_day = 50", "stop_at_requests_per_day = 10"),
    ("ai_settings.toml", "deadline_seconds = 20", 'deadline_seconds = 20\napi_key = "x"'),
])
def test_wrong_settings_stop_the_tool(tmp_path, file, old, new):
    shutil.copytree(CONFIG, tmp_path / "config")
    path = tmp_path / "config" / file
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1
    path.write_text(text.replace(old, new), encoding="utf-8")
    with pytest.raises(SettingsError):
        load_settings(tmp_path / "config")


def test_a_changed_limit_changes_the_settings_code(tmp_path):
    shutil.copytree(CONFIG, tmp_path / "config")
    path = tmp_path / "config" / "risk_limits.toml"
    path.write_text(path.read_text(encoding="utf-8").replace("max_open = 2", "max_open = 1"), encoding="utf-8")
    assert load_settings(tmp_path / "config").fingerprint() != load_settings(CONFIG).fingerprint()


def test_a_missing_settings_file_stops_the_tool(tmp_path):
    with pytest.raises(SettingsError):
        load_settings(tmp_path)
