"""Checks that the history downloader cannot leak the token or be used for anything but price history.
The token here is made up and nothing outside this PC is contacted."""
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from abhi_trader.sources import upstox_history as upstox
from abhi_trader.sources.market_history import SourceError

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import download_sample as tool  # noqa: E402

FAKE = "made-up-token-for-tests"
URL = upstox.HISTORY_ADDRESS + "x"
TOKEN = upstox.AccessToken(FAKE)


def test_printing_the_token_object_shows_nothing():
    assert FAKE not in repr(TOKEN) and FAKE not in str(TOKEN)


@pytest.mark.parametrize("text", ["", "   ", "two words", "line\nbreak: x", "café"])
def test_a_malformed_token_is_refused(text):
    with pytest.raises(SourceError) as caught:
        upstox.AccessToken(text)
    assert "break" not in str(caught.value)


@pytest.mark.parametrize("url", [
    "https://api.upstox.com/v2/order/place", "https://api.upstox.com.evil.example/v3/historical-candle/x",
    "http://api.upstox.com/v3/historical-candle/x", "https://example.com/",
])
def test_only_the_price_history_address_is_allowed(url):
    sent = []
    with pytest.raises(SourceError, match="refused"):
        upstox.request_history(TOKEN, url, send=lambda *a: sent.append(a))
    assert sent == []


@pytest.mark.parametrize("status", [400, 401, 403, 404, 429, 500])
def test_errors_never_contain_the_token_even_if_the_reply_echoes_it(status):
    with pytest.raises(SourceError) as caught:
        upstox.request_history(TOKEN, URL, send=lambda *a: (status, f"echo {FAKE}".encode()), wait=lambda s: None)
    assert FAKE not in str(caught.value)


def test_a_connection_error_message_cannot_carry_the_token():
    def broken(url, headers, timeout):
        raise RuntimeError(f"headers were {headers}")
    with pytest.raises(SourceError) as caught:
        upstox.request_history(TOKEN, URL, send=broken, wait=lambda s: None)
    assert FAKE not in str(caught.value) and caught.value.__cause__ is None


def test_a_successful_reply_containing_the_token_is_not_kept():
    with pytest.raises(SourceError, match="contains the token"):
        upstox.request_history(TOKEN, URL, send=lambda *a: (200, FAKE.encode()))


def test_a_refused_token_stops_at_once_but_a_busy_server_is_retried():
    calls = []
    with pytest.raises(upstox.TokenRejected):
        upstox.request_history(TOKEN, URL, send=lambda *a: (calls.append(1), (401, b""))[1], wait=lambda s: None)
    assert len(calls) == 1
    replies = iter([(429, b""), (503, b""), (200, b"ok")])
    assert upstox.request_history(TOKEN, URL, send=lambda *a: next(replies), wait=lambda s: None) == b"ok"


def test_a_redirect_is_not_followed():
    visited = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            visited.append(self.path)
            if self.path == "/start":
                self.send_response(302)
                self.send_header("Location", "/elsewhere")
            else:
                self.send_response(200)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        status, _ = upstox.send_over_https(f"http://127.0.0.1:{server.server_port}/start", {"Authorization": TOKEN.header()}, 5)
    finally:
        server.shutdown()
        server.server_close()
    assert status == 302 and visited == ["/start"]


def test_download_refuses_when_the_token_could_not_be_typed_hidden(monkeypatch, capsys):
    monkeypatch.setattr(tool, "load_plan", lambda path: {})
    monkeypatch.setattr(tool, "load_nse", lambda folder, plan: {})
    monkeypatch.setattr(tool, "can_type_hidden", lambda: False)
    monkeypatch.setattr(tool.getpass, "getpass", lambda *a: pytest.fail("must not ask"))
    assert tool.main(["--download"]) == 1 and "your own PowerShell window" in capsys.readouterr().out


@pytest.mark.parametrize("stdin", [subprocess.DEVNULL, subprocess.PIPE])
def test_without_a_real_keyboard_the_tool_never_counts_as_able_to_hide_typing(stdin):
    """Runs a real separate process, because the first version trusted an answer Windows gets wrong."""
    tools = Path(__file__).resolve().parents[2] / "tools"
    code = f"import sys; sys.path.insert(0, {str(tools)!r}); import download_sample as t; print(t.can_type_hidden())"
    result = subprocess.run([sys.executable, "-I", "-c", code], stdin=stdin, capture_output=True, text=True, timeout=60)
    assert result.stdout.strip() == "False", result.stderr
