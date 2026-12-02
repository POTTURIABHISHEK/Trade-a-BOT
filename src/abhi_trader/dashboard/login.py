"""
login.py

WHAT IT DOES : Checks the dashboard password and remembers who is logged in.
WHY NEEDED   : Only you may get in.
CHANGE IT    : when you want to change login rules. To change the password, edit the .env file.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : PARTLY BUILT (stage 8): password login for this PC only. NOT built: the authenticator code and
               HTTPS. Both are required before the screens go online.

The password is read from the .env file at each login, so it is never in the code or the browser files.
With no password set, nobody gets in. Logins are kept in memory only: closing the tool logs you out.
"""
import hashlib
import hmac
import secrets
import threading
import time
from pathlib import Path

PASSWORD_NAME = "DASHBOARD_PASSWORD"
WRONG_TRIES_ALLOWED = 5
LOCK_SECONDS = 60
SESSION_SECONDS = 8 * 60 * 60


def read_password(env_file: Path) -> str | None:
    """None means no usable password, so every login is refused."""
    try:
        lines = Path(env_file).read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError):
        return None
    for line in lines:
        name, found, value = line.partition("=")
        if found and name.strip() == PASSWORD_NAME:
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            return value or None
    return None


def _digest(text: str) -> bytes:
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).digest()


class LoginRefused(Exception):
    pass


class Logins:
    def __init__(self, env_file: Path, now=time.monotonic):
        self.env_file, self.now = Path(env_file), now
        self.sessions = {}                  # digest of the session code -> when it ends
        self.wrong, self.locked_until = 0, 0.0
        self.lock = threading.Lock()

    def log_in(self, password: str) -> str:
        """Returns a new session code, or raises LoginRefused with words safe to show."""
        with self.lock:
            wait = self.locked_until - self.now()
            if wait > 0:
                raise LoginRefused(f"Too many wrong tries. Wait {int(wait) + 1} seconds.")
            expected = read_password(self.env_file)
            if expected is None:
                raise LoginRefused("No password is set. Add DASHBOARD_PASSWORD to the .env file.")
            if not hmac.compare_digest(_digest(password), _digest(expected)):
                self.wrong += 1
                if self.wrong >= WRONG_TRIES_ALLOWED:
                    self.wrong, self.locked_until = 0, self.now() + LOCK_SECONDS
                    raise LoginRefused(f"Too many wrong tries. Wait {LOCK_SECONDS} seconds.")
                raise LoginRefused("Wrong password.")
            self.wrong = 0
            code = secrets.token_urlsafe(32)
            self.sessions[_digest(code)] = self.now() + SESSION_SECONDS
            return code

    def is_logged_in(self, code: str | None) -> bool:
        if not code:
            return False
        with self.lock:
            ends = self.sessions.get(_digest(code))
            if ends is None or self.now() >= ends:
                self.sessions.pop(_digest(code), None)
                return False
            return True

    def log_out(self, code: str | None) -> None:
        if code:
            with self.lock:
                self.sessions.pop(_digest(code), None)
