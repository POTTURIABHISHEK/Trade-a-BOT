"""
test_paper_auto.py

WHAT IT DOES : Checks the automatic long-term PAPER trading (docs/TRADING_AUTOMATION_PLAN.md): the run (download,
               then paper step, its state file), the weekday-evening timer, the one-at-a-time runner, the plan for the
               next month-end (due sells, would-buy list, whole shares, Stop switch) and the dashboard route (login).
WHY NEEDED   : The paper trader never ran because it waited for a double-click; a wrong timer or plan would hide it.
CHANGE IT    : when paper_auto.py, paper_long_term.plan or the dashboard timer change.
BUILD STAGE  : 5 (paper)
STATUS       : BUILT. Made-up prices; nothing is downloaded and no order exists anywhere.
"""
import json
import subprocess
import sys
import threading
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "long_term"))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests" / "unit"))
sys.path.insert(0, str(ROOT / "tests" / "security"))
import open_dashboard                                                        # noqa: E402
import paper_auto                                                            # noqa: E402
import paper_long_term as pl                                                 # noqa: E402
from test_long_term_paper import fake_candidates, market                     # noqa: E402


def done(code, out=""):
    return subprocess.CompletedProcess([], code, out, "")


def test_run_downloads_then_trades_and_says_done(tmp_path):
    calls = []

    def call(cmd, **_):
        calls.append(Path(cmd[-1]).name)
        return done(0, "10 new paper rows. Report: x" if cmd[-1].endswith("paper_long_term.py") else "saved")

    state = tmp_path / "run_state.json"
    assert paper_auto.run(state=state, call=call) == 0
    assert calls == ["download_nse_daily.py", "paper_long_term.py"]
    got = json.loads(state.read_text(encoding="utf-8"))
    assert got["state"] == "done" and "10 new paper rows" in got["message"]


def test_a_failed_download_still_trades_on_saved_days(tmp_path):
    call = lambda cmd, **_: done(1, "NSE not reachable") if "download" in cmd[-1] else done(0, "0 new paper rows.")
    state = tmp_path / "run_state.json"
    assert paper_auto.run(state=state, call=call) == 0
    got = json.loads(state.read_text(encoding="utf-8"))
    assert got["state"] == "done" and "Download problem (NSE not reachable)" in got["message"]


def test_a_failed_paper_step_is_reported(tmp_path):
    call = lambda cmd, **_: done(0) if "download" in cmd[-1] else done(1, "Traceback: broken")
    state = tmp_path / "run_state.json"
    assert paper_auto.run(state=state, call=call) == 1
    got = json.loads(state.read_text(encoding="utf-8"))
    assert got["state"] == "failed" and "broken" in got["message"]


def test_paper_runs_on_weekday_evenings_only_once_a_day():
    clock, runs = [datetime(2026, 12, 4, 19, 0)], []                    # Friday 19:00
    open_dashboard.keep_paper_trading(lambda: runs.append(clock[0].strftime("%a %H:%M")), now=lambda: clock[0],
                                      sleep=lambda s: clock.__setitem__(0, clock[0] + timedelta(seconds=s)),
                                      rounds=60 * 24 * 4)                # to Tuesday 19:00
    assert runs == ["Fri 19:15", "Mon 19:15"]


def test_a_start_after_the_evening_time_does_not_run_twice():
    assert open_dashboard.paper_due(datetime(2026, 12, 3, 20, 0), None)
    assert not open_dashboard.paper_due(datetime(2026, 12, 3, 20, 0), date(2026, 12, 3))
    assert not open_dashboard.paper_due(datetime(2026, 12, 5, 20, 0), None)         # Saturday


def test_runner_starts_one_run_at_a_time():
    class Fake:
        def __init__(self, *a, **k):
            self.code = None

        def poll(self):
            return self.code

    started = []
    runner = open_dashboard.PaperRunner(start=lambda *a, **k: started.append(Fake()) or started[-1])
    assert runner()[0] is True and runner()[0] is False and len(started) == 1
    started[0].code = 0
    assert runner()[0] is True and len(started) == 2


def test_next_decision_month_end():
    assert pl.next_decision(None) == date(2026, 11, 30)
    assert pl.next_decision("2026-11-30") == date(2026, 12, 31)
    assert pl.next_decision("2026-12-30") == date(2026, 12, 31)
    assert pl.next_decision("2026-12-31") == date(2027, 1, 31)


def test_whole_shares():
    assert pl.whole_shares(9970, 250) == 39 and pl.whole_shares(9970, 0) == 0


def test_plan_lists_due_sells_and_would_buy(monkeypatch):
    monkeypatch.setattr(pl, "candidates", fake_candidates)
    m = market(n_days=140)                                    # 2 Nov 2026 to mid May 2027
    st = pl.new_state()
    pl.run(st, m)
    held = {s["pos"]["share"] for s in st["slots"] if s["pos"]}
    sm = pl.summary(st, pl.read_rows(Path("no_such_file.csv")), m)
    slots = [s["pos"] for s in st["slots"] if s["pos"]]
    assert [o["shares"] for o in sm["open"]] == [int(p["money_in"] // p["entry"]) for p in slots]
    assert all(o["shares"] > 0 for o in sm["open"])
    plan = pl.plan(st, m)
    assert plan["decisionMonthEnd"] == "2027-05-31"
    assert {d["share"] for d in plan["dueToSell"]} == held and plan["slotsToFill"] == pl.SLOTS
    bought = [w["share"] for w in plan["wouldBuy"]]
    assert len(bought) == pl.SLOTS and len(set(bought)) == pl.SLOTS
    assert all(w["shares"] == int(w["money"] // w["price"]) for w in plan["wouldBuy"])
    assert "not a suggestion" in plan["note"]


def test_plan_buys_nothing_with_stop_on(monkeypatch):
    monkeypatch.setattr(pl, "candidates", fake_candidates)
    m = market(n_days=140)
    st = pl.new_state()
    pl.run(st, m)
    plan = pl.plan(st, m, stopped="owner said stop")
    assert plan["wouldBuy"] == [] and plan["stopped"] == "owner said stop"


# ---------- the dashboard route ----------

@pytest.fixture
def site(tmp_path):
    from abhi_trader.dashboard.controls import Controls
    from abhi_trader.dashboard.login import Logins
    from abhi_trader.dashboard.web_app import Dashboard
    from test_dashboard_login import WORD

    (tmp_path / "screens").mkdir()
    (tmp_path / "screens" / "index.html").write_text("<p>screens</p>", encoding="utf-8")
    (tmp_path / ".env").write_text(f"DASHBOARD_PASSWORD={WORD}\n", encoding="utf-8")
    (tmp_path / "runtime").mkdir()
    (tmp_path / "lt" / "paper").mkdir(parents=True)
    calls = []
    server = Dashboard(0, tmp_path / "screens", Controls(tmp_path, tmp_path / "runtime"), Logins(tmp_path / ".env"),
                       long_term=tmp_path / "lt", paper_run=lambda: (calls.append(1) or True, "Paper trading started."))
    server.calls = calls
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()


def test_paper_run_needs_a_login(site):
    from test_dashboard_login import ask, log_in

    assert ask(site, "POST", "/api/longterm/paperrun", body={})[0] == 401 and not site.calls
    assert ask(site, "GET", "/api/longterm/paperrun")[0] == 401
    _, _, cookie = log_in(site)
    status, body, _ = ask(site, "GET", "/api/longterm/paperrun", cookie=cookie)
    assert status == 200 and json.loads(body)["state"] == "never"
    status, body, _ = ask(site, "POST", "/api/longterm/paperrun", body={}, cookie=cookie)
    assert status == 200 and json.loads(body)["started"] is True and site.calls == [1]
    (site.long_term / "paper" / "run_state.json").write_text(json.dumps({"state": "done", "message": "m", "at": "x"}),
                                                              encoding="utf-8")
    status, body, _ = ask(site, "GET", "/api/longterm/paperrun", cookie=cookie)
    assert json.loads(body)["state"] == "done"
