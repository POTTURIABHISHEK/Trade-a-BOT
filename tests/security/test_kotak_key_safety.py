"""Checks that the Kotak downloader cannot leak the key or reach anything except price history and the
instrument list. The key is made up and nothing outside this PC is contacted."""
import ast
import sys
from pathlib import Path

import pytest

from abhi_trader.sources import kotak_history as kotak
from abhi_trader.sources.market_history import SourceError

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import download_kotak_sample as tool  # noqa: E402

FAKE = "made-up-key-for-tests"
KEY = kotak.ConsumerKey(FAKE)
URL = kotak.HISTORY_ADDRESS + "?x=1"


@pytest.fixture(autouse=True)
def record_in_a_temporary_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(tool, "RUN_RECORD", tmp_path / "record.txt")


def test_the_run_record_never_holds_the_key(monkeypatch):
    monkeypatch.setattr(tool.shared, "load_plan", lambda path: {})
    monkeypatch.setattr(tool.shared, "load_nse", lambda folder, plan: {})
    monkeypatch.setattr(tool.shared, "can_type_hidden", lambda: True)
    monkeypatch.setattr("builtins.input", lambda *a: "YES")
    monkeypatch.setattr(tool.getpass, "getpass", lambda *a: FAKE)

    def fails(*args, **kwargs):
        raise SourceError(f"reply mentioned {FAKE}")
    monkeypatch.setattr(tool, "download", fails)
    assert tool.main(["--download"]) == 1
    saved = tool.RUN_RECORD.read_text(encoding="utf-8")
    assert "a key was entered" in saved and "STOPPED: reply mentioned ***" in saved and FAKE not in saved

    def crashes(*args, **kwargs):
        raise ValueError(f"details {FAKE}")
    monkeypatch.setattr(tool, "download", crashes)
    with pytest.raises(ValueError):
        tool.main(["--download"])
    saved = tool.RUN_RECORD.read_text(encoding="utf-8")
    assert "ended unexpectedly: ValueError" in saved and FAKE not in saved


def test_printing_the_key_object_shows_nothing():
    assert FAKE not in repr(KEY) and FAKE not in str(KEY)


@pytest.mark.parametrize("url", [
    "https://mis.kotaksecurities.com/quick/order/rule/ms/place",
    "https://mis.kotaksecurities.com/login/1.0/tradeApiLogin",
    "https://mis.kotaksecurities.com/quick/user/positions",
    kotak.HISTORY_ADDRESS + "/../../quick/order?x=1",
    kotak.HISTORY_ADDRESS.replace(".com", ".com.evil.example") + "?x=1",
    kotak.HISTORY_ADDRESS.replace("https", "http") + "?x=1",
    "https://lapi.kotaksecurities.com/wso2-scripmaster/v1/prod/d/nse_cm.csv",
])
def test_the_key_goes_only_to_history_and_the_file_list(url):
    sent = []
    with pytest.raises(SourceError, match="refused"):
        kotak.request_with_key(KEY, url, send=lambda *a: sent.append(a))
    assert sent == []


@pytest.mark.parametrize("url", ["https://evil.example/nse_cm.csv",
                                 "https://lapi.kotaksecurities.com.evil.example/wso2-scripmaster/a/nse_cm.csv",
                                 "https://lapi.kotaksecurities.com/wso2-scripmaster/../x/nse_cm.csv"])
def test_the_public_file_is_taken_only_from_kotak(url):
    with pytest.raises(SourceError, match="refused"):
        kotak.download_instrument_file(url, send=lambda *a: pytest.fail("must not send"))


@pytest.mark.parametrize("status", [200, 400, 401, 403, 429, 500])
def test_errors_never_contain_the_key_even_if_the_reply_echoes_it(status):
    with pytest.raises(SourceError) as caught:
        kotak.request_with_key(KEY, URL, send=lambda *a: (status, f"echo {FAKE}".encode()), wait=lambda s: None)
    assert FAKE not in str(caught.value)


def test_a_connection_error_message_cannot_carry_the_key():
    def broken(url, headers, timeout):
        raise RuntimeError(f"headers were {headers}")
    with pytest.raises(SourceError) as caught:
        kotak.request_with_key(KEY, URL, send=broken, wait=lambda s: None)
    assert FAKE not in str(caught.value) and caught.value.__cause__ is None


@pytest.mark.parametrize("body", [b'{"status":"ERROR","fault":{"code":400,"message":"Invalid interval value"}}',
                                  b'{"Error":"x"}', b"<html>"])
def test_an_error_inside_a_normal_reply_stops(body):
    with pytest.raises(SourceError):
        kotak.request_with_key(KEY, URL, send=lambda *a: (200, body))


def test_a_refused_key_stops_at_once():
    calls = []
    with pytest.raises(kotak.TokenRejected):
        kotak.request_with_key(KEY, URL, send=lambda *a: (calls.append(1), (401, b""))[1], wait=lambda s: None)
    assert len(calls) == 1


def test_the_kotak_software_package_and_sending_data_are_not_used():
    for name in ("src/abhi_trader/sources/kotak_history.py", "tools/download_kotak_sample.py"):
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
        imported = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        imported |= {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        assert not [m for m in imported if m.split(".")[0] in ("neo_api_client", "requests", "httpx", "socket")]


def _ready(monkeypatch, hidden, answer):
    monkeypatch.setattr(tool.shared, "load_plan", lambda path: {})
    monkeypatch.setattr(tool.shared, "load_nse", lambda folder, plan: {})
    monkeypatch.setattr(tool.shared, "can_type_hidden", lambda: hidden)
    monkeypatch.setattr("builtins.input", lambda *a: answer)
    monkeypatch.setattr(tool.getpass, "getpass", lambda *a: pytest.fail("must not ask for the key"))
    monkeypatch.setattr(tool, "download", lambda *a, **k: pytest.fail("must not download"))


def test_no_key_is_asked_for_without_a_real_keyboard(monkeypatch, capsys):
    _ready(monkeypatch, False, "YES")
    assert tool.main(["--download"]) == 1 and "your own PowerShell window" in capsys.readouterr().out


@pytest.mark.parametrize("answer", ["", "y", "no", "yes please", "a-pasted-key"])
def test_without_a_yes_to_the_permission_note_nothing_happens(monkeypatch, capsys, answer):
    _ready(monkeypatch, True, answer)
    assert tool.main(["--download"]) == 0
    shown = capsys.readouterr().out
    assert "permanent copies" in shown and "Nothing was connected" in shown
