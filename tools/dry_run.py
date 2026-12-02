"""
dry_run.py

WHAT IT DOES : A pretend run with a made-up stock: start checks, one message, one planned order, one pretend fill.
WHY NEEDED   : Shows that a run is recorded, can be stopped, and restarts safely. NOTHING is sent anywhere.
CHANGE IT    : when you want the pretend run to show another step.
BUILD STAGE  : 2 (Foundation)
STATUS       : BUILT (stage 2). Everything in it is pretend.
RUN          : python -I tools/dry_run.py                 (a normal pretend run)
               python -I tools/dry_run.py --crash         (ends suddenly while "sending", for a restart drill)
               add  --runtime <folder>  to keep practice records somewhere else
"""
import argparse
import os
import sys
import uuid
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from abhi_trader.orchestrator.safe_start import safe_start                 # noqa: E402
from abhi_trader.orchestrator.single_instance import AlreadyRunning, SingleInstance  # noqa: E402
from abhi_trader.orchestrator.stop_control import ENTRY, StopControl      # noqa: E402
from abhi_trader.portfolio.journal import Journal                          # noqa: E402
from abhi_trader.portfolio.positions import account_from_fills             # noqa: E402
from abhi_trader.shared.clock import Clock                                 # noqa: E402
from abhi_trader.shared.database import open_database                      # noqa: E402
from abhi_trader.shared.message_formats import AgentMessage, Status        # noqa: E402
from abhi_trader.shared.money import to_decimal                            # noqa: E402
from abhi_trader.shared.settings import load_settings                      # noqa: E402


def pretend_broker_agrees(open_orders):
    """There is no broker in a dry run. This stands in only for orders that are not in doubt."""
    return [f"{o['intent_id']} is {o['state']}" for o in open_orders]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runtime", default=str(ROOT / "runtime" / "dry_run"))
    parser.add_argument("--crash", action="store_true")
    args = parser.parse_args()
    runtime, clock = Path(args.runtime), Clock()
    settings = load_settings(ROOT / "config")
    try:
        with SingleInstance(runtime):
            journal = Journal(open_database(runtime / "dry_run_journal.sqlite"), clock)
            stop = StopControl(runtime, clock)
            run_id = "dry-" + uuid.uuid4().hex[:8]
            report = safe_start(journal, stop, run_id, settings.fingerprint(), pretend_broker_agrees)
            print(f"run {run_id}   mode: {settings.rules.mode}   settings code: {settings.fingerprint()}")
            if not report.start_checks_passed:
                print("NEW ENTRIES BLOCKED:")
                for blocker in report.blockers:
                    print("  -", blocker)
                return 2

            now = clock.now()
            message = AgentMessage(run_id=run_id, agent="pretend_strategy", agent_version="0", data_time=now,
                                   created_at=now, expires_at=now + timedelta(seconds=30), status=Status.OK,
                                   result={"symbol": "PRETEND"})
            if not message.may_support_new_entry(clock.now()) or not stop.allows(ENTRY):
                print("NEW ENTRY BLOCKED")
                return 2
            journal.record(run_id, "message", message.model_dump(mode="json"))
            intent = f"{run_id}-entry"
            journal.plan_order(run_id, intent, symbol="PRETEND", side="BUY", quantity=10, purpose="entry",
                               order_type="LIMIT", limit_price="100.00")
            journal.change_state(run_id, intent, "sending", "pretend")
            if args.crash:
                print("crashing on purpose while the order is 'sending'", flush=True)
                os._exit(1)
            journal.change_state(run_id, intent, "accepted", "pretend")
            journal.record_fill(run_id, intent, f"{intent}-fill", 10, "100.00", "0")
            account = account_from_fills(to_decimal(settings.risk.capital_rupees), journal.fills())
            print("pretend order filled. Records so far:", len(journal.events()))
            print("record problems:", journal.problems() or "none")
            print("pretend holdings:", {s: h.quantity for s, h in account.holdings.items()})
            return 0
    except AlreadyRunning as error:
        print(error)
        return 3


if __name__ == "__main__":
    sys.exit(main())
