"""Checks the Kotak F&O data check with made-up replies. It never connects to anything."""
import io
import json
import sys
import zipfile
from datetime import date, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "research_fno"))
import check_kotak_fno_data as fno_check                                   # noqa: E402
from abhi_trader.sources import kotak_history as kotak                     # noqa: E402
from abhi_trader.sources.market_history import SourceError                 # noqa: E402

KEY_TEXT = "made-up-key-for-tests-0000"
TODAY = date(2026, 11, 30)
HEAD = ("FinInstrmTp,FinInstrmId,TckrSymb,XpryDt,StrkPric,OptnTp,OpnPric,HghPric,LwPric,ClsPric,UndrlygPric,"
        "TtlTradgVol,NewBrdLotQty")


def nse_zip(day):
    expiry, later = day + timedelta(days=3), day + timedelta(days=10)
    lines = [HEAD]
    for number, (kind, symbol, option, strike, e) in enumerate(
            [("IDO", "NIFTY", "CE", 20000, expiry), ("IDO", "NIFTY", "CE", 20100, expiry),
             ("IDO", "NIFTY", "CE", 20010, later), ("IDO", "NIFTY", "PE", 20000, expiry),
             ("STO", "RELIANCE", "CE", 3000, expiry)]):
        price = 3001 if symbol == "RELIANCE" else 20005
        lines.append(f"{kind},{5000 + number},{symbol},{e},{strike},{option},100,120,80,110,{price},500,65")
    handle = io.BytesIO()
    with zipfile.ZipFile(handle, "w") as archive:
        archive.writestr("file.csv", "\n".join(lines))
    return handle.getvalue()


def nse_send(url, headers, timeout):
    assert "Authorization" not in headers and url.startswith("https://nsearchives.nseindia.com/")
    day = url.split("_0_0_0_")[1][:8]
    return 200, nse_zip(date(int(day[:4]), int(day[4:6]), int(day[6:])))


def candles_reply(day, high=120, low=80):
    rows = [[f"{day}T09:15:00+0530", 100, high, 95, 105, 650, None], [f"{day}T09:16:00+0530", 105, 106, low, 90, 65, None]]
    return json.dumps({"status": "success", "data": {"candles": rows}}).encode()


QUOTE = json.dumps([{"exchange_token": "5000", "depth": {
    "buy": [{"price": "99.5", "quantity": "650", "orders": "3"}] * 5,
    "sell": [{"price": "100.5", "quantity": "130", "orders": "1"}] * 5}}]).encode()


def test_the_nearest_expiry_and_strike_are_chosen():
    chosen = fno_check.pick_contracts(fno_check.read_nse_file(nse_zip(date(2024, 8, 5))), date(2024, 8, 5))
    assert [(c["name"], c["number"]) for c in chosen] == [
        ("NIFTY 2024-08-08 20000 CE", "5000"), ("NIFTY 2024-08-08 20000 PE", "5003"),
        ("RELIANCE 2024-08-08 3000 CE", "5004")]


def run_check(tmp_path, kotak_send):
    lines = []
    record = fno_check.check(kotak.ConsumerKey(KEY_TEXT), TODAY, tmp_path, send=kotak_send, nse_send=nse_send,
                             wait=lambda s: None, say=lines.append)
    return record, lines


def test_a_good_reply_matches_and_the_key_is_never_saved(tmp_path):
    seen = []

    def send(url, headers, timeout):
        seen.append(url)
        assert headers["Authorization"] == KEY_TEXT and url.startswith("https://mis.kotaksecurities.com/")
        if "quotes" in url:
            return 200, QUOTE
        return 200, candles_reply(url.split("fromdate=")[1][:10] if "2024" in url else url.split("todate=")[1][:10])

    record, _ = run_check(tmp_path, send)
    assert len(record["expired"]) == 6 and all(e["result"]["verdict"] == "matches NSE" for e in record["expired"])
    assert record["quote"]["prices"]["sell_price"] == 100.5
    report = fno_check.build_report(record)
    assert "6 of 6" in report and "Gap 1.00" in report
    everything = report + "".join(p.read_bytes().decode("latin-1") for p in tmp_path.rglob("*") if p.is_file())
    assert KEY_TEXT not in everything
    assert all(("historical/details?" in u and "nse_fo%7C" in u) or "/quotes/neosymbol/nse_fo|" in u for u in seen)


def test_another_contracts_prices_and_empty_replies_are_not_accepted(tmp_path):
    def send(url, headers, timeout):
        if "quotes" in url:
            return 200, json.dumps([{"ltp": "1"}]).encode()
        if "5000" in url:
            return 200, candles_reply(url.split("fromdate=")[1][:10], high=900, low=700)
        if "5003" in url:
            return 200, json.dumps({"status": "success", "data": {"candles": []}}).encode()
        return 400, f"no data for key {KEY_TEXT}".encode()

    record, _ = run_check(tmp_path, send)
    verdicts = [e["result"]["verdict"] if e["result"] else e["problem"] for e in record["expired"][:3]]
    assert verdicts[0].startswith("DOES NOT match") and verdicts[1] == "no candles"
    assert "400" in verdicts[2] and KEY_TEXT not in json.dumps(record)
    assert record["quote"]["prices"] is None and "0 of 6" in fno_check.build_report(record)


def test_a_refused_key_stops_without_showing_it(tmp_path):
    with pytest.raises(SourceError) as stopped:
        run_check(tmp_path, lambda url, headers, timeout: (401, f"bad key {KEY_TEXT}".encode()))
    assert KEY_TEXT not in str(stopped.value)


def test_the_key_can_go_nowhere_else():
    key = kotak.ConsumerKey(KEY_TEXT)
    for address in ("https://mis.kotaksecurities.com/orders", "https://example.com/?x=1"):
        with pytest.raises(SourceError):
            fno_check.ask_kotak(key, address, lambda *a: pytest.fail("it must not be sent"))
    with pytest.raises(SourceError):
        fno_check.quotes_url("12/../orders")


def test_without_a_choice_nothing_is_connected(capsys, monkeypatch):
    monkeypatch.setattr(kotak, "send_over_https", lambda *a: pytest.fail("no connection expected"))
    assert fno_check.main([]) == 0 and "nothing is connected" in capsys.readouterr().out
