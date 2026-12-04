"""
serve.py

WHAT IT DOES : Runs the full dashboard inside the AWS container, as "Open Dashboard.bat" does on the PC: rates the IPO
               scorecards, serves the screens with password login, refreshes the IPOs every hour (and when the India
               date changes) and runs the long-term PAPER trader every weekday after 19:15 India time.
               It listens on the container's port 8890. compose.yaml publishes it on the server's 127.0.0.1:8891 ONLY:
               it is reached through an SSH tunnel, never from the internet (no HTTPS or authenticator login yet).
WHY NEEDED   : The owner wants the tool running on AWS (4 Dec 2026) the same way it runs on the PC.
CHANGE IT    : PUBLIC_PORT (environment) together with the ports line in compose.yaml and the SSH tunnel.
               AUTO_IPO_REFRESH=0 / AUTO_PAPER=0 switch the background jobs off.
BUILD STAGE  : 8 (dashboard) / 10 (AWS)
STATUS       : BUILT 4 Dec 2026. PAPER ONLY: nothing here sends an order.
RUN          : docker compose up -d        (not run on Windows directly)
"""
import os
import signal
import subprocess
import sys
import threading
import time
import tomllib
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

from abhi_trader.risk.capital_plan import CapitalPlans      # noqa: E402
from abhi_trader.dashboard.controls import Controls          # noqa: E402
from abhi_trader.dashboard.login import Logins, read_password   # noqa: E402
from abhi_trader.dashboard.web_app import Dashboard          # noqa: E402
from live_paper_day import read_env_key                      # noqa: E402
import live_day_check as live                                 # noqa: E402
import news_check                                             # noqa: E402
from abhi_trader.news import watch_news                       # noqa: E402
from abhi_trader.sources.news_feeds import FEEDS              # noqa: E402
from open_dashboard import (INDIA, IpoRefresher, PaperRunner, keep_ipos_fresh,   # noqa: E402
                            keep_paper_trading, paper_due)

PORT = 8890
ENV = ROOT / ".env"
LIVE_PAPER_START = (9, 15)
LIVE_PAPER_CUTOFF = (15, 10)


def switched_on(name: str) -> bool:
    return os.environ.get(name, "1").strip().lower() not in {"0", "false", "no", "off"}


def refresh_minutes() -> int:
    try:
        settings = tomllib.loads((ROOT / "config" / "ipo_sources.toml").read_text(encoding="utf-8"))
        return max(15, int(settings.get("auto_refresh_minutes", 60)))
    except (OSError, ValueError, tomllib.TOMLDecodeError):
        return 60


def live_paper_due(moment: datetime, last_day) -> bool:
    """True on a weekday between 09:15 and 15:10 India time, once a day."""
    return (moment.weekday() < 5
            and LIVE_PAPER_START <= (moment.hour, moment.minute) <= LIVE_PAPER_CUTOFF
            and moment.date() != last_day)


def run_live_paper_day(root: Path = ROOT) -> int:
    """Run preflight + live_paper_day --auto using KOTAK_CONSUMER_KEY from .env."""
    if not read_env_key(root / ".env"):
        print("Live Paper Day skipped: KOTAK_CONSUMER_KEY is not set in .env.", flush=True)
        return 1
    pre = subprocess.run([sys.executable, "-I", str(root / "tools" / "paper_preflight.py")], cwd=root)
    if pre.returncode >= 2:
        print("Live Paper Day skipped: paper_preflight.py reported STOP issues.", flush=True)
        return pre.returncode
    res = subprocess.run([sys.executable, "-I", str(root / "tools" / "live_paper_day.py"), "--auto"], cwd=root)
    return res.returncode


def keep_live_paper_trading(run, now=None, sleep=time.sleep, rounds: int | None = None, last_day=None) -> None:
    """Runs the intraday live paper day on weekday mornings (meant for a background thread)."""
    clock = now or (lambda: datetime.now(INDIA))
    while rounds is None or rounds > 0:
        moment = clock()
        if live_paper_due(moment, last_day):
            last_day = moment.date()
            run()
        if rounds is not None:
            rounds -= 1
            if rounds <= 0:
                break
        sleep(60)


def stop_on_sigterm(*_):
    raise KeyboardInterrupt          # "docker stop": close the server cleanly


def main() -> int:
    public_port = int(os.environ.get("PUBLIC_PORT", "8891"))
    screens = ROOT / "frontend" / "dist"
    if not (screens / "index.html").is_file():
        print("The screens are not in the image (frontend/dist). Rebuild: docker compose build --no-cache", flush=True)
        return 1
    if read_password(ENV) is None:
        print("No password: /app/.env is not mounted or has no DASHBOARD_PASSWORD. See deploy/README.md.", flush=True)
        return 1
    for folder in (ROOT / "data", ROOT / "runtime"):
        if not os.access(folder, os.W_OK):
            print(f"{folder} cannot be written: on the server run  sudo chown -R 1000:1000 data runtime", flush=True)
            return 1
    # the same first step as "Open Dashboard.bat": rate every IPO scorecard again (a failure is not fatal)
    subprocess.run([sys.executable, "-I", str(ROOT / "ipo_analysis" / "ipo_scorecard.py")], cwd=ROOT,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    refresher = IpoRefresher() if switched_on("AUTO_IPO_REFRESH") else None
    paper = PaperRunner() if switched_on("AUTO_PAPER") else None
    live_paper = switched_on("AUTO_LIVE_PAPER")
    news_watch = switched_on("AUTO_NEWS_WATCH")
    server = Dashboard(PORT, screens, Controls(ROOT), Logins(ENV),
                       long_term=ROOT / "data" / "long_term", ipo=ROOT / "data" / "ipo",
                       ipo_refresh=refresher, paper_run=paper, bind="0.0.0.0", public_port=public_port,
                       capital=CapitalPlans(ROOT / "data" / "capital"))
    signal.signal(signal.SIGTERM, stop_on_sigterm)
    print(f"ABHI AI Trader is running. Through the SSH tunnel open http://127.0.0.1:{public_port}/ "
          f"(IPO refresh {'on' if refresher else 'off'}, long-term paper trader {'on' if paper else 'off'}, "
          f"live paper day {'on' if live_paper else 'off'}, news watch {'on' if news_watch else 'off'}).",
          flush=True)
    if refresher:
        refresher()
        threading.Thread(target=keep_ipos_fresh, args=(refresher, refresh_minutes()), daemon=True).start()
    if paper:
        paper()
        started = datetime.now(INDIA)
        threading.Thread(target=keep_paper_trading, kwargs={
            "run": paper, "last_day": started.date() if paper_due(started, None) else None}, daemon=True).start()
    if news_watch:                       # headlines all day and night: no AI, no cost, nothing decided by it
        places = live.Places()
        threading.Thread(target=watch_news.keep_collecting, daemon=True, kwargs={
            "collect": lambda now: news_check.collect_only(places, now),
            "state_file": ROOT / "data" / "news_live" / watch_news.STATE_NAME, "feed_count": len(FEEDS)}).start()
    if live_paper:
        threading.Thread(target=keep_live_paper_trading, kwargs={"run": run_live_paper_day}, daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        print("Dashboard stopped.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
