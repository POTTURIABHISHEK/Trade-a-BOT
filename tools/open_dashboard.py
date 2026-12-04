"""
open_dashboard.py

WHAT IT DOES : Starts the screens with password login on this PC and opens them in your browser.
WHY NEEDED   : One command to start the dashboard.
CHANGE IT    : when you want another port or start-up step.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8), this PC only. Refreshes the IPOs every hour and when the date changes. Runs the
               long-term PAPER trader at start and every weekday evening (docs/TRADING_AUTOMATION_PLAN.md).
RUN          : python -I tools/open_dashboard.py        add --no-browser to only start it
               (build the screens first: npm run build, in the frontend folder)
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
import subprocess
import sys
import threading
import time
import tomllib
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from abhi_trader.risk.capital_plan import CapitalPlans      # noqa: E402
from abhi_trader.dashboard.controls import Controls          # noqa: E402
from abhi_trader.dashboard.login import Logins, read_password   # noqa: E402
from abhi_trader.dashboard.web_app import Dashboard          # noqa: E402

PORT = 8890            # the old tool's dashboard uses 8877
REFRESH_IPOS = ROOT / "ipo_analysis" / "refresh_ipos.py"     # SEBI list and filings, news, saved pages; no AI key
PAPER_AUTO = ROOT / "long_term" / "paper_auto.py"           # NSE daily files, then the long-term paper trades
PAPER_HOUR, PAPER_MINUTE = 19, 15                           # NSE's daily files are out by then (India time)
INDIA = timezone(timedelta(hours=5, minutes=30))


class IpoRefresher:
    """Runs ipo_analysis/refresh_ipos.py in its own process, one at a time. Its progress goes to
    data/ipo/refresh_state.json, which the New IPOs screen reads."""

    def __init__(self):
        self.process, self.lock = None, threading.Lock()

    def __call__(self, *extra: str) -> tuple[bool, str]:
        with self.lock:
            if self.process is not None and self.process.poll() is None:
                return False, "A refresh is already running."
            self.process = subprocess.Popen([sys.executable, "-I", str(REFRESH_IPOS), *extra], cwd=ROOT,
                                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True, "Refresh started: SEBI, news and saved pages. This screen updates by itself."


class PaperRunner:
    """Runs long_term/paper_auto.py in its own process, one at a time. PAPER ONLY: it never sends an order.
    Its progress goes to data/long_term/paper/run_state.json, which the Long term page reads."""

    def __init__(self, script: Path = PAPER_AUTO, start=subprocess.Popen):
        self.script, self.start, self.process, self.lock = script, start, None, threading.Lock()

    def __call__(self) -> tuple[bool, str]:
        with self.lock:
            if self.process is not None and self.process.poll() is None:
                return False, "A paper-trading run is already going."
            self.process = self.start([sys.executable, "-I", str(self.script)], cwd=ROOT,
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True, "Paper trading started: NSE's daily files first, then the paper buys and sells."


def paper_due(moment: datetime, last_day) -> bool:
    """True on a weekday after 19:15 India time, once a day."""
    return (moment.weekday() < 5 and (moment.hour, moment.minute) >= (PAPER_HOUR, PAPER_MINUTE)
            and moment.date() != last_day)


def keep_paper_trading(run, now=None, sleep=time.sleep, rounds: int | None = None, last_day=None) -> None:
    """Runs the long-term paper trader every weekday evening (meant for a background thread)."""
    clock = now or (lambda: datetime.now(INDIA))
    while rounds is None or rounds > 0:
        sleep(60)
        moment = clock()
        if paper_due(moment, last_day):
            run()
            last_day = moment.date()
        if rounds is not None:
            rounds -= 1


def keep_ipos_fresh(refresh, minutes: int, now=None, sleep=time.sleep, rounds: int | None = None) -> None:
    """Runs the IPO refresh every `minutes`, and at once when the India date changes (plan section 10).
    Meant for a background thread; `rounds` limits it in tests."""
    india = timezone(timedelta(hours=5, minutes=30))
    clock = now or (lambda: datetime.now(india))
    last_day, last_run = clock().date(), clock()
    while rounds is None or rounds > 0:
        sleep(60)
        moment = clock()
        if moment.date() != last_day or moment - last_run >= timedelta(minutes=minutes):
            refresh()
            last_day, last_run = moment.date(), moment
        if rounds is not None:
            rounds -= 1


def already_running(port: int) -> str:
    """What to tell the owner when the port is taken: an up-to-date dashboard, an old one, or something else."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/session", timeout=3) as reply:
            answer = json.loads(reply.read())
    except (OSError, ValueError):
        return f"Port {port} is used by another program. Close it, then start the dashboard again."
    if not isinstance(answer, dict) or answer.get("outdated") is not False:
        return (f"An OLD copy of the dashboard is still running on port {port}: the code changed after it started.\n"
                "Close its black window, then start the dashboard again.")
    return f"The dashboard is already running: open http://127.0.0.1:{port}/ (its black window is open)."


def main() -> int:
    parser = argparse.ArgumentParser(description="Start the ABHI AI Trader screens on this PC.")
    parser.add_argument("--no-browser", action="store_true")
    options = parser.parse_args()
    screens = ROOT / "frontend" / "dist"
    if not (screens / "index.html").is_file():
        print("The screens are not built. In the frontend folder run: npm run build")
        return 1
    if read_password(ROOT / ".env") is None:
        print("No password is set, so nobody could log in. Add DASHBOARD_PASSWORD=... to the .env file.")
        return 1
    try:
        server = Dashboard(PORT, screens, Controls(ROOT), Logins(ROOT / ".env"),
                           long_term=ROOT / "data" / "long_term", ipo=ROOT / "data" / "ipo",
                           ipo_refresh=(refresher := IpoRefresher()), paper_run=(paper := PaperRunner()),
                           capital=CapitalPlans(ROOT / "data" / "capital"))
    except OSError:
        print(already_running(PORT))
        return 1
    address = f"http://127.0.0.1:{PORT}/"
    print(f"ABHI AI Trader is running at {address}  (this PC only)\nClose this window to stop it.", flush=True)
    refresher()                        # new IPOs, official figures and news, in the background
    try:
        minutes = int(tomllib.loads((ROOT / "config" / "ipo_sources.toml").read_text(encoding="utf-8")).get(
            "auto_refresh_minutes", 60))
    except (OSError, ValueError, tomllib.TOMLDecodeError):
        minutes = 60
    threading.Thread(target=keep_ipos_fresh, args=(refresher, max(15, minutes)), daemon=True).start()
    paper()                            # long-term paper trading: missing NSE days, then the paper buys and sells
    started = datetime.now(INDIA)
    threading.Thread(target=keep_paper_trading, kwargs={
        "run": paper, "last_day": started.date() if paper_due(started, None) else None}, daemon=True).start()
    if not options.no_browser:
        webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
