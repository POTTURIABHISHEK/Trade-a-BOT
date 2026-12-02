"""
open_dashboard.py

WHAT IT DOES : Starts the screens with password login on this PC and opens them in your browser.
WHY NEEDED   : One command to start the dashboard.
CHANGE IT    : when you want another port or start-up step.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8), this PC only.
RUN          : python -I tools/open_dashboard.py        add --no-browser to only start it
               (build the screens first: npm run build, in the frontend folder)
"""
import argparse
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from abhi_trader.dashboard.controls import Controls          # noqa: E402
from abhi_trader.dashboard.login import Logins, read_password   # noqa: E402
from abhi_trader.dashboard.web_app import Dashboard          # noqa: E402

PORT = 8890            # the old tool's dashboard uses 8877
LIVE_IPOS = ROOT / "ipo_analysis" / "live_ipos.py"


class IpoRefresher:
    """Runs ipo_analysis/live_ipos.py in its own process, one at a time. Its progress goes to
    data/ipo/refresh_state.json, which the New IPOs screen reads."""

    def __init__(self):
        self.process, self.lock = None, threading.Lock()

    def __call__(self, *extra: str) -> tuple[bool, str]:
        with self.lock:
            if self.process is not None and self.process.poll() is None:
                return False, "A refresh is already running."
            self.process = subprocess.Popen([sys.executable, "-I", str(LIVE_IPOS), *extra], cwd=ROOT,
                                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True, "Refresh started. ChatGPT takes a few minutes; this screen updates by itself."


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
                           ipo_refresh=(refresher := IpoRefresher()))
    except OSError:
        print(f"Port {PORT} is already in use. Is the dashboard already open in another window?")
        return 1
    address = f"http://127.0.0.1:{PORT}/"
    print(f"ABHI AI Trader is running at {address}  (this PC only)\nClose this window to stop it.", flush=True)
    refresher("--if-stale")            # fetch live IPOs in the background when the saved list is old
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
