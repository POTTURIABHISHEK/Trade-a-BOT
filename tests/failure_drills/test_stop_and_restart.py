"""Failure drills: Stop switch, two copies, damaged records, and a real sudden crash followed by a restart."""
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

from abhi_trader.orchestrator.safe_start import safe_start
from abhi_trader.orchestrator.single_instance import AlreadyRunning, SingleInstance
from abhi_trader.orchestrator.stop_control import ENTRY, StopControl
from abhi_trader.portfolio.journal import Journal
from abhi_trader.shared.clock import INDIA, ReplayClock
from abhi_trader.shared.database import open_database

ROOT = Path(__file__).resolve().parents[2]
CLOCK = ReplayClock(datetime(2026, 11, 30, 10, 0, tzinfo=INDIA))
AGREES = lambda orders: []


@pytest.fixture
def parts(tmp_path):
    database = open_database(tmp_path / "j.sqlite")
    yield Journal(database, CLOCK), StopControl(tmp_path, CLOCK)
    database.close()


def add_order(journal, intent, state):
    journal.plan_order("old", intent, symbol="P", side="BUY", quantity=1, purpose="entry", order_type="LIMIT", limit_price="10")
    for step in {"planned": [], "sending": ["sending"], "accepted": ["sending", "accepted"]}[state]:
        journal.change_state("old", intent, step)


def test_stop_blocks_entries_but_never_protection_or_exits(tmp_path):
    stop = StopControl(tmp_path, CLOCK)
    assert stop.allows(ENTRY)
    stop.stop("testing")
    assert not stop.allows(ENTRY) and stop.stopped_reason() == "testing"
    for action in ("cancel_unfilled_entry", "place_protective_stop", "reduce_or_exit"):
        assert stop.allows(action)
    assert not StopControl(tmp_path, CLOCK).allows(ENTRY)          # still stopped after a restart
    with pytest.raises(PermissionError):
        stop.resume("ok", "resume")
    with pytest.raises(ValueError):
        stop.resume("  ", "RESUME")
    stop.resume("checked", "RESUME")
    assert stop.allows(ENTRY)
    assert len((tmp_path / "stop_history.log").read_text(encoding="utf-8").splitlines()) == 2


def test_hand_made_empty_or_broken_stop_file_still_stops(tmp_path):
    stop = StopControl(tmp_path, CLOCK)
    (tmp_path / "STOP").write_text("", encoding="utf-8")
    assert not stop.allows(ENTRY)


def test_missing_runtime_folder_means_stopped(tmp_path):
    assert not StopControl(tmp_path / "nowhere", CLOCK).allows(ENTRY)


def test_unknown_action_is_an_error(tmp_path):
    with pytest.raises(ValueError):
        StopControl(tmp_path, CLOCK).allows("anything")


def test_only_one_copy_may_run(tmp_path):
    with SingleInstance(tmp_path):
        with pytest.raises(AlreadyRunning):
            with SingleInstance(tmp_path):
                pass
    with SingleInstance(tmp_path):
        pass


def test_start_without_a_broker_check_blocks_entries(parts):
    journal, stop = parts
    report = safe_start(journal, stop, "r", "code")
    assert not report.start_checks_passed and "the broker has not been checked" in report.blockers


def test_clean_start_passes_when_the_broker_agrees(parts):
    journal, stop = parts
    assert safe_start(journal, stop, "r", "code", AGREES).start_checks_passed


def test_unsent_is_cancelled_and_interrupted_send_becomes_unknown_and_blocks(parts):
    journal, stop = parts
    add_order(journal, "never_sent", "planned")
    add_order(journal, "in_flight", "sending")
    report = safe_start(journal, stop, "r", "code", AGREES)
    assert journal.order("never_sent")["state"] == "cancelled"
    assert journal.order("in_flight")["state"] == "unknown"
    assert not report.start_checks_passed
    assert [o["intent_id"] for o in report.attention] == ["in_flight"]
    # restarting again must not make it any safer by itself
    assert not safe_start(journal, stop, "r2", "code", AGREES).start_checks_passed


def test_broker_difference_or_failure_blocks(parts):
    journal, stop = parts
    add_order(journal, "a", "accepted")
    assert not safe_start(journal, stop, "r", "code", lambda orders: ["broker does not know a"]).start_checks_passed

    def broken(orders):
        raise TimeoutError
    assert "the broker check failed (TimeoutError)" in safe_start(journal, stop, "r", "code", broken).blockers


def test_stop_and_damaged_records_block_the_start(parts):
    journal, stop = parts
    stop.stop("manual")
    assert "Stop is on: manual" in safe_start(journal, stop, "r", "code", AGREES).blockers
    journal.db.run("UPDATE events SET details = '{}' WHERE seq = 1")
    count = len(journal.db.run("SELECT * FROM events"))
    report = safe_start(journal, stop, "r2", "code", AGREES)
    assert report.blockers[0].startswith("journal problem")
    assert len(journal.db.run("SELECT * FROM events")) == count        # nothing written into damaged records


def run_tool(name, runtime, *extra):
    return subprocess.run([sys.executable, "-I", str(ROOT / "tools" / name), *extra, "--runtime", str(runtime)],
                          capture_output=True, text=True, timeout=60)


def test_real_sudden_crash_then_safe_restart(tmp_path):
    crashed = run_tool("dry_run.py", tmp_path, "--crash")
    assert crashed.returncode == 1 and "crashing on purpose" in crashed.stdout
    restarted = run_tool("dry_run.py", tmp_path)
    assert restarted.returncode == 2, restarted.stdout + restarted.stderr
    assert "unknown result" in restarted.stdout
    database = open_database(tmp_path / "dry_run_journal.sqlite")
    journal = Journal(database, CLOCK)
    assert journal.problems() == []
    assert [o["state"] for o in journal.open_orders()] == ["unknown"]   # exactly one, and not resent
    database.close()


def test_dry_run_records_and_the_stop_tool_blocks_the_next_run(tmp_path):
    first = run_tool("dry_run.py", tmp_path)
    assert first.returncode == 0, first.stdout + first.stderr
    assert "record problems: none" in first.stdout
    assert "STOPPED: drill" in run_tool("stop_switch.py", tmp_path, "stop", "drill").stdout
    blocked = run_tool("dry_run.py", tmp_path)
    assert blocked.returncode == 2 and "Stop is on: drill" in blocked.stdout
