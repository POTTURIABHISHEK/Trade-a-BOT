"""
test_record.py

WHAT IT DOES : Keeps a record of every test run, and decides whether a run is allowed.
WHY NEEDED   : Trying many versions and keeping only the best would make luck look like skill.
CHANGE IT    : only to record more. Never delete lines from the record.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT (stage 5), tested. It is an ordinary file: it cannot stop someone deleting it by hand.
"""
import csv
import hashlib
import json
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from abhi_trader.shared.clock import INDIA
from run_backtest import Trade

ROOT = Path(__file__).resolve().parent.parent
# every file whose change could change a result
CODE_FILES = ["backtesting/run_backtest.py", "backtesting/trading_costs.py", "backtesting/prepare_test_days.py",
              "backtesting/load_history.py", "backtesting/unused_data_test.py",
              "src/abhi_trader/strategies/opening_range_breakout.py",
              "src/abhi_trader/data_quality/clean_minute_day.py",
              "src/abhi_trader/data_quality/check_minute_sample.py"]


class NotAllowed(Exception):
    pass


def code_fingerprint(root: Path = ROOT) -> str:
    digest = hashlib.sha256()
    for name in CODE_FILES:
        digest.update(name.encode())
        digest.update((root / name).read_bytes().replace(b"\r\n", b"\n"))
    return digest.hexdigest()[:16]


@dataclass
class Record:
    path: Path

    def entries(self) -> list:
        if not self.path.exists():
            return []
        # a damaged line stops everything: guessing could allow a run that must be refused
        try:
            return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]
        except json.JSONDecodeError:
            raise NotAllowed(f"the test record {self.path} is damaged: do not delete it, ask for it to be checked") from None

    def add(self, **entry):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        entry = {"time": datetime.now(INDIA).isoformat(timespec="seconds"), **entry}
        with open(self.path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, sort_keys=True) + "\n")

    def versions_tried(self) -> int:
        return len({(e["settings"], e["code"]) for e in self.entries()})


def require_approval(settings):
    if not settings.approved_by_owner:
        raise NotAllowed("the test plan is not approved")
    if settings.approved_fingerprint != settings.fingerprint():
        raise NotAllowed("the rules have changed since the owner approved them: they need approval again")


def passed_first_period(record: Record, settings_print: str, code_print: str):
    """The newest finished first-period run of exactly these rules and code, if it passed."""
    runs = [e for e in record.entries() if e["period"] == "first" and e["event"] == "finished"
            and e["settings"] == settings_print and e["code"] == code_print]
    return runs[-1] if runs and runs[-1]["passed"] else None


def require_final_allowed(record: Record, settings_print: str, code_print: str) -> dict:
    if any(e["period"] == "final" and e["event"] == "finished" for e in record.entries()):
        raise NotAllowed("the final period has already been used once: it is no longer unused data")
    first = passed_first_period(record, settings_print, code_print)
    if first is None:
        raise NotAllowed("the first period has not passed with these exact rules and code: "
                         "the final period stays unopened")
    return first


def save_trades(path: Path, trades: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(Trade._fields)
        writer.writerows(trades)


def load_trades(path: Path) -> list:
    with open(path, newline="", encoding="utf-8") as handle:
        return [Trade(date.fromisoformat(r["day"]), r["symbol"], r["buy"] == "True", int(r["quantity"]),
                      datetime.fromisoformat(r["entry_time"]), float(r["entry_price"]),
                      datetime.fromisoformat(r["exit_time"]), float(r["exit_price"]), r["exit_reason"],
                      float(r["charges"]), float(r["profit"]), r["order_unknown"] == "True")
                for r in csv.DictReader(handle)]
