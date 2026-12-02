"""Checks that nothing real can be read or changed without the password. Uses a made-up password, a
temporary folder and a temporary Stop switch: the real ones are not touched."""
import http.client
import json
import os
import threading
from pathlib import Path

import pytest

from abhi_trader.dashboard.controls import Controls
from abhi_trader.dashboard.login import LOCK_SECONDS, SESSION_SECONDS, Logins, read_password
from abhi_trader.dashboard.web_app import Dashboard

WORD = "made-up-test-password"


class Time:
    value = 1000.0

    def __call__(self):
        return self.value


@pytest.fixture
def site(tmp_path):
    (tmp_path / "screens").mkdir()
    (tmp_path / "screens" / "index.html").write_text("<p>screens</p>", encoding="utf-8")
    (tmp_path / "screens" / "notes.txt").write_text("not a screen file", encoding="utf-8")
    (tmp_path / "secret.js").write_text("outside", encoding="utf-8")
    (tmp_path / ".env").write_text(f"# note\nDASHBOARD_PASSWORD={WORD}\n", encoding="utf-8")
    (tmp_path / "runtime").mkdir()
    clock = Time()
    server = Dashboard(0, tmp_path / "screens", Controls(tmp_path, tmp_path / "runtime"),
                       Logins(tmp_path / ".env", now=clock))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield server, tmp_path, clock
    server.shutdown()
    server.server_close()


def ask(server, method, path, body=None, cookie=None, headers=None, raw=None):
    connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
    sent = {"Host": f"127.0.0.1:{server.server_port}", **({"Cookie": cookie} if cookie else {})}
    if method == "POST":
        sent["Content-Type"] = "application/json"
    sent.update(headers or {})
    data = raw if raw is not None else (json.dumps(body or {}) if method == "POST" else None)
    connection.request(method, path, body=data, headers=sent)
    reply = connection.getresponse()
    result = reply.status, reply.read(), dict(reply.getheaders())
    connection.close()
    return result


def log_in(server, word=WORD):
    status, body, headers = ask(server, "POST", "/api/login", {"password": word})
    return status, json.loads(body), headers.get("Set-Cookie", "").split(";")[0] or None


def test_nothing_real_without_login(site):
    server, root, _ = site
    for method, path in (("GET", "/api/status"), ("POST", "/api/stop"), ("POST", "/api/resume"),
                         ("POST", "/api/logout")):
        assert ask(server, method, path, {"reason": "x"}, cookie="abhi_ai_session=guess")[0] == 401
    assert not (root / "runtime" / "STOP").exists()


def test_login_then_stop_resume_and_logout(site):
    server, root, _ = site
    status, _, cookie = log_in(server)
    assert status == 200 and cookie
    header = ask(server, "POST", "/api/login", {"password": WORD})[2]["Set-Cookie"]
    assert "HttpOnly" in header and "SameSite=Strict" in header
    assert json.loads(ask(server, "GET", "/api/status", cookie=cookie)[1])["stopOn"] is False
    stopped = json.loads(ask(server, "POST", "/api/stop", {"reason": "test"}, cookie)[1])
    assert stopped == {"stopOn": True, "stopReason": "test"} and (root / "runtime" / "STOP").exists()
    for reason, word in (("checked", "resume"), ("checked", ""), ("  ", "RESUME")):
        assert ask(server, "POST", "/api/resume", {"reason": reason, "confirm": word}, cookie)[0] == 400
    assert (root / "runtime" / "STOP").exists()
    assert ask(server, "POST", "/api/resume", {"reason": "checked", "confirm": "RESUME"}, cookie)[0] == 200
    assert not (root / "runtime" / "STOP").exists()
    assert ask(server, "POST", "/api/logout", cookie=cookie)[0] == 200
    assert ask(server, "GET", "/api/status", cookie=cookie)[0] == 401


def test_wrong_tries_lock_the_login_even_for_the_right_password(site):
    server, _, clock = site
    for _ in range(5):
        assert log_in(server, "wrong")[0] == 401
    status, body, cookie = log_in(server)
    assert status == 401 and "Wait" in body["message"] and cookie is None
    clock.value += LOCK_SECONDS + 1
    assert log_in(server)[0] == 200


def test_a_login_ends(site):
    server, _, clock = site
    cookie = log_in(server)[2]
    clock.value += SESSION_SECONDS + 1
    assert ask(server, "GET", "/api/status", cookie=cookie)[0] == 401


@pytest.mark.parametrize("content", [None, "", "DASHBOARD_PASSWORD=\n", "OTHER=x\n", "DASHBOARD_PASSWORD=''\n"])
def test_with_no_password_nobody_gets_in(site, content):
    server, root, _ = site
    (root / ".env").unlink() if content is None else (root / ".env").write_text(content, encoding="utf-8")
    assert read_password(root / ".env") is None
    assert log_in(server, "")[0] == 401


def test_other_web_sites_are_refused(site):
    server, root, _ = site
    cookie = log_in(server)[2]
    assert ask(server, "GET", "/api/status", cookie=cookie, headers={"Host": "evil.example"})[0] == 403
    assert ask(server, "POST", "/api/stop", {}, cookie, {"Origin": "http://evil.example"})[0] == 403
    assert ask(server, "POST", "/api/stop", {}, cookie, {"Content-Type": "text/plain"})[0] == 415
    assert not (root / "runtime" / "STOP").exists()


@pytest.mark.parametrize("raw", ["[1]", "{bad", '{"password": 5}', "x" * 5000])
def test_unreadable_requests_are_refused(site, raw):
    server = site[0]
    assert ask(server, "POST", "/api/login", raw=raw)[0] == 400


def test_only_screen_files_are_served(site):
    server = site[0]
    status, body, headers = ask(server, "GET", "/")
    assert status == 200 and b"screens" in body and "default-src 'self'" in headers["Content-Security-Policy"]
    for path in ("/../.env", "/%2e%2e/.env", "/..%2f.env", "/../secret.js", "//secret.js", "/.env", "/notes.txt"):
        status, body, _ = ask(server, "GET", path)
        assert status == 404 and WORD.encode() not in body


def test_the_server_answers_only_this_pc(site):
    assert site[0].server_address[0] == "127.0.0.1"


def test_unknown_state_is_never_shown_as_fine(tmp_path):
    controls = Controls(tmp_path, tmp_path / "missing")
    assert controls.stop_state()["stopOn"] is True
    assert controls.download() is None and controls.strategy_test() == "not_run"
    (tmp_path / "data" / "test_results").mkdir(parents=True)
    (tmp_path / "data" / "test_results" / "orb_record.jsonl").write_text("{broken", encoding="utf-8")
    assert controls.strategy_test() is None


def _record(root: Path, *entries):
    (root / "data" / "test_results").mkdir(parents=True, exist_ok=True)
    (root / "data" / "test_results" / "orb_record.jsonl").write_text(
        "".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8")


def _rules(root: Path, version: str):
    (root / "config").mkdir(exist_ok=True)
    (root / "config" / "orb_test.toml").write_text(f'version = "{version}"\n', encoding="utf-8")


def test_every_version_tried_is_shown_and_the_current_one_decides(tmp_path):
    controls = Controls(tmp_path, tmp_path / "runtime")
    first = {"period": "first", "version": "v1", "time": "2026-11-30T00:02:07+05:30"}
    _record(tmp_path, {**first, "event": "started"},
            {**first, "event": "finished", "passed": False, "trades": 1889, "profit": -99209.46},
            {"period": "final", "version": "v1", "event": "started", "time": "x"})
    assert controls.strategy_test() == "failed"           # no rules file: the newest version tried
    _rules(tmp_path, "v2")
    tests = controls.strategy_tests()
    assert [(t["version"], t["state"], t["current"]) for t in tests] == [("v1", "failed", False),
                                                                         ("v2", "not_run", True)]
    assert tests[0]["trades"] == 1889 and tests[0]["profit"] == -99209.46
    assert controls.strategy_test() == "not_run"          # a new version is not judged by the old result
    assert controls.status()["strategyTests"] == tests


def test_a_damaged_test_record_is_not_known(tmp_path):
    _record(tmp_path, {"period": "first"})                  # no version and no event
    controls = Controls(tmp_path, tmp_path / "runtime")
    assert controls.strategy_tests() is None and controls.strategy_test() is None


def test_the_screens_learn_when_the_running_tool_is_old(site):
    server, root, _ = site
    assert json.loads(ask(server, "GET", "/api/session")[1])["outdated"] is False
    later = server.started_with + 10
    os.utime(root / "screens" / "index.html", (later, later))
    assert json.loads(ask(server, "GET", "/api/session")[1])["outdated"] is True


def test_the_real_password_is_in_no_other_project_file():
    root = Path(__file__).resolve().parents[2]
    password = read_password(root / ".env")
    if password is None:
        pytest.skip("no .env on this machine")
    skip = {"data", "runtime", "node_modules", "__pycache__", ".pytest_cache"}
    found = [str(p.relative_to(root)) for p in root.rglob("*")
             if p.is_file() and p.name != ".env" and not skip & set(p.relative_to(root).parts)
             and password.encode() in p.read_bytes()]
    assert found == []
