"""Checks that the saved IPO ratings can be read only after login, and that no other file can be asked for.
Uses a made-up password and made-up ratings in a temporary folder."""
import json
import threading

import pytest

from abhi_trader.dashboard.controls import Controls
from abhi_trader.dashboard.login import Logins
from abhi_trader.dashboard.web_app import NO_IPO_RATINGS, Dashboard

from test_dashboard_login import WORD, ask, log_in


def start(tmp_path, with_ratings=True):
    (tmp_path / "screens").mkdir()
    (tmp_path / "screens" / "index.html").write_text("<p>screens</p>", encoding="utf-8")
    (tmp_path / ".env").write_text(f"DASHBOARD_PASSWORD={WORD}\n", encoding="utf-8")
    (tmp_path / "runtime").mkdir()
    ipo = tmp_path / "ipo"
    (ipo / "made_up").mkdir(parents=True)
    (ipo / "made_up" / "scorecard.toml").write_text('company = "SECRET-CARD"', encoding="utf-8")
    if with_ratings:
        (ipo / "ratings.json").write_text(json.dumps({"ipos": [{"company": "Made Up Ltd"}]}), encoding="utf-8")
    server = Dashboard(0, tmp_path / "screens", Controls(tmp_path, tmp_path / "runtime"), Logins(tmp_path / ".env"),
                       ipo=ipo)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


@pytest.fixture
def site(tmp_path):
    server = start(tmp_path)
    yield server
    server.shutdown()
    server.server_close()


def test_ratings_need_a_login(site):
    status, body, _ = ask(site, "GET", "/api/ipo/list")
    assert status == 401 and b"Made Up" not in body


def test_ratings_after_login(site):
    _, _, cookie = log_in(site)
    status, body, headers = ask(site, "GET", "/api/ipo/list", cookie=cookie)
    assert status == 200 and json.loads(body)["ipos"][0]["company"] == "Made Up Ltd"
    assert headers["Content-Type"] == "application/json"


@pytest.mark.parametrize("path", ["/api/ipo/made_up/scorecard.toml", "/api/ipo/..%2Fsecret", "/api/ipo/other"])
def test_nothing_else_is_served(site, path):
    _, _, cookie = log_in(site)
    status, body, _ = ask(site, "GET", path, cookie=cookie)
    assert status == 404 and b"SECRET" not in body


def test_no_ratings_say_so(tmp_path):
    server = start(tmp_path, with_ratings=False)
    try:
        _, _, cookie = log_in(server)
        status, body, _ = ask(server, "GET", "/api/ipo/list", cookie=cookie)
        assert status == 404 and json.loads(body)["message"] == NO_IPO_RATINGS
    finally:
        server.shutdown()
        server.server_close()


def test_refresh_needs_a_login_and_runs_the_given_starter(tmp_path):
    calls = []
    server = start(tmp_path)
    server.ipo_refresh = lambda: (calls.append(1) or True, "Refresh started.")
    try:
        assert ask(server, "POST", "/api/ipo/refresh", body={})[0] == 401 and not calls
        _, _, cookie = log_in(server)
        status, body, _ = ask(server, "POST", "/api/ipo/refresh", body={}, cookie=cookie)
        assert status == 200 and json.loads(body)["started"] is True and calls == [1]
    finally:
        server.shutdown()
        server.server_close()
