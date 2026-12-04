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
import tomllib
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

    def current_version(self) -> str | None:
        """The rules version in config/orb_test.toml, or None when it cannot be read."""
        try:
            version = tomllib.loads((self.root / "config" / "orb_test.toml").read_text(encoding="utf-8"))["version"]
        except (OSError, UnicodeError, tomllib.TOMLDecodeError, KeyError):
            return None
        return version if isinstance(version, str) and version else None

    def strategy_tests(self) -> list | None:
        """First-period result of every rules version tried, oldest first, then the current version if it has
        not been tried. None when the record cannot be read."""
        try:
            lines = (self.root / "data" / "test_results" / "orb_record.jsonl").read_text(encoding="utf-8")
        except FileNotFoundError:
            lines = ""
        except (OSError, UnicodeError):
            return None
        current = self.current_version()
        found: dict[str, dict] = {}
        try:
            for line in lines.splitlines():
                if not line.strip():
                    continue
                entry = json.loads(line)
                if entry["period"] != "first":
                    continue
                row = found.setdefault(entry["version"], {"version": entry["version"], "state": "not_run",
                                                          "trades": None, "profit": None, "finishedAt": None})
                if entry["event"] == "finished":
                    row.update(state="passed" if entry["passed"] is True else "failed", trades=entry.get("trades"),
                               profit=entry.get("profit"), finishedAt=entry["time"])
        except (ValueError, KeyError, TypeError, AttributeError):
            return None
        if current and current not in found:
            found[current] = {"version": current, "state": "not_run", "trades": None, "profit": None,
                              "finishedAt": None}
        return [{**row, "current": row["version"] == current} for row in found.values()]

    def strategy_test(self) -> str | None:
        """'not_run', 'passed' or 'failed' for the first period of the current rules version (the newest tried
        version when the rules file cannot be read)."""
        tests = self.strategy_tests()
        if tests is None:
            return None
        if not tests:
            return "not_run"
        chosen = [t for t in tests if t["current"]] or tests[-1:]
        return chosen[0]["state"]

    def news_watch(self) -> dict | None:
        """What the 24-hour news watcher last wrote (data/news_live/watch_state.json), or None when it has not run."""
        try:
            data = json.loads((self.root / "data" / "news_live" / "watch_state.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        return data if isinstance(data, dict) else None

    def status(self) -> dict:
        return {**self.stop_state(), "download": self.download(), "strategyTest": self.strategy_test(),
                "strategyTests": self.strategy_tests(), "newsWatch": self.news_watch(),
                "checkedAt": self.clock.now().isoformat(timespec="seconds")}
