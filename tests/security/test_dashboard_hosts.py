"""Checks which names the dashboard answers to: only this PC by default, plus the extra private names the AWS server
is told about (Tailscale). Uses a made-up password and temporary folders."""
import http.client
import json
import threading

import pytest

from abhi_trader.dashboard.controls import Controls
from abhi_trader.dashboard.login import Logins
from abhi_trader.dashboard.web_app import Dashboard, clean_hosts

WORD = "made-up-test-password"
TAILSCALE = "abhi-trader.tail1234.ts.net"


def start(tmp_path, allowed_hosts=()):
    (tmp_path / "screens").mkdir(exist_ok=True)
    (tmp_path / "screens" / "index.html").write_text("<p>screens</p>", encoding="utf-8")
    (tmp_path / ".env").write_text(f"DASHBOARD_PASSWORD={WORD}\n", encoding="utf-8")
    (tmp_path / "runtime").mkdir(exist_ok=True)
    server = Dashboard(0, tmp_path / "screens", Controls(tmp_path, tmp_path / "runtime"), Logins(tmp_path / ".env"),
                       public_port=8891, allowed_hosts=allowed_hosts)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def ask(server, method, path, host, origin=None, body=None):
    connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
    headers = {"Host": host}
    if method == "POST":
        headers["Content-Type"] = "application/json"
    if origin:
        headers["Origin"] = origin
    connection.request(method, path, body=json.dumps(body) if body is not None else None, headers=headers)
    reply = connection.getresponse()
    result = reply.status, reply.read()
    connection.close()
    return result


@pytest.fixture
def plain(tmp_path):
    server = start(tmp_path)
    yield server
    server.shutdown()
    server.server_close()


@pytest.fixture
def private(tmp_path):
    server = start(tmp_path, [TAILSCALE, " "])
    yield server
    server.shutdown()
    server.server_close()


def test_default_answers_this_pc_only(plain):
    assert ask(plain, "GET", "/api/session", "127.0.0.1:8891")[0] == 200
    assert ask(plain, "GET", "/api/session", "localhost:8891")[0] == 200
    for host in (TAILSCALE, "16.4.75.254:8891", "evil.example:8891", "127.0.0.1:9999"):
        assert ask(plain, "GET", "/api/session", host)[0] == 403


def test_the_named_private_host_is_answered(private):
    assert ask(private, "GET", "/api/session", TAILSCALE)[0] == 200
    assert ask(private, "GET", "/api/session", TAILSCALE.upper())[0] == 200     # host names are not case-sensitive
    assert ask(private, "GET", "/api/session", "127.0.0.1:8891")[0] == 200       # the SSH tunnel still works


def test_other_names_are_still_refused(private):
    for host in ("other.tail1234.ts.net", "evil." + TAILSCALE, TAILSCALE + ":8891", "16.4.75.254:8891", ""):
        assert ask(private, "GET", "/api/session", host)[0] == 403


def test_login_from_the_private_host_needs_its_own_origin(private):
    ok = ask(private, "POST", "/api/login", TAILSCALE, f"https://{TAILSCALE}", {"password": WORD})
    assert ok[0] == 200 and json.loads(ok[1])["loggedIn"] is True
    plain_http = ask(private, "POST", "/api/login", TAILSCALE, f"http://{TAILSCALE}", {"password": WORD})
    assert plain_http[0] == 200
    for origin in ("https://evil.example", f"https://evil.{TAILSCALE}", "http://16.4.75.254:8891", "null"):
        assert ask(private, "POST", "/api/login", TAILSCALE, origin, {"password": WORD})[0] == 403
    assert ask(private, "POST", "/api/login", TAILSCALE, None, {"password": "wrong"})[0] == 401


def test_a_wrong_password_is_refused_from_the_private_host(private):
    assert ask(private, "POST", "/api/login", TAILSCALE, f"https://{TAILSCALE}", {"password": "nope"})[0] == 401


@pytest.mark.parametrize("bad", ["*", "*.ts.net", "a b", "http://x.ts.net", "x.ts.net/path", ".ts.net", "x_y.ts.net",
                                 "x.ts.net:", "-x.ts.net"])
def test_a_wrong_host_name_stops_the_start(bad):
    with pytest.raises(ValueError):
        clean_hosts([bad])


def test_blank_and_good_names_are_accepted():
    assert clean_hosts(["", " ", "A.Tail1.ts.net", "100.64.1.2:8891"]) == frozenset({"a.tail1.ts.net", "100.64.1.2:8891"})
