"""Checks the Kotak downloader. All replies, prices and instrument numbers are made up; nothing is connected."""
import gzip
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from abhi_trader.shared.clock import INDIA
from abhi_trader.sources import kotak_history as kotak
from abhi_trader.sources.market_history import Candle, SourceError

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import download_kotak_sample as tool  # noqa: E402

FAKE = "made-up-key-for-tests"
ISIN = "INE000A01000"
DAY = date(2026, 9, 1)
FILE = "https://lapi.kotaksecurities.com/wso2-scripmaster/v1/prod/2026-11-27/transformed-v1/nse_cm-v1.csv"
PLAN = {"stocks": ["RELIANCE"], "first_day": DAY, "last_day": DAY, "candle_minutes": 1, "price_tolerance_percent": 0.5}


def instruments(rows=(("2885", "EQ", "RELIANCE-EQ", ISIN),)):
    return ("pSymbol,pGroup,pTrdSymbol,pISIN;\n" + "".join(",".join(r) + "\n" for r in rows)).encode()


def reply(day, count=375):
    start = datetime(day.year, day.month, day.day, 9, 15, tzinfo=INDIA)
    candles = [[(start + timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S%z"), 100, 100.5, 99.5, 100, 10, None]
               for i in range(count)]
    return json.dumps({"status": "success", "interval": "1min", "data": {"candles": candles}}).encode()


def pretend(seen, depth_empty=True):
    def send(url, headers, timeout):
        seen.append((url, dict(headers)))
        if url == kotak.FILE_LIST_ADDRESS:
            return 200, json.dumps({"data": {"filesPaths": [FILE.replace("nse_cm-v1", "bse_cm-v1"), FILE]}}).encode()
        if url == FILE:
            return 200, instruments()
        asked = date.fromisoformat(parse_qs(urlsplit(url).query)["fromdate"][0])
        if asked == DAY:
            return 200, reply(DAY)
        return 200, reply(asked, 0 if depth_empty and asked.year < 2024 else 3)
    return send


def nse():
    days = [DAY - timedelta(20 - i) for i in range(21)]
    candles = [Candle(datetime(d.year, d.month, d.day, tzinfo=INDIA), 100, 100.5, 99.5, 100, 3750) for d in days]
    return {"RELIANCE": {"days": candles, "isins": [(d, ISIN) for d in days]}}


def test_the_history_address_matches_kotaks_format():
    url = kotak.history_url("2885", 1, date(2026, 9, 1), date(2026, 9, 30))
    assert url.startswith("https://mis.kotaksecurities.com/market-data/1.0/historical/details?")
    assert parse_qs(urlsplit(url).query) == {"neosymbol": ["nse_cm|2885"], "interval": ["1min"],
                                             "fromdate": ["2026-09-01"], "todate": ["2026-09-30"]}


@pytest.mark.parametrize("number, minutes, last", [("28a5", 1, DAY), ("2885&x=1", 1, DAY), ("2885", 15, DAY),
                                                   ("2885", 1, DAY + timedelta(30)), ("2885", 1, DAY - timedelta(1))])
def test_a_strange_request_is_refused(number, minutes, last):
    with pytest.raises(SourceError):
        kotak.history_url(number, minutes, DAY, last)


def test_dates_are_split_into_thirty_day_pieces_without_gaps():
    parts = kotak.date_ranges(date(2026, 9, 1), date(2026, 11, 27))
    assert parts[0][0] == date(2026, 9, 1) and parts[-1][1] == date(2026, 11, 27) and len(parts) == 3
    assert all((b - a).days <= 29 for a, b in parts)
    assert all(parts[i][1] + timedelta(1) == parts[i + 1][0] for i in range(len(parts) - 1))


def test_kotak_times_without_a_colon_in_the_offset_are_read():
    assert kotak.read_reply(reply(DAY, 2)).rows[1].time == datetime(2026, 9, 1, 9, 16, tzinfo=INDIA)


@pytest.mark.parametrize("word", ["success", "SUCCESS", "Success"])
def test_success_is_accepted_in_any_capitals(word):
    assert len(kotak.read_reply(reply(DAY, 2).replace(b'"success"', f'"{word}"'.encode())).rows) == 2


@pytest.mark.parametrize("body", [b'{"status":"Ok","message":"no data"}', b'{"stat":"Not_Ok","emsg":"no data"}',
                                  b'{"status":"success","data":[]}', b"[]", b"<html>no data</html>"])
def test_an_unexpected_reply_stops_and_shows_how_it_began(body):
    with pytest.raises(SourceError) as caught:
        kotak.read_reply(body)
    assert "Upstox" not in str(caught.value) and body.decode() in str(caught.value)


def test_the_instrument_number_is_found_only_by_an_exact_match():
    data = instruments([("1", "BL", "RELIANCE-BL", ISIN), ("2885", "EQ", "RELIANCE-EQ", ISIN),
                        ("9", "EQ", "RELIANCEX-EQ", ISIN)])
    assert kotak.find_instrument_numbers(data, {"RELIANCE": ISIN}) == {"RELIANCE": "2885"}


@pytest.mark.parametrize("data", [
    instruments([("9", "EQ", "RELIANCEX-EQ", ISIN)]),                            # only a near name
    instruments([("2885", "EQ", "RELIANCE-EQ", "INE999A01999")]),                # another ISIN
    instruments([("1", "EQ", "RELIANCE-EQ", ISIN), ("2", "EQ", "RELIANCE-EQ", ISIN)]),
    instruments([("abc", "EQ", "RELIANCE-EQ", ISIN)]),
    b"name,value\nx,1\n", b"",
])
def test_a_doubtful_instrument_list_stops(data):
    with pytest.raises(SourceError):
        kotak.find_instrument_numbers(data, {"RELIANCE": ISIN})


@pytest.mark.parametrize("paths", [[], [FILE, FILE.replace("2026-11-27", "2026-11-26")],
                                   ["https://evil.example/nse_cm.csv"], [FILE + "?x=1"]])
def test_the_file_list_must_name_exactly_one_kotak_share_file(paths):
    with pytest.raises(SourceError):
        kotak.nse_share_file_address(json.dumps({"filesPaths": paths}).encode())
    assert kotak.nse_share_file_address(json.dumps({"filesPaths": [FILE]}).encode()) == FILE


def test_download_depth_check_and_report_and_the_key_is_nowhere_on_disk(tmp_path):
    seen, said = [], []
    key = kotak.ConsumerKey(FAKE)
    run = tool.download(PLAN, nse(), key, tmp_path, send=pretend(seen), wait=lambda s: None, say=said.append)
    tool.check_depth(PLAN, run, key, send=pretend(seen), wait=lambda s: None, say=said.append)
    text = tool.build_report(PLAN, nse(), run)
    assert "(Kotak 1-minute)" in text and "| RELIANCE | 1 | 0 | 375 | 0 | 0 | 0 | 0 | 0 | 0 |" in text
    assert "| 2022-01-03 | 0 | 0 | - | - |" in text and "| 2025-07-01 | 1 | 3 | 2025-07-01 | - |" in text
    assert "Upstox" not in text and FAKE not in text and FAKE not in " ".join(said)
    for path in run.iterdir():
        data = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
        assert FAKE.encode() not in data
    # the key goes only to the two Kotak addresses, never with the public instrument file
    assert all(("Authorization" in h) == (url != FILE) for url, h in seen)
    assert all(h.get("Authorization", FAKE) == FAKE for _, h in seen)            # no "Bearer"
    assert all(urlsplit(url).hostname in ("mis.kotaksecurities.com", "lapi.kotaksecurities.com") for url, _ in seen)


def test_candles_outside_the_asked_dates_stop_the_download(tmp_path):
    def send(url, headers, timeout):
        if url.startswith(kotak.HISTORY_ADDRESS):
            return 200, reply(DAY - timedelta(5), 2)
        return pretend([])(url, headers, timeout)
    with pytest.raises(SourceError, match="outside"):
        tool.download(PLAN, nse(), kotak.ConsumerKey(FAKE), tmp_path, send=send, wait=lambda s: None, say=lambda s: None)
    with pytest.raises(SourceError, match="not a complete download"):
        tool.build_report(PLAN, nse(), tool.shared.newest_run(tmp_path))


def test_a_failed_depth_check_keeps_the_sample_and_says_what_failed(tmp_path):
    key = kotak.ConsumerKey(FAKE)
    run = tool.download(PLAN, nse(), key, tmp_path, send=pretend([]), wait=lambda s: None, say=lambda s: None)
    tool.check_depth(PLAN, run, key, send=lambda *a: (400, b"too old"), wait=lambda s: None, say=lambda s: None)
    text = tool.build_report(PLAN, nse(), run)
    assert "unknown | unknown | - | Kotak replied 400: too old" in text


def test_the_plan_for_the_real_sample():
    plan = tool.shared.load_plan(Path(__file__).resolve().parents[2] / "config" / "sample_download.toml")
    assert len(kotak.date_ranges(plan["first_day"], plan["last_day"])) * len(plan["stocks"]) == 15
    assert tool.DEPTH_STOCK in plan["stocks"]
