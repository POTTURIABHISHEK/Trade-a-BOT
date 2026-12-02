"""
stop_switch.py

WHAT IT DOES : Lets you see, switch on and switch off the Stop switch from the command window.
WHY NEEDED   : A way to stop new entries that works without the dashboard or the database.
CHANGE IT    : when you want another command.
BUILD STAGE  : 2 (Foundation)
STATUS       : BUILT (stage 2). It does not cancel orders or close trades.
RUN          : python -I tools/stop_switch.py status
               python -I tools/stop_switch.py stop "why"
               python -I tools/stop_switch.py resume "why"      (then type RESUME)
               add  --runtime <folder>  to use another folder (default: runtime/dry_run)
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from abhi_trader.orchestrator.stop_control import StopControl   # noqa: E402
from abhi_trader.shared.clock import Clock                      # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument("command", choices=["status", "stop", "resume"])
parser.add_argument("reason", nargs="?", default="")
parser.add_argument("--runtime", default=str(ROOT / "runtime" / "dry_run"))
args = parser.parse_args()
switch = StopControl(Path(args.runtime), Clock())

if args.command == "stop":
    switch.stop(args.reason)
elif args.command == "resume":
    try:
        switch.resume(args.reason, input("Type RESUME to allow new entries again: ").strip())
    except (PermissionError, ValueError, EOFError) as error:
        sys.exit(f"still stopped: {error}")
current = switch.stopped_reason()
print(f"STOPPED: {current}" if current else "not stopped")
