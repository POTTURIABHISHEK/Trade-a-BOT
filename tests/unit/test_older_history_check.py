"""Checks the older-history check with made-up replies. Nothing is connected."""
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / name) for name in ("src", "tools")]

import check_kotak_older_history as older                                    # noqa: E402
from abhi_trader.sources.market_history import SourceError                   # noqa: E402


class Key:
    def hide_in(self, text):
        return text.replace("SECRET", "<hidden>")


def pretend(monkeypatch, have_from: date):
    """Kotak that has data only from `have_from`."""
    monkeypatch.setattr(older.kotak, "history_url", lambda number, minutes, start, end: start)
    monkeypatch.setattr(older.kotak, "request_with_key", lambda key, url, **_: url)

    def read(start):
        if start < have_from:
            raise SourceError("no data SECRET | here")
        at = datetime.combine(start + timedelta(days=1), datetime.min.time())
        return SimpleNamespace(rows=[SimpleNamespace(time=at)], unreadable=[])

    monkeypatch.setattr(older.kotak, "read_reply", read)
    return older.ask_all({"AAA": "1"}, 1, Key(), wait=lambda s: None, say=lambda t: None)


def test_older_data_is_reported_and_the_key_never_appears(monkeypatch):
    found = pretend(monkeypatch, date(2020, 1, 1))
    page = older.build_report(found, datetime(2026, 12, 1, 10, 0))
    assert "Some older data came back" in page and "2020-01-01" in page
    assert "SECRET" not in page and "<hidden>" in page


def test_no_older_data_is_said_plainly(monkeypatch):
    page = older.build_report(pretend(monkeypatch, older.CONTROL), datetime(2026, 12, 1, 10, 0))
    assert "No data came back for the dates before 2022" in page


def test_a_failed_control_proves_nothing(monkeypatch):
    page = older.build_report(pretend(monkeypatch, date(2023, 1, 1)), datetime(2026, 12, 1, 10, 0))
    assert "Not proven" in page


def test_without_check_nothing_is_connected(monkeypatch, capsys):
    def forbidden(*args, **kwargs):
        raise AssertionError("must not connect")

    monkeypatch.setattr(older.kotak, "request_with_key", forbidden)
    assert older.main([]) == 0
    assert "Nothing was connected" in capsys.readouterr().out
