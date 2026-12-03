"""Live paper day (tools/live_paper_day.py): a whole day with made-up NSE files and Kotak replies; no network."""
import csv
import io
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src"), str(ROOT / "research_fno")]

import live_day_check as live                                                 # noqa: E402
import live_paper_day as lpd                                                  # noqa: E402
import situation_check as sc                                                  # noqa: E402
from abhi_trader.sources import kotak_history as kotak                       # noqa: E402
from abhi_trader.sources.market_history import SourceError                   # noqa: E402

KEY = "made-up-key-123"
PREVIOUS = 20079.0                                    # fixture close of 30 Nov


@pytest.fixture
def places(tmp_path):
    p = live.Places(tmp_path)
    p.nifty.parent.mkdir(parents=True)
    days, day = [], date(2026, 11, 30)
    while len(days) < 80:
        if day.weekday() < 5:
            days.append(day)
        day -= timedelta(days=1)
    for path, value in ((p.nifty, lambda i: 20000 + i), (p.vix, lambda i: 15.0)):
        with open(path, "w", newline="") as handle:
            w = csv.writer(handle)
            w.writerow(["datetime", "open", "high", "low", "close", "volume"])
            for i, d in enumerate(days[::-1]):
                v = value(i)
                w.writerow([d.isoformat(), v, v, v, v, 0])
    return p


def fo_file():
    """A made-up Kotak F&O contract file (expiry in seconds from 1980, strike x 100)."""
    lines, by_id, n = ["pSymbol,pInstType,pSymbolName,pTrdSymbol,pOptionType,lExpiryDate ,dStrikePrice;"], {}, 1000
    for expiry in (date(2026, 12, 1), date(2026, 12, 8)):
        secs = int((datetime(expiry.year, expiry.month, expiry.day, 10, 0, tzinfo=timezone.utc)
                    - datetime(1980, 1, 1, tzinfo=timezone.utc)).total_seconds())
        for strike in range(17000, 23050, 50):
            for t in ("PE", "CE"):
                n += 1
                lines.append(f"{n},OPTIDX,NIFTY,NIFTYX{strike}{t},{t},{secs},{strike * 100}")
                by_id[str(n)] = (expiry.isoformat(), float(strike), t)
    lines.append("9,FUTIDX,NIFTY,NIFTYFUT,XX,0,0")
    return "\n".join(lines).encode(), by_id


FO, BY_ID = fo_file()
NEWS = (b"<rss><channel><item><title>Nifty falls</title></item><item><title>Infosys shares surge</title></item>"
        b"<item><title>Infosys jumps 4%</title></item></channel></rss>")
CM = b"pSymbol,pTrdSymbol\n1594,INFY-EQ\n2885,RELIANCE-EQ\n"


class Day:
    """A made-up market: NIFTY moves `move` percent, options priced by distance."""

    def __init__(self, move, start=datetime(2026, 12, 1, 9, 50, tzinfo=live.INDIA)):
        self.now, self.move, self.urls = start, move, []

    def clock(self):
        return self.now

    def sleep(self, seconds):
        self.now += timedelta(seconds=seconds)

    def nifty(self):
        return PREVIOUS * (1 + self.move / 100)

    def nse(self, url, headers, timeout):
        assert "Authorization" not in headers and "nseindia" not in url     # no key; nothing from NSE
        if not (url.startswith("https://lapi.kotaksecurities.com/") and "2026-12-01" in url):
            return 404, b""
        return (200, CM) if url.endswith("nse_cm.csv") else (200, FO)

    def kotak(self, url, headers, timeout):
        assert headers["Authorization"] == KEY and url.startswith(lpd.fno.QUOTES_ADDRESS)
        self.urls.append(url)
        if "Nifty%2050" in url:
            n = self.nifty()
            return 200, json.dumps([{"ltp": f"{n:.2f}", "ohlc": {"open": PREVIOUS, "high": max(n, PREVIOUS) + 5,
                                                                "low": min(n, PREVIOUS) - 5, "close": PREVIOUS}}]).encode()
        if "INDIA%20VIX" in url:
            return 200, json.dumps([{"ltp": "14.00"}]).encode()
        if "nse_cm|" in url:
            return 200, json.dumps([{"ltp": "1500.00"}]).encode()
        number = url.split("nse_fo|")[1].split("/")[0]
        _, strike, side = BY_ID[number]
        away = abs(strike - self.nifty()) / self.nifty()
        mid = max(0.5, 120 * (1 - away * 25))
        depth = {"buy": [{"price": mid - 0.5, "quantity": 650}], "sell": [{"price": mid + 0.5, "quantity": 650}]}
        return 200, json.dumps([{"ltp": f"{mid:.2f}", "depth": depth}]).encode()


def run(places, day):
    said = []
    out = lpd.run_day(kotak.ConsumerKey(KEY), places, send=day.kotak, nse_send=day.nse, clock=day.clock,
                      sleep=day.sleep, say=said.append,
                      news_send=lambda url: (200, NEWS))
    return out, "\n".join(said)


def test_kotak_contract_file_is_read():
    found, expiries = lpd.read_kotak_fo(FO, date(2026, 12, 1))
    assert expiries == [date(2026, 12, 1), date(2026, 12, 8)]
    assert found[(date(2026, 12, 8), 20000.0, "PE")] in BY_ID and len(found) == len(BY_ID)
    with pytest.raises(SourceError):
        lpd.read_kotak_fo(b"something else\n1,2\n", date(2026, 12, 1))


def test_quote_reply_is_read_with_and_without_depth():
    q = lpd.read_quote(json.dumps([{"ltp": "25.5", "depth": {"buy": [{"price": 25, "quantity": 75}],
                                                            "sell": [{"price": 26, "quantity": 150}]}}]).encode())
    assert (q["ltp"], q["bid"], q["ask"]) == (25.5, 25.0, 26.0)
    assert lpd.read_quote(json.dumps({"data": [{"ltp": 20079.4}]}).encode())["bid"] is None
    empty = {"buy": [{"price": 0, "quantity": 0}], "sell": [{"price": 0, "quantity": 0}]}   # as Kotak sends for NIFTY
    assert lpd.read_quote(json.dumps([{"ltp": "25966.05", "depth": empty}]).encode())["bid"] is None
    with pytest.raises(SourceError):
        lpd.read_quote(b'{"status": "error"}')


AFTER_UP = ("nifty_expiry_day_after_up_put_spread_4_5pct_400", "2026-12-15")


def test_bearish_expiry_day_runs_by_itself(places):
    day = Day(-1.2)
    out, text = run(places, day)
    assert out["call"] == "bearish"
    # round 30b: an expiry day after an UP day (30 Nov rose) -> the expiry-day put spread, on the expiry after next
    assert [(r["card"], r["expiry"]) for r in out["saved"]] == [AFTER_UP]
    assert [w["card"] for w in out["watch"]] == ["nifty_bear_call_spread_2pct_500"]
    w = out["watch"][0]
    assert w["expiry"] == "2026-12-08" and w["price_source"] == "typed real"         # next expiry, real bid / ask
    assert "DATA FLOW OK" in text and "expiry day" in text and "STAND ASIDE" in text
    assert "NEWS VIEW (shown and recorded only" in text
    assert "NEWS -> STOCK CHECK" in text and "INFY" in text
    cands = live.read_rows(lpd.news_stocks.file(places))
    assert [(c["symbol"], c["decision"], c["price_found"], c["price_close"]) for c in cands] == [
        ("INFY", "WATCH", "1500.0", "1500.0")]
    quotes = live.read_rows(lpd.quotes_file(places))
    assert any(r["what"].startswith("situation") and r["spread"] == "1.0" for r in quotes)
    assert any(r["what"].startswith("close") for r in quotes)
    assert day.now >= datetime(2026, 12, 1, 15, 46, tzinfo=live.INDIA)


def test_bullish_expiry_day_saves_nothing(places):
    out, text = run(places, Day(+1.2))
    assert out["call"] == "bullish" and out["watch"] == []
    assert [(r["card"], r["expiry"]) for r in out["saved"]] == [AFTER_UP]   # the only card that enters on expiry day
    assert "market.today_is_expiry == True" in text                       # every other card is blocked


def test_a_missing_day_must_be_typed_nothing_from_nse(places):
    with open(places.nifty, newline="") as h:
        rows = list(csv.reader(h))
    with open(places.nifty, "w", newline="") as h:                 # drop 30 Nov from the saved file
        csv.writer(h).writerows(rows[:-1])
    with pytest.raises(SourceError, match="Type 2026-11-30 with option 1"):
        run(places, Day(+0.1))


def test_today_is_saved_from_kotak_after_the_close(places):
    day = Day(-1.2)
    run(places, day)
    last = live.history(places)[-1]
    assert last["day"] == "2026-12-01" and last["close"] == pytest.approx(PREVIOUS * 0.988, abs=0.01)
    assert last["open"] == PREVIOUS and last["vix"] == 14.0


def test_data_flow_failure_stops_the_day(places):
    day = Day(-1.2)
    day.kotak = lambda url, headers, timeout: (500, b"down")
    with pytest.raises(SourceError, match="DATA FLOW FAILED"):
        run(places, day)


def test_the_key_goes_only_to_kotak_quotes(places):
    day = Day(-1.2)
    run(places, day)
    assert day.urls and all(u.startswith(lpd.fno.QUOTES_ADDRESS) for u in day.urls)
    assert KEY not in lpd.quotes_file(places).read_text(encoding="utf-8")


def test_index_move_uses_the_quote_previous_close():
    body = json.dumps([{"ltp": "101.0", "ohlc": {"open": "100", "high": "102", "low": "99", "close": "100.0"}}]).encode()
    assert lpd.read_previous_close(body) == 100.0
    assert lpd.index_move({"ltp": 101.0, "prev_close": 100.0}) == pytest.approx(1.0)
    assert lpd.index_move(None) is None and lpd.index_move({"ltp": 101.0, "prev_close": None}) is None
    assert lpd.read_previous_close(json.dumps({"ltp": 5}).encode()) is None


def test_auto_mode_reads_kotak_key_from_env_without_prompts(tmp_path, places, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text('KOTAK_CONSUMER_KEY="secret-key-xyz"\n', encoding="utf-8")
    monkeypatch.setattr(lpd, "ROOT", tmp_path)
    monkeypatch.setattr(lpd.live, "Places", lambda: places)
    called = {}

    def fake_run(key, p, say, ask=None):
        called["secret"] = key.header()
        called["ask"] = ask

    monkeypatch.setattr(lpd, "run_day", fake_run)
    monkeypatch.setattr(lpd.shared, "can_type_hidden", lambda: pytest.fail("must not require tty"))
    assert lpd.main(["--auto"]) == 0
    assert called == {"secret": "secret-key-xyz", "ask": None}


def test_auto_mode_stops_cleanly_when_key_missing(tmp_path, places, monkeypatch):
    (tmp_path / ".env").write_text("KOTAK_CONSUMER_KEY=\n", encoding="utf-8")
    monkeypatch.setattr(lpd, "ROOT", tmp_path)
    monkeypatch.setattr(lpd.live, "Places", lambda: places)
    monkeypatch.delenv("KOTAK_CONSUMER_KEY", raising=False)
    assert lpd.main(["--auto"]) == 1


def test_serve_schedules_live_paper_day_on_weekday_mornings():
    sys.path.insert(0, str(ROOT / "deploy" / "aws"))
    import serve  # noqa: E402

    clock, runs = [datetime(2026, 12, 4, 9, 10, tzinfo=serve.INDIA)], []  # Friday 09:10 IST
    serve.keep_live_paper_trading(
        lambda: runs.append(clock[0].strftime("%a %H:%M")),
        now=lambda: clock[0],
        sleep=lambda s: clock.__setitem__(0, clock[0] + timedelta(seconds=s)),
        rounds=60 * 24 * 4,
    )
    assert runs == ["Fri 09:15", "Mon 09:15"]
