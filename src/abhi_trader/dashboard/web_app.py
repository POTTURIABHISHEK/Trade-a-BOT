"""
web_app.py

WHAT IT DOES : Serves the screens to this PC and answers their requests: log in, status, Stop and resume, the
               saved long-term facts and paper trading and the saved IPO ratings (read only). Starts the
               long-term PAPER trading run on request (it never sends an order).
WHY NEEDED   : The password must be checked by Python, not by the browser.
CHANGE IT    : when you want to add a request the screens can make.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : PARTLY BUILT (stage 8): answers this PC only, over plain HTTP. NOT built: HTTPS and
               authenticator login. Do not open it to a network or put it online.

The screen files themselves are served without login because the login page is part of them. They hold
only made-up examples. Everything real needs a login.
"""
import json
import re
import sys
from http import HTTPStatus
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

from ..risk.capital_plan import CapitalError
from .controls import Controls
from .login import SESSION_SECONDS, LoginRefused, Logins

ONLY_THIS_PC = "127.0.0.1"
COOKIE = "abhi_ai_session"
MOST_BODY_BYTES = 4096
MOST_CAPITAL_BYTES = 32768                  # a money plan with up to 20 buckets
SYMBOL = re.compile(r"[A-Z0-9&_-]{1,30}")
NOT_BUILT = "Long-term facts are not built yet. Double-click Build Long Term Facts, then try again."
NO_PAPER = ("Long-term paper trading has not run yet. Press Run paper trading now (it also runs by itself every "
            "weekday evening).")
NO_IPO_RATINGS = "No IPO ratings yet. Fill a scorecard (IPO Analysis, choice 3), then open the dashboard again."
FILE_TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
              ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml",
              ".woff2": "font/woff2"}
SAFETY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
                               "object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}


class Dashboard(ThreadingHTTPServer):
    allow_reuse_address = False        # on Windows, reuse would let two programs share one port
    daemon_threads = True

    def __init__(self, port: int, screens: Path, controls: Controls, logins: Logins, long_term: Path | None = None,
                 ipo: Path | None = None, ipo_refresh=None, paper_run=None, bind: str = ONLY_THIS_PC, public_port: int | None = None,
                 capital=None):
        # bind / public_port: only for the Docker dashboard (docker/serve_dashboard.py), whose port Docker publishes
        # on 127.0.0.1 of this PC only. Everywhere else the server listens on this PC only, as before.
        super().__init__((bind, port), Requests)
        self.public_port = public_port
        self.screens, self.controls, self.logins = Path(screens).resolve(), controls, logins
        self.long_term = Path(long_term).resolve() if long_term else None     # made by long_term/build_long_term_facts.py
        self.ipo = Path(ipo).resolve() if ipo else None                       # made by ipo_analysis/ipo_scorecard.py
        self.ipo_refresh = ipo_refresh         # starts ipo_analysis/refresh_ipos.py: () -> (started, message)
        self.paper_run = paper_run             # starts long_term/paper_auto.py: () -> (started, message)
        self.capital = capital                 # the owner's money plan (risk/capital_plan.py CapitalPlans), or None
        self.started_with = self.code_stamp()

    def code_stamp(self) -> float:
        """Newest change time of the running Python code and the built screens."""
        files = [*Path(__file__).parent.glob("*.py"), self.screens / "index.html", *self.screens.glob("assets/*")]
        return max((f.stat().st_mtime for f in files if f.is_file()), default=0.0)

    def outdated(self) -> bool:
        """True when the code or screens changed after this server started: it must be restarted."""
        try:
            return self.code_stamp() > self.started_with
        except OSError:
            return True

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], ConnectionError):      # a browser that stopped waiting is normal
            super().handle_error(request, client_address)

    def own_names(self) -> set:
        return {f"{name}:{self.public_port or self.server_port}" for name in (ONLY_THIS_PC, "localhost")}


class Requests(BaseHTTPRequestHandler):
    server_version, sys_version = "ABHI", ""
    timeout = 15

    def log_message(self, *args):
        pass                                           # nothing about requests is written down

    def _send(self, status, body: bytes, kind: str, cookie: str | None = None):
        self.send_response(status)
        for name, value in SAFETY_HEADERS.items():
            self.send_header(name, value)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        if cookie is not None:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(body)

    def _reply(self, data: dict, status=HTTPStatus.OK, cookie: str | None = None):
        self._send(status, json.dumps(data).encode("utf-8"), "application/json", cookie)

    def _refuse(self, status, message: str):
        self._reply({"message": message}, status)

    def _session(self) -> str | None:
        try:
            cookies = SimpleCookie(self.headers.get("Cookie", ""))
        except CookieError:
            return None
        return cookies[COOKIE].value if COOKIE in cookies else None

    def _asked_for_this_pc(self) -> bool:
        """Stops another web site from reaching the tool by pointing its own name at this PC."""
        return self.headers.get("Host", "") in self.server.own_names()

    def do_GET(self):
        if not self._asked_for_this_pc():
            return self._refuse(HTTPStatus.FORBIDDEN, "Refused.")
        path = self.path.split("?")[0]
        if path == "/api/session":
            return self._reply({"loggedIn": self.server.logins.is_logged_in(self._session()),
                                "outdated": self.server.outdated()})
        if path == "/api/status":
            if not self.server.logins.is_logged_in(self._session()):
                return self._refuse(HTTPStatus.UNAUTHORIZED, "Log in first.")
            return self._reply(self.server.controls.status())
        if path == "/api/capital":
            if not self.server.logins.is_logged_in(self._session()):
                return self._refuse(HTTPStatus.UNAUTHORIZED, "Log in first.")
            if self.server.capital is None:
                return self._refuse(HTTPStatus.NOT_FOUND, "The money plan is not set up here.")
            try:
                return self._reply(self.server.capital.state())
            except CapitalError as error:
                return self._refuse(HTTPStatus.INTERNAL_SERVER_ERROR, str(error))
        if path.startswith("/api/longterm/"):
            if not self.server.logins.is_logged_in(self._session()):
                return self._refuse(HTTPStatus.UNAUTHORIZED, "Log in first.")
            return self._long_term(path, self.path.partition("?")[2])
        if path.startswith("/api/ipo/"):
            if not self.server.logins.is_logged_in(self._session()):
                return self._refuse(HTTPStatus.UNAUTHORIZED, "Log in first.")
            if path != "/api/ipo/list":
                return self._refuse(HTTPStatus.NOT_FOUND, "Not found.")
            wanted = self.server.ipo / "ratings.json" if self.server.ipo else None
            if wanted is None or not wanted.is_file():
                return self._refuse(HTTPStatus.NOT_FOUND, NO_IPO_RATINGS)
            return self._send(HTTPStatus.OK, wanted.read_bytes(), "application/json")
        self._file(path)

    def _long_term(self, path: str, query: str):
        """Sends a saved facts file as it is. Only names that match a share symbol are looked up."""
        folder = self.server.long_term
        if path == "/api/longterm/paper":                     # one fixed file, made by long_term/paper_long_term.py
            wanted = folder / "paper" / "paper.json" if folder else None
            if wanted is None or not wanted.is_file():
                return self._refuse(HTTPStatus.NOT_FOUND, NO_PAPER)
            return self._send(HTTPStatus.OK, wanted.read_bytes(), "application/json")
        if path == "/api/longterm/paperrun":                  # one fixed file, made by long_term/paper_auto.py
            wanted = folder / "paper" / "run_state.json" if folder else None
            if wanted is None or not wanted.is_file():
                return self._reply({"state": "never", "message": "No automatic run yet.", "at": ""})
            return self._send(HTTPStatus.OK, wanted.read_bytes(), "application/json")
        if path == "/api/longterm/list":
            wanted = folder / "summary.json" if folder else None
        elif path == "/api/longterm/company":
            symbol = parse_qs(query).get("symbol", [""])[0]
            if not SYMBOL.fullmatch(symbol):
                return self._refuse(HTTPStatus.BAD_REQUEST, "That is not a share symbol.")
            wanted = folder / "companies" / f"share_{symbol}.json" if folder else None
        else:
            return self._refuse(HTTPStatus.NOT_FOUND, "Not found.")
        if wanted is None or not (folder / "summary.json").is_file():
            return self._refuse(HTTPStatus.NOT_FOUND, NOT_BUILT)
        if not wanted.resolve().is_relative_to(folder) or not wanted.is_file():
            return self._refuse(HTTPStatus.NOT_FOUND, "No saved facts for that share.")
        self._send(HTTPStatus.OK, wanted.read_bytes(), "application/json")

    def _capital(self, action: str, body: dict):
        """Save, switch, delete or move in the owner's money plan. The plan arrives as one JSON text."""
        capital = self.server.capital
        if capital is None:
            return self._refuse(HTTPStatus.NOT_FOUND, "The money plan is not set up here.")
        reason = body.get("reason", "")[:300]
        try:
            if action == "check":                                   # nothing is saved
                return self._reply(capital.preview(body.get("plan", "")))
            if action == "save":
                state = capital.save(body.get("name", ""), body.get("plan", ""), reason)
            elif action == "switch":
                state = capital.switch(body.get("name", ""), reason)
            elif action == "delete":
                state = capital.delete(body.get("name", ""), reason)
            elif action == "move":
                state = capital.move(body.get("from", ""), body.get("to", ""), body.get("amount", ""), reason)
            else:
                return self._refuse(HTTPStatus.NOT_FOUND, "Not found.")
        except CapitalError as error:
            return self._reply({"message": str(error), "problems": error.problems}, HTTPStatus.BAD_REQUEST)
        except OSError:
            return self._refuse(HTTPStatus.INTERNAL_SERVER_ERROR, "The plan could not be saved. Nothing was changed.")
        self._reply(state)

    def _file(self, path: str):
        wanted = (self.server.screens / ("index.html" if path == "/" else path.lstrip("/"))).resolve()
        if not wanted.is_relative_to(self.server.screens) or wanted.suffix not in FILE_TYPES or not wanted.is_file():
            return self._refuse(HTTPStatus.NOT_FOUND, "Not found.")
        self._send(HTTPStatus.OK, wanted.read_bytes(), FILE_TYPES[wanted.suffix])

    def do_POST(self):
        origin = self.headers.get("Origin")
        if not self._asked_for_this_pc() or (origin is not None
                                             and origin not in {f"http://{n}" for n in self.server.own_names()}):
            return self._refuse(HTTPStatus.FORBIDDEN, "Refused.")
        # a form on another web site cannot send this type without being blocked by the browser
        if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
            return self._refuse(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, "Refused.")
        try:
            length = int(self.headers.get("Content-Length", ""))
            if not 0 <= length <= (MOST_CAPITAL_BYTES if self.path.startswith("/api/capital/") else MOST_BODY_BYTES):
                raise ValueError
            body = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(body, dict) or not all(isinstance(v, str) for v in body.values()):
                raise ValueError
        except (ValueError, RecursionError):
            return self._refuse(HTTPStatus.BAD_REQUEST, "The request could not be read.")

        logins, session = self.server.logins, self._session()
        if self.path == "/api/login":
            try:
                code = logins.log_in(body.get("password", ""))
            except LoginRefused as error:
                return self._refuse(HTTPStatus.UNAUTHORIZED, str(error))
            return self._reply({"loggedIn": True}, cookie=_cookie(code, SESSION_SECONDS))
        if not logins.is_logged_in(session):
            return self._refuse(HTTPStatus.UNAUTHORIZED, "Log in first.")
        if self.path == "/api/logout":
            logins.log_out(session)
            return self._reply({"loggedIn": False}, cookie=_cookie("", 0))
        if self.path.startswith("/api/capital/"):
            return self._capital(self.path.removeprefix("/api/capital/"), body)
        if self.path == "/api/ipo/refresh":
            if self.server.ipo_refresh is None:
                return self._refuse(HTTPStatus.NOT_FOUND, "Live IPO refresh is not set up.")
            started, message = self.server.ipo_refresh()
            return self._reply({"started": started, "message": message})
        if self.path == "/api/longterm/paperrun":
            if self.server.paper_run is None:
                return self._refuse(HTTPStatus.NOT_FOUND, "Paper trading runs are not set up here.")
            started, message = self.server.paper_run()
            return self._reply({"started": started, "message": message})
        try:
            if self.path == "/api/stop":
                return self._reply(self.server.controls.stop(body.get("reason", "")[:200]))
            if self.path == "/api/resume":
                return self._reply(self.server.controls.resume(body.get("reason", "")[:200], body.get("confirm", "")))
        except (PermissionError, ValueError) as error:
            return self._refuse(HTTPStatus.BAD_REQUEST, f"Still stopped: {error}")
        except OSError:
            return self._refuse(HTTPStatus.INTERNAL_SERVER_ERROR,
                                "The Stop switch could not be changed. Treat its state as unknown.")
        self._refuse(HTTPStatus.NOT_FOUND, "Not found.")


def _cookie(value: str, seconds: int) -> str:
    # no "Secure" mark: this is plain HTTP that never leaves the PC. HTTPS must add it.
    return f"{COOKIE}={value}; HttpOnly; SameSite=Strict; Path=/; Max-Age={seconds}"
