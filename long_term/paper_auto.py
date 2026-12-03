"""
paper_auto.py

WHAT IT DOES : One automatic long-term paper-trading run: downloads the missing NSE daily files
               (tools/download_nse_daily.py), then books the paper buys and sells (long_term/paper_long_term.py).
               Writes its progress to data/long_term/paper/run_state.json (read by the Long term page) and the full
               output to data/long_term/paper/logs/run_<day>.log.
WHY NEEDED   : Owner (3 Dec 2026): the long-term section only showed shares and never traded, because the paper
               trader ran only when a .bat file was double-clicked. Plan: docs/TRADING_AUTOMATION_PLAN.md.
CHANGE IT    : when the run needs another step. When it runs: tools/open_dashboard.py (keep_paper_trading).
BUILD STAGE  : 5 (paper)
STATUS       : BUILT (3 Dec 2026). PAPER ONLY: no broker, no orders. A failed download still lets the paper step
               run on the days already saved.
RUN          : python -I long_term/paper_auto.py
"""
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "data" / "long_term" / "paper"
STATE = FOLDER / "run_state.json"
INDIA = timezone(timedelta(hours=5, minutes=30))
STEPS = (("Downloading NSE's daily price files...", ROOT / "tools" / "download_nse_daily.py"),
         ("Booking the paper buys and sells (rebuilding the price table can take about 15 minutes)...",
          ROOT / "long_term" / "paper_long_term.py"))


def now() -> str:
    return datetime.now(INDIA).isoformat(timespec="seconds")


def write_state(word: str, message: str, path: Path = STATE, started: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({"state": word, "message": message, "at": now(), "started": started or now()}),
                   encoding="utf-8")
    tmp.replace(path)


def read_state(path: Path = STATE) -> dict | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def last_line(text: str) -> str:
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    return lines[-1][:300] if lines else ""


def run(steps=STEPS, state: Path = STATE, call=subprocess.run, log_folder: Path | None = None) -> int:
    started = now()
    logs = log_folder or state.parent / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    log = logs / f"run_{started[:10]}.log"
    notes = []
    for i, (words, script) in enumerate(steps):
        write_state("running", words, state, started)
        done = call([sys.executable, "-I", str(script)], cwd=ROOT, capture_output=True, text=True,
                    encoding="utf-8", errors="replace")
        with log.open("a", encoding="utf-8") as f:
            f.write(f"\n===== {now()} {script.name} (exit {done.returncode})\n{done.stdout}{done.stderr}")
        said = last_line(done.stdout) or last_line(done.stderr)
        if done.returncode != 0:
            if i < len(steps) - 1:                 # the download failed: trade on the days already saved
                notes.append(f"Download problem ({said or 'no message'}); used the days already saved.")
                continue
            write_state("failed", f"{said or 'The paper step stopped.'} Full output: {log}", state, started)
            return 1
        if i == len(steps) - 1:
            notes.insert(0, said)
    write_state("done", " ".join(x for x in notes if x) or "Done.", state, started)
    return 0


if __name__ == "__main__":
    sys.exit(run())
