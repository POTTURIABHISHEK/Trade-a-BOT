"""Checks that the saved long-term facts can be read only after login, only for share symbols, and never a file
outside their folder. Uses a made-up password and made-up facts in a temporary folder."""
import json
import threading

import pytest

from abhi_trader.dashboard.controls import Controls
from abhi_trader.dashboard.login import Logins
from abhi_trader.dashboard.web_app import NO_PAPER, NOT_BUILT, Dashboard

from test_dashboard_login import WORD, ask, log_in


def start(tmp_path, with_facts=True):
    (tmp_path / "screens").mkdir()
    (tmp_path / "screens" / "index.html").write_text("<p>screens</p>", encoding="utf-8")
    (tmp_path / ".env").write_text(f"DASHBOARD_PASSWORD={WORD}\n", encoding="utf-8")
    (tmp_path / "runtime").mkdir()
    facts = tmp_path / "long_term"
    (facts / "companies").mkdir(parents=True)
    if with_facts:
        (facts / "summary.json").write_text(json.dumps({"companies": [{"symbol": "M&M"}]}), encoding="utf-8")
        (facts / "companies" / "share_M&M.json").write_text(json.dumps({"symbol": "M&M"}), encoding="utf-8")
    (tmp_path / "secret.json").write_text('{"secret": true}', encoding="utf-8")
    server = Dashboard(0, tmp_path / "screens", Controls(tmp_path, tmp_path / "runtime"), Logins(tmp_path / ".env"),
                       long_term=facts)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


@pytest.fixture
def site(tmp_path):
    server = start(tmp_path)
    yield server
    server.shutdown()
    server.server_close()


def test_facts_need_a_login(site):
    for path in ("/api/longterm/list", "/api/longterm/company?symbol=M%26M"):
        status, body, _ = ask(site, "GET", path)
        assert status == 401 and b"M&M" not in body


def test_facts_after_login(site):
    _, _, cookie = log_in(site)
    status, body, headers = ask(site, "GET", "/api/longterm/list", cookie=cookie)
    assert status == 200 and json.loads(body)["companies"][0]["symbol"] == "M&M"
    assert headers["Content-Type"] == "application/json" and headers["Cache-Control"] == "no-store"
    status, body, _ = ask(site, "GET", "/api/longterm/company?symbol=M%26M", cookie=cookie)
    assert status == 200 and json.loads(body) == {"symbol": "M&M"}


@pytest.mark.parametrize("symbol", ["", "..%2F..%2Fsecret", "..", "m%26m", "A" * 31, "AAA.json", "AAA%00", "A%20B"])
def test_only_share_symbols_are_looked_up(site, symbol):
    _, _, cookie = log_in(site)
    status, body, _ = ask(site, "GET", f"/api/longterm/company?symbol={symbol}", cookie=cookie)
    assert status in (400, 404) and b"secret" not in body


def test_an_unknown_share_or_request_is_not_found(site):
    _, _, cookie = log_in(site)
    assert ask(site, "GET", "/api/longterm/company?symbol=NOPE", cookie=cookie)[0] == 404
    assert ask(site, "GET", "/api/longterm/other", cookie=cookie)[0] == 404


def test_facts_not_built_say_so(tmp_path):
    server = start(tmp_path, with_facts=False)
    try:
        _, _, cookie = log_in(server)
        status, body, _ = ask(server, "GET", "/api/longterm/list", cookie=cookie)
        assert status == 404 and json.loads(body)["message"] == NOT_BUILT
    finally:
        server.shutdown()
        server.server_close()


def test_paper_needs_login_and_says_when_missing(site):
    assert ask(site, "GET", "/api/longterm/paper")[0] == 401
    _, _, cookie = log_in(site)
    status, body, _ = ask(site, "GET", "/api/longterm/paper", cookie=cookie)
    assert status == 404 and json.loads(body)["message"] == NO_PAPER


def test_paper_after_login(site, tmp_path):
    (tmp_path / "long_term" / "paper").mkdir()
    (tmp_path / "long_term" / "paper" / "paper.json").write_text(json.dumps({"status": "waiting"}), encoding="utf-8")
    _, _, cookie = log_in(site)
    status, body, _ = ask(site, "GET", "/api/longterm/paper", cookie=cookie)
    assert status == 200 and json.loads(body) == {"status": "waiting"}
