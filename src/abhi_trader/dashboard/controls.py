"""
controls.py

WHAT IT DOES : Does what the screens ask: Stop and resume, and reads the real state of this PC's tool.
WHY NEEDED   : You must be able to take control, and see true progress without opening files.
CHANGE IT    : when you want to change what a button does or what the System page shows.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : PARTLY BUILT (stage 8): Stop, resume, download progress and strategy test state. Close All is
               NOT built. Nothing here talks to a broker.

Anything that cannot be read is reported as unknown (None), never as fine.
"""
import json
from datetime import datetime
from pathlib import Path

from ..orchestrator.stop_control import StopControl
from ..shared.clock import INDIA, Clock


class Controls:
    def __init__(self, root: Path, runtime: Path | None = None, clock: Clock | None = None):
        self.root, self.clock = Path(root), clock or Clock()
        self.switch = StopControl(runtime or self.root / "runtime" / "dry_run", self.clock)

    def stop_state(self) -> dict:
        reason = self.switch.stopped_reason()
        return {"stopOn": reason is not None, "stopReason": reason}

    def stop(self, reason: str) -> dict:
        self.switch.stop(reason)
        return self.stop_state()

    def resume(self, reason: str, confirm: str) -> dict:
        self.switch.resume(reason, confirm)          # refuses unless the word is exactly RESUME
        return self.stop_state()

    def download(self) -> dict | None:
        """Progress of the 2022-2024 download. It cannot tell whether the downloader window is open."""
        folder = self.root / "data" / "kotak_history" / "first_period"
        try:
            plan = json.loads((folder / "download_plan.json").read_text(encoding="utf-8"))
            record = folder / "downloaded.jsonl"
            saved = set()
            for line in record.read_text(encoding="utf-8").splitlines():
                try:
                    entry = json.loads(line)
                    saved.add((entry["symbol"], entry["from"]))
                except (json.JSONDecodeError, KeyError, TypeError):
                    continue                          # a line still being written
            last = datetime.fromtimestamp(record.stat().st_mtime, INDIA)
            return {"saved": len(saved), "needed": len(plan["needed"]), "complete": plan["complete"] is True,
                    "stocksNotFound": len(plan["not_in_kotak"]),
                    "lastSavedAt": last.isoformat(timespec="seconds")}
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def strategy_test(self) -> str | None:
        """'not_run', 'passed' or 'failed' for the first period."""
        try:
            lines = (self.root / "data" / "test_results" / "orb_record.jsonl").read_text(encoding="utf-8")
        except FileNotFoundError:
            return "not_run"
        except (OSError, UnicodeError):
            return None
        try:
            entries = [json.loads(line) for line in lines.splitlines() if line.strip()]
            done = [e for e in entries if e["event"] == "finished" and e["period"] == "first"]
            if not done:
                return "not_run"
            return "passed" if done[-1]["passed"] is True else "failed"
        except (ValueError, KeyError, TypeError):
            return None

    def status(self) -> dict:
        return {**self.stop_state(), "download": self.download(), "strategyTest": self.strategy_test(),
                "checkedAt": self.clock.now().isoformat(timespec="seconds")}
