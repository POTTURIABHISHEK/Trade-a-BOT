"""
stop_control.py

WHAT IT DOES : The Stop switch. Stop blocks NEW entries and keeps protection and exits allowed.
WHY NEEDED   : You must be able to stop new trading even if other parts are broken.
CHANGE IT    : when you want to change what Stop blocks.
BUILD STAGE  : 2 (Foundation)
STATUS       : BUILT (stage 2). It only answers "is this allowed?"; the order manager (stage 6) must ask it
               immediately before every send. Cancelling unfilled orders and Close All are not built yet.

The switch is a plain file, so it does not depend on the database. A file named STOP in the runtime
folder means stopped, however it got there. If the switch cannot be read, the answer is "stopped".
"""
import json
import os
from pathlib import Path

from ..shared.clock import Clock

ENTRY = "new_entry"
ALWAYS_ALLOWED = {"cancel_unfilled_entry", "place_protective_stop", "reduce_or_exit"}


class StopControl:
    def __init__(self, runtime_dir: Path, clock: Clock):
        self.folder, self.clock = Path(runtime_dir), clock
        self.flag = self.folder / "STOP"

    def stopped_reason(self) -> str | None:
        """None means not stopped."""
        try:
            if not self.folder.is_dir():
                return "the runtime folder is missing, so the switch cannot be trusted"
            try:
                os.stat(self.flag)
            except FileNotFoundError:
                return None
            try:
                return json.loads(self.flag.read_text(encoding="utf-8"))["reason"]
            except Exception:
                return "a STOP file exists"
        except OSError as error:
            return f"the stop switch cannot be read ({type(error).__name__})"

    def allows(self, action: str) -> bool:
        if action in ALWAYS_ALLOWED:
            return True
        if action != ENTRY:
            raise ValueError(f"unknown action: {action}")
        return self.stopped_reason() is None

    def _history(self, what: str, reason: str) -> None:
        with (self.folder / "stop_history.log").open("a", encoding="utf-8") as log:
            log.write(json.dumps({"at": self.clock.now().isoformat(), "what": what, "reason": reason}) + "\n")

    def stop(self, reason: str) -> None:
        reason = reason.strip() or "no reason given"
        self.folder.mkdir(parents=True, exist_ok=True)
        temporary = self.folder / "STOP.new"
        temporary.write_text(json.dumps({"reason": reason, "at": self.clock.now().isoformat()}), encoding="utf-8")
        os.replace(temporary, self.flag)        # appears all at once
        self._history("stop", reason)

    def resume(self, reason: str, confirm: str) -> None:
        """Only a person may call this, and must type RESUME."""
        if confirm != "RESUME":
            raise PermissionError("to resume, type RESUME exactly")
        if not reason.strip():
            raise ValueError("say why trading may resume")
        self._history("resume", reason.strip())
        self.flag.unlink(missing_ok=True)
