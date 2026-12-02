"""
serve_dashboard.py

WHAT IT DOES : Runs the dashboard inside the Docker container ("Docker Dashboard.bat"). It listens on the container's
               port 8890; Docker publishes it as http://127.0.0.1:8891/ on THIS PC ONLY (not the network). The
               password comes from the owner's .env, mounted read-only; data/ is mounted read-only too.
WHY NEEDED   : The owner wants to open the tool from Docker and see the server works before pushing to git.
CHANGE IT    : PUBLIC_PORT together with the -p setting in "Docker Dashboard.bat".
BUILD STAGE  : 8 (dashboard)
STATUS       : BUILT 2 Dec 2026. Read-only: the live IPO refresh is off in the container.
RUN          : "Docker Dashboard.bat" (not run on Windows directly)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from abhi_trader.dashboard.controls import Controls          # noqa: E402
from abhi_trader.dashboard.login import Logins, read_password   # noqa: E402
from abhi_trader.dashboard.web_app import Dashboard          # noqa: E402

PORT, PUBLIC_PORT = 8890, 8891          # 8891 on this PC, so it never clashes with "Open Dashboard.bat" (8890)
ENV = ROOT / ".env"


def main() -> int:
    if read_password(ENV) is None:
        print("No password: the .env file was not mounted or has no DASHBOARD_PASSWORD.", flush=True)
        return 1
    server = Dashboard(PORT, ROOT / "frontend" / "dist", Controls(ROOT), Logins(ENV),
                       long_term=ROOT / "data" / "long_term", ipo=ROOT / "data" / "ipo",
                       bind="0.0.0.0", public_port=PUBLIC_PORT)
    print(f"Dashboard running in Docker: open http://127.0.0.1:{PUBLIC_PORT}/ on this PC.", flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
