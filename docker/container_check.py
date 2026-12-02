"""
container_check.py

WHAT IT DOES : Runs inside the Docker check image ("Docker Check.bat") and says, step by step, what passed and WHY
               anything failed:
               1. every Python module of the live paper day imports;
               2. the whole Python test suite (each failing test is named with its first error line);
               3. the paper preflight (offline; sees the real data only if data/ is mounted read-only);
               4. the dashboard server: starts on 127.0.0.1 inside the box with a throwaway password, serves the
                  built screens, refuses a wrong password, accepts the right one, answers a logged-in request.
WHY NEEDED   : The owner wants to know the tool and the server work, and why not, before pushing to git.
CHANGE IT    : when a new live module or dashboard route needs checking.
BUILD STAGE  : 5 (paper) / 8 (dashboard)
STATUS       : BUILT 2 Dec 2026.
RUN          : "Docker Check.bat" (not run on Windows directly)
EXIT CODE    : 0 = all steps passed, 1 = a step failed.
"""
import http.cookiejar
import importlib
import json
import re
import secrets
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools"), str(ROOT / "research_fno")]
LIVE_MODULES = ["live_paper_day", "paper_portfolio", "situation_check", "live_day_check", "in_day_check",
                "option_price_estimate", "paper_preflight", "abhi_trader.dashboard.web_app"]
results = []


def step(name, passed, detail=""):
    results.append((name, passed, detail))
    print(f"\n[{'PASS' if passed else 'FAIL'}] {name}" + (f"\n{detail}" if detail else ""), flush=True)


def check_imports():
    bad = []
    for name in LIVE_MODULES:
        try:
            importlib.import_module(name)
        except Exception as error:                               # report every reason, do not stop at the first
            bad.append(f"  {name}: {type(error).__name__}: {error}")
    step("Live modules import", not bad, "\n".join(bad))


def check_tests():
    print("\nRunning the Python test suite (about 3 minutes)...", flush=True)
    out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-W", "ignore",
                          "-rfE", "--tb=line"], cwd=ROOT, capture_output=True, text=True)
    lines = out.stdout.strip().splitlines()
    summary = lines[-1] if lines else out.stderr.strip()[-300:]
    failed = [line for line in lines if line.startswith(("FAILED", "ERROR"))]
    reasons = [line for line in lines if re.match(r"^(/app|E )", line)][:40]
    detail = "  " + summary + ("\n  Failing:\n  " + "\n  ".join(failed) if failed else "") + \
             ("\n  First error lines:\n  " + "\n  ".join(reasons) if reasons and failed else "")
    step("Python test suite", out.returncode == 0, detail)


def check_preflight():
    out = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "paper_preflight.py")], cwd=ROOT,
                         capture_output=True, text=True)
    mounted = (ROOT / "data" / "daily_prices").exists()
    text = (out.stdout + out.stderr).strip()
    # data/ is mounted READ-ONLY on purpose (the box must not change the real files): those STOP lines are expected
    real_stops = [line for line in text.splitlines()
                  if line.strip().startswith("STOP") and "Read-only file system" not in line]
    note = ("" if mounted else "\n  (data/ not mounted: STOP lines about missing data are expected in this run)") + \
           ("\n  (data/ is mounted read-only on purpose: the write-test STOP is expected here)"
            if mounted and "Read-only file system" in text else "")
    step("Paper preflight" + ("" if mounted else " (without data)"), not real_stops or not mounted, text + note)


def check_dashboard():
    from abhi_trader.dashboard.controls import Controls
    from abhi_trader.dashboard.login import Logins
    from abhi_trader.dashboard.web_app import Dashboard
    problems = []
    password = secrets.token_urlsafe(16)                          # throwaway: never the owner's
    env = Path(tempfile.mkdtemp()) / ".env"
    env.write_text(f"DASHBOARD_PASSWORD={password}\n", encoding="utf-8")
    screens = ROOT / "frontend" / "dist"
    if not (screens / "index.html").is_file():
        step("Dashboard server", False, "  The screens were not built (frontend/dist/index.html missing).")
        return
    try:
        server = Dashboard(0, screens, Controls(ROOT), Logins(env), long_term=ROOT / "data" / "long_term",
                           ipo=ROOT / "data" / "ipo")
    except Exception as error:
        step("Dashboard server", False, f"  Could not start: {type(error).__name__}: {error}")
        return
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def call(path, body=None):
        data = None if body is None else json.dumps(body).encode()
        req = urllib.request.Request(base + path, data=data,
                                     headers={"Content-Type": "application/json"} if data else {})
        try:
            with opener.open(req, timeout=10) as reply:
                return reply.status, reply.read()
        except urllib.error.HTTPError as error:
            return error.code, error.read()
        except OSError as error:
            return None, str(error).encode()

    try:
        status, body = call("/")
        if status != 200 or b"<html" not in body.lower():
            problems.append(f"  GET / gave {status}, not the screens page")
        status, body = call("/api/session")
        if status != 200 or json.loads(body or b"{}").get("loggedIn") is not False:
            problems.append(f"  GET /api/session gave {status} {body[:120]!r}")
        if call("/api/status")[0] != 401:
            problems.append("  /api/status answered without a login")
        if call("/api/login", {"password": "wrong"})[0] != 401:
            problems.append("  a wrong password was not refused")
        status, body = call("/api/login", {"password": password})
        if status != 200:
            problems.append(f"  the right password was refused: {status} {body[:160]!r}")
        status, body = call("/api/status")
        if status != 200:
            problems.append(f"  logged-in /api/status gave {status} {body[:160]!r}")
    finally:
        server.shutdown()
        server.server_close()
    step("Dashboard server (start, screens, login, logged-in request)", not problems, "\n".join(problems))


def main() -> int:
    print("DOCKER CHECK (clean Linux box; no key, no Kotak, no order code)", flush=True)
    check_imports()
    check_tests()
    check_preflight()
    check_dashboard()
    print("\n" + "=" * 70 + "\nSUMMARY")
    for name, passed, _ in results:
        print(f"  {'PASS' if passed else 'FAIL'}  {name}")
    bad = sum(1 for _, passed, _ in results if not passed)
    print("\nALL PASSED: safe to push." if not bad else f"\n{bad} step(s) FAILED: the reasons are above.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
