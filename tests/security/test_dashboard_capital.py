"""Checks the money plan routes: login needed, a bad plan refused with the reason, a good plan saved, money moved.
Uses a made-up password and temporary folders; the real plan is not touched."""
import http.client
import json
import threading

import pytest

from abhi_trader.dashboard.controls import Controls
from abhi_trader.dashboard.login import Logins
from abhi_trader.dashboard.web_app import Dashboard
from abhi_trader.risk.capital_plan import CapitalPlans, empty_plan

WORD = "made-up-test-password"


@pytest.fixture
def site(tmp_path):
    (tmp_path / "screens").mkdir()
    (tmp_path / "screens" / "index.html").write_text("<p>screens</p>", encoding="utf-8")
    (tmp_path / ".env").write_text(f"DASHBOARD_PASSWORD={WORD}\n", encoding="utf-8")
    (tmp_path / "runtime").mkdir()
    server = Dashboard(0, tmp_path / "screens", Controls(tmp_path, tmp_path / "runtime"), Logins(tmp_path / ".env"),
                       capital=CapitalPlans(tmp_path / "capital"))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server, tmp_path
    server.shutdown()
    server.server_close()


def ask(server, method, path, body=None, cookie=None, raw=None):
    connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
    headers = {"Host": f"127.0.0.1:{server.server_port}", **({"Cookie": cookie} if cookie else {})}
    if method == "POST":
        headers["Content-Type"] = "application/json"
    connection.request(method, path, body=raw if raw is not None else (json.dumps(body) if body is not None else None),
                       headers=headers)
    reply = connection.getresponse()
    result = reply.status, json.loads(reply.read() or b"{}")
    connection.close()
    return result


def log_in(server):
    connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
    connection.request("POST", "/api/login", body=json.dumps({"password": WORD}),
                       headers={"Host": f"127.0.0.1:{server.server_port}", "Content-Type": "application/json"})
    reply = connection.getresponse()
    reply.read()
    cookie = reply.getheader("Set-Cookie").split(";")[0]
    connection.close()
    return cookie


def plan(**over):
    p = empty_plan()
    p["total"] = 400000
    p["reserve"] = {"mode": "rupees", "value": 40000}
    p["buckets"][0].update(on=True, amount={"mode": "rupees", "value": 150000})
    p["acknowledged"] = {"no_rule:longterm": "paper still running", "concentration:longterm": "my choice"}
    p.update(over)
    return p


def test_nothing_without_login(site):
    server, _ = site
    assert ask(server, "GET", "/api/capital")[0] == 401
    for action in ("check", "save", "switch", "delete", "move"):
        assert ask(server, "POST", f"/api/capital/{action}", {"name": "x"})[0] == 401


def test_a_first_visit_shows_an_empty_plan_that_proposes_nothing(site):
    server, _ = site
    status, data = ask(server, "GET", "/api/capital", cookie=log_in(server))
    assert status == 200 and data["saved"] is False and data["plan"]["total"] == 0
    assert [b["on"] for b in data["plan"]["buckets"]] == [False] * 5


def test_save_then_read_back_and_move_money(site):
    server, root = site
    cookie = log_in(server)
    status, data = ask(server, "POST", "/api/capital/save",
                       {"name": "Normal", "plan": json.dumps(plan()), "reason": "first plan"}, cookie)
    assert status == 200 and data["active"] == "Normal" and data["figures"]["unallocated"] == "210000.00"
    assert (root / "capital" / "plan.json").is_file()
    status, data = ask(server, "POST", "/api/capital/move",
                       {"from": "reserve", "to": "longterm", "amount": "10000", "reason": "more long term"}, cookie)
    assert status == 200 and data["figures"]["buckets"]["longterm"]["amount"] == "160000.00"
    assert data["log"][0]["action"] == "save" and "more long term" in data["log"][0]["reason"]


def test_a_bad_plan_is_refused_with_the_reason_and_nothing_is_saved(site):
    server, root = site
    cookie = log_in(server)
    status, data = ask(server, "POST", "/api/capital/save",
                       {"name": "Normal", "plan": json.dumps(plan(total=1000)), "reason": "x"}, cookie)
    assert status == 400 and "more than the total" in data["message"] and data["problems"]
    assert not (root / "capital" / "plan.json").exists()
    status, data = ask(server, "POST", "/api/capital/save", {"name": "Normal", "plan": "not json", "reason": "x"}, cookie)
    assert status == 400


def test_every_value_must_be_text_and_unknown_actions_are_refused(site):
    server, _ = site
    cookie = log_in(server)
    assert ask(server, "POST", "/api/capital/save", {"name": "Normal", "plan": plan()}, cookie)[0] == 400   # a plan, not its text
    assert ask(server, "POST", "/api/capital/explode", {"name": "x"}, cookie)[0] == 404


def test_the_state_without_a_plan_store_is_not_found(tmp_path):
    (tmp_path / "screens").mkdir()
    (tmp_path / ".env").write_text(f"DASHBOARD_PASSWORD={WORD}\n", encoding="utf-8")
    server = Dashboard(0, tmp_path / "screens", Controls(tmp_path, tmp_path), Logins(tmp_path / ".env"))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        cookie = log_in(server)
        assert ask(server, "GET", "/api/capital", cookie=cookie)[0] == 404
        assert ask(server, "POST", "/api/capital/save", {"name": "x"}, cookie)[0] == 404
    finally:
        server.shutdown()
        server.server_close()


def test_check_answers_without_saving(site):
    server, root = site
    cookie = log_in(server)
    status, data = ask(server, "POST", "/api/capital/check", {"plan": json.dumps(plan(total=1000))}, cookie)
    assert status == 200 and "more than the total" in data["blocks"][0]
    assert not (root / "capital").exists()
