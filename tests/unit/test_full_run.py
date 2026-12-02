"""Checks the full download, loading, approval block, run record and the 9:15 rule, from a pretend Kotak to
the result page. Every price, stock and reply here is made up: no result says anything about real markets."""
import gzip
import json
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from abhi_trader.data_quality.clean_minute_day import clean_day, undo_late_stamps, widen_opening_candle
from abhi_trader.shared.clock import INDIA
from abhi_trader.sources import kotak_history as kotak
from abhi_trader.sources.market_history import NSE_DAILY_COLUMNS, Candle, SourceError

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "backtesting"), str(ROOT / "tools")]

import download_kotak_history as full  # noqa: E402
import load_history  # noqa: E402
import prepare_test_days  # noqa: E402
import run_orb_test  # noqa: E402
import test_record  # noqa: E402
import test_settings as settings_module  # noqa: E402

KEY = kotak.ConsumerKey("made-up-key-for-tests")
STOCKS = {"AAA": ("INE000A01001", "11"), "BBB": ("INE000B01002", "22")}
SPECIAL = date(2023, 2, 12)                      # a Sunday session that the pretend Kotak does not have


def at(minute, day=date(2023, 3, 1)):
    return datetime(day.year, day.month, day.day, 9, 15, tzinfo=INDIA) + timedelta(minutes=minute)


def candle(minute, o=100.0, h=101.0, low=99.0, c=100.0, v=10.0):
    return Candle(at(minute), o, h, low, c, v)


# ---------- the 9:15 rule ----------
def test_only_an_outside_open_on_the_first_candle_is_widened():
    above, fixed = widen_opening_candle(candle(0, o=102))
    below, also = widen_opening_candle(candle(0, o=98))
    assert fixed and also and (above.high, above.low) == (102, 99) and (below.low, below.high) == (98, 101)


@pytest.mark.parametrize("bad", [candle(1, o=102), candle(0, c=102), candle(0, o=102, c=102), candle(0, o=102, v=-1),
                                 candle(0, o=0), candle(0, o=102, low=0), candle(0)])
def test_nothing_else_is_changed(bad):
    assert widen_opening_candle(bad) == (bad, False)


def test_cleaning_counts_every_change():
    counts = {}
    early = candle(0)._replace(time=at(-8))
    cleaned = clean_day([candle(1), candle(0, o=102), candle(1), early, candle(375)], counts)
    assert [c.time for c in cleaned] == [at(0), at(1)] and cleaned[0].high == 102
    assert counts == {"candles outside 9:15 to 3:29 not used": 2, "exact repeat candles used once": 1,
                      "9:15 candles widened to include the open": 1}
    assert clean_day([candle(1), candle(1, c=100.5)], counts) is None


# ---------- late time stamps ----------
def test_a_late_stamped_day_is_moved_back_one_minute():
    late = [candle(i) for i in range(-7, 376) if i < -6 or i >= 0]           # 9:08, then 9:15 to 15:30
    moved, changed = undo_late_stamps({"AAA": late, "BBB": [candle(5)], "NONE": []})
    assert changed and moved["BBB"] == [candle(4)]                       # the whole day moves together
    counts = {}
    cleaned = clean_day(moved["AAA"], counts)
    assert (cleaned[0].time, cleaned[-1].time, len(cleaned)) == (at(0), at(374), 375)
    assert counts == {"candles outside 9:15 to 3:29 not used": 2}


def test_a_day_is_moved_only_when_at_least_half_the_stocks_show_1530():
    late, normal = [candle(375)], [candle(374)]
    assert undo_late_stamps({"A": late, "B": normal})[1]
    mostly_normal = {"A": late, "B": normal, "C": normal}
    assert undo_late_stamps(mostly_normal) == (mostly_normal, False)
    assert undo_late_stamps({}) == ({}, False)


# ---------- a small made-up world ----------
def make_world(root: Path):
    (root / "config").mkdir(parents=True)
    (root / "docs").mkdir()
    nse = root / "data" / "daily_prices" / "nse_official_daily_files"
    nse.mkdir(parents=True)
    day, days = date(2022, 11, 1), []
    while day <= date(2023, 6, 30):
        if day.weekday() < 5 or day == SPECIAL:
            days.append(day)
            rows = [",".join(NSE_DAILY_COLUMNS)] + [
                f"{s},EQ,{isin},1000,1010,990,1000,1000,{5000 - i},1" for i, (s, (isin, _)) in enumerate(STOCKS.items())]
            (nse / f"{day:%Y%m%d}.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
        day += timedelta(1)
    text = (ROOT / "config" / "orb_test.toml").read_text(encoding="utf-8")
    for name, value in (("universe_size", 2), ("universe_lookback_days", 5), ("develop_first", '"2023-01-02"'),
                        ("develop_last", '"2023-03-31"'), ("final_first", '"2023-04-03"'),
                        ("final_last", '"2023-06-30"')):
        text = re.sub(rf"(?m)^{name} = \S+", f"{name} = {value}", text)
    write_settings(root, text)
    return run_orb_test.Places(root), days


def write_settings(root: Path, text: str, approve=True):
    path = root / "config" / "orb_test.toml"
    path.write_text(text, encoding="utf-8")
    if approve:
        fingerprint = settings_module.load_test_settings(path).fingerprint()
        path.write_text(re.sub(r'approved_fingerprint = "\w+"', f'approved_fingerprint = "{fingerprint}"', text),
                        encoding="utf-8")


def pretend_kotak(nse_days, broken=()):
    """A rising day: each stock breaks its opening high at 9:20 and keeps rising."""
    instrument_file = ("pSymbol,pGroup,pTrdSymbol,pISIN\n" + "".join(
        f"{number},EQ,{symbol}-EQ,{isin}\n" for symbol, (isin, number) in STOCKS.items())).encode()
    file_address = "https://lapi.kotaksecurities.com/wso2-scripmaster/v1/prod/x/nse_cm.csv"

    def send(url, headers, timeout):
        if url == kotak.FILE_LIST_ADDRESS:
            return 200, json.dumps({"filesPaths": [file_address]}).encode()
        if url == file_address:
            return 200, instrument_file
        query = parse_qs(urlsplit(url).query)
        first, last = date.fromisoformat(query["fromdate"][0]), date.fromisoformat(query["todate"][0])
        if (query["neosymbol"][0], first.isoformat()) in broken:
            return 400, b"made-up failure"
        rows = []
        for day in nse_days:
            if first <= day <= last and day != SPECIAL:
                for i in range(375):
                    base = 1000.0 if i < 5 else 1000.0 + i * 0.1
                    o, c = base, base + (1.0 if i == 4 else 0.0)
                    rows.append([(at(i, day)).isoformat(), o, max(o, c) + 0.5, min(o, c) - 0.5, c, 100, None])
        return 200, json.dumps({"status": "success", "data": {"candles": rows}}).encode()
    return send


def download(places, days, period="first", send=None, free=lambda path: 10**12):
    settings = settings_module.load_test_settings(places.settings)
    folder = places.history / f"{period}_period"
    if not (folder / "download_plan.json").exists():
        history, pieces, first, last = full.make_plan(places, settings, period)
        full.start_download(folder, history, pieces, settings, period, first, last, KEY,
                            isins_today=prepare_test_days.newest_isins(places.nse), send=send or pretend_kotak(days), wait=lambda s: None, say=lambda s: None)
    return full.continue_download(folder, KEY, send=send or pretend_kotak(days), wait=lambda s: None,
                                  say=lambda s: None, free_bytes=free)


@pytest.fixture
def world(tmp_path):
    return make_world(tmp_path)


def test_download_then_test_then_page(world):
    places, days = world
    assert download(places, days)["complete"]
    result = run_orb_test.run("first", places, say=lambda s: None)
    report, trades = result["report"], result["normal"]
    assert report["not_normal_days"] == ["2023-02-12"] and report["moved_back_days"] == []
    # 14 normal sessions of warm-up, then both made-up stocks trade; the special Sunday does not reset anything
    assert report["skipped"] == {"earlier opening volume missing": 28}
    assert trades and {t.symbol for t in trades} == {"AAA", "BBB"} and all(t.buy for t in trades)
    assert min(t.day for t in trades) >= date(2023, 1, 2) and max(t.day for t in trades) <= date(2023, 3, 31)
    page = (places.docs / "ORB_RESULT_FIRST_PERIOD.md").read_text(encoding="utf-8")
    assert ("PASSED" if result["verdict"].passed else "FAILED") in page and "had usable data" in page
    entries = test_record.Record(places.results / "orb_record.jsonl").entries()
    assert [e["event"] for e in entries] == ["started", "finished"]
    assert not (places.history / "final_period").exists()
    saved = test_record.load_trades(places.results / entries[-1]["folder"] / "trades_normal_slippage.csv")
    assert saved == trades


@pytest.mark.parametrize("change", [("approved_by_owner = true", "approved_by_owner = false"),
                                    ("risk_per_trade_rupees = 150", "risk_per_trade_rupees = 200")])
def test_without_a_matching_approval_nothing_runs(world, change):
    places, days = world
    download(places, days)
    text = places.settings.read_text(encoding="utf-8")
    assert change[0] in text
    write_settings(places.settings.parents[1], text.replace(*change), approve=False)
    with pytest.raises(test_record.NotAllowed):
        run_orb_test.run("first", places, say=lambda s: None)
    assert not (places.results / "orb_record.jsonl").exists()


def test_the_real_settings_are_approved_exactly_as_they_stand():
    test_record.require_approval(settings_module.load_test_settings(ROOT / "config" / "orb_test.toml"))


def test_an_unfinished_or_changed_download_is_refused(world):
    places, days = world
    with pytest.raises(SourceError, match="no full download"):
        run_orb_test.run("first", places, say=lambda s: None)
    download(places, days)
    next((places.history / "first_period" / "AAA").glob("*.gz")).write_bytes(gzip.compress(b"{}"))
    with pytest.raises(SourceError, match="changed"):
        run_orb_test.run("first", places, say=lambda s: None)
    events = [e["event"] for e in test_record.Record(places.results / "orb_record.jsonl").entries()]
    assert events == ["started", "stopped before a result"]


def test_the_final_period_is_locked_until_a_pass_and_opens_only_once(tmp_path):
    record = test_record.Record(tmp_path / "r.jsonl")

    def add(period, passed, settings="s", code="c"):
        record.add(event="finished", period=period, passed=passed, settings=settings, code=code, folder="f")

    with pytest.raises(test_record.NotAllowed, match="unopened"):
        test_record.require_final_allowed(record, "s", "c")
    add("first", False)
    add("first", True, settings="other")
    add("first", True, code="old")
    with pytest.raises(test_record.NotAllowed, match="unopened"):
        test_record.require_final_allowed(record, "s", "c")
    add("first", True)
    assert test_record.require_final_allowed(record, "s", "c")["folder"] == "f"
    add("final", False, settings="other")
    with pytest.raises(test_record.NotAllowed, match="already been used"):
        test_record.require_final_allowed(record, "s", "c")
    assert record.versions_tried() == 3
    record.path.write_text("{broken\n", encoding="utf-8")
    with pytest.raises(test_record.NotAllowed, match="damaged"):
        record.entries()


def test_the_final_download_is_refused_before_a_pass(world, monkeypatch, capsys):
    places, _ = world
    monkeypatch.setattr(full.run_orb_test, "Places", lambda: places)
    monkeypatch.setattr(full, "ask_for_key", lambda say: pytest.fail("must not ask for the key"))
    assert full.main(["--period", "final"]) == 1 and "stays unopened" in capsys.readouterr().out


def test_the_plan_connects_to_nothing(world, monkeypatch, capsys):
    places, _ = world
    monkeypatch.setattr(full.run_orb_test, "Places", lambda: places)
    monkeypatch.setattr(full, "ask_for_key", lambda say: pytest.fail("must not ask for the key"))
    assert full.main([]) == 0 and "Nothing was connected" in capsys.readouterr().out
    assert not places.history.exists()


def test_late_stamped_days_give_the_same_trades_and_are_listed(world):
    places, days = world
    good = pretend_kotak(days)

    def stamped_late(url, headers, timeout):
        status, body = good(url, headers, timeout)
        if not url.startswith(kotak.HISTORY_ADDRESS):
            return status, body
        reply = json.loads(body)
        for row in reply["data"]["candles"]:
            row[0] = (datetime.fromisoformat(row[0]) + timedelta(minutes=1)).isoformat()
        return status, json.dumps(reply).encode()

    download(places, days, send=stamped_late)
    result = run_orb_test.run("first", places, say=lambda s: None)
    moved = result["report"]["moved_back_days"]
    assert moved and result["report"]["sessions_tested"] and result["normal"]
    assert result["report"]["skipped"] == {"earlier opening volume missing": 28}
    page = (places.docs / "ORB_RESULT_FIRST_PERIOD.md").read_text(encoding="utf-8")
    assert f"moved back one minute ({len(moved)})" in page


def test_asking_for_no_earlier_files_loads_only_the_period(world):
    places, _ = world
    history = prepare_test_days.load_nse_history(places.nse, date(2023, 3, 1), date(2023, 3, 3), 0)
    assert history.sessions == [date(2023, 3, 1), date(2023, 3, 2), date(2023, 3, 3)]


def test_a_stock_whose_isin_changed_after_the_period_is_still_found(world):
    places, days = world
    newest = places.nse / f"{days[-1]:%Y%m%d}.csv"
    newest.write_text(newest.read_text(encoding="utf-8").replace("INE000A01001", "INE000A01999"), encoding="utf-8")
    good = pretend_kotak(days)

    def todays_list(url, headers, timeout):
        status, body = good(url, headers, timeout)
        return status, body.replace(b"INE000A01001", b"INE000A01999") if url.startswith("https://lapi.") else body

    download(places, days, send=todays_list)
    header = load_history.read_header(places.history / "first_period")
    assert set(header["numbers"]) == set(STOCKS) and header["not_in_kotak"] == {}


# ---------- the download ----------
def test_only_blocks_near_listed_days_are_asked_for(world):
    places, _ = world
    settings = settings_module.load_test_settings(places.settings)
    _, pieces, first, last = full.make_plan(places, settings, "first")
    assert pieces[0][1] == first == date(2023, 1, 2) and pieces[-1][2] == last
    assert {p[0] for p in pieces} == set(STOCKS)


def test_a_stopped_download_carries_on_without_repeating(world):
    places, days = world
    good, asked = pretend_kotak(days), []

    def stops_after_three(url, headers, timeout):
        if url.startswith(kotak.HISTORY_ADDRESS):
            if len(asked) == 3:
                raise KeyboardInterrupt
            asked.append(url)
        return good(url, headers, timeout)

    with pytest.raises(KeyboardInterrupt):
        download(places, days, send=stops_after_three)
    folder = places.history / "first_period"
    assert len(load_history.read_manifest(folder)) == 3 and not load_history.read_header(folder)["complete"]
    with open(folder / "downloaded.jsonl", "a", encoding="utf-8") as handle:
        handle.write('{"symbol": "AAA", "fro')                       # a line cut off by a power failure

    def counting(url, headers, timeout):
        if url.startswith(kotak.HISTORY_ADDRESS):
            assert url not in asked
            asked.append(url)
        return good(url, headers, timeout)

    header = download(places, days, send=counting)
    assert header["complete"] and len(load_history.read_manifest(folder)) == len(header["needed"]) == len(asked)


def test_a_service_that_is_down_stops_the_run_and_blames_no_piece(world):
    places, days = world
    good = pretend_kotak(days)

    def down(url, headers, timeout):
        return (400, b"down") if url.startswith(kotak.HISTORY_ADDRESS) else good(url, headers, timeout)

    for _ in range(3):
        with pytest.raises(SourceError, match="one after another"):
            download(places, days, send=down)
    header = load_history.read_header(places.history / "first_period")
    assert header["failures"] == {} and header["unavailable"] == [] and not header["complete"]


def test_one_piece_that_keeps_failing_is_reported_not_hidden(world, monkeypatch):
    places, days = world
    monkeypatch.setattr(full, "MOST_UNAVAILABLE_SHARE", 0.2)
    send = pretend_kotak(days, broken={("nse_cm|22", "2023-03-03")})
    first_run = download(places, days, send=send)
    assert not first_run["complete"] and first_run["unavailable"] == []
    second_run = download(places, days, send=send)
    assert second_run["complete"] and second_run["unavailable"] == ["BBB|2023-03-03"]


def test_too_many_lost_pieces_never_count_as_complete(world):
    places, days = world
    send = pretend_kotak(days, broken={("nse_cm|22", "2023-03-03")})
    download(places, days, send=send)
    assert not download(places, days, send=send)["complete"]


def test_low_disk_space_stops_the_download(world):
    places, days = world
    with pytest.raises(SourceError, match="disk space"):
        download(places, days, free=lambda path: 10**9)


def test_the_key_is_not_in_any_saved_file(world):
    places, days = world
    download(places, days)
    for path in places.history.rglob("*"):
        if path.is_file():
            data = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
            assert b"made-up-key" not in data


def test_stocks_are_matched_by_name_or_exact_isin_only():
    data = b"pSymbol,pGroup,pTrdSymbol,pISIN\n1,EQ,SAME-EQ,INE1\n2,EQ,NEWNAME-EQ,INE2\n3,EQ,REUSED-EQ,INE999\n"
    numbers, missing, renamed = kotak.match_instruments(
        data, {"SAME": ["INE1"], "OLDNAME": ["INE0", "INE2"], "REUSED": ["INE3"], "GONE": ["INE4"]})
    assert numbers == {"SAME": "1", "OLDNAME": "2"} and renamed == ["OLDNAME"]
    assert set(missing) == {"REUSED", "GONE"}


def test_the_january_check_counts_what_is_above_375():
    rows = [candle(i)._replace(time=at(i, date(2022, 1, 3))) for i in range(375)]
    rows += [rows[0], rows[1]._replace(close=100.5), rows[0]._replace(time=at(-8, date(2022, 1, 3)))]
    text = full.january_report(rows)
    assert "| 2022-01-03 | 378 | 375 | 1 | 2 |" in text and "09:07: 1" in text
    assert "identical values: 1. With different values: 1." in text


def test_the_january_check_makes_one_history_request(world):
    places, _ = world
    asked, good = [], pretend_kotak([date(2022, 1, 3)])
    isins = {"RELIANCE": [STOCKS["AAA"][0]]}

    def send(url, headers, timeout):
        if url.startswith("https://lapi."):
            return 200, f"pSymbol,pGroup,pTrdSymbol,pISIN\n2885,EQ,RELIANCE-EQ,{isins['RELIANCE'][0]}\n".encode()
        asked.append(url)
        return good(url, headers, timeout)

    text = full.january_check(places.history / "january_check", isins, KEY, send=send, wait=lambda s: None)
    assert sum(u.startswith(kotak.HISTORY_ADDRESS) for u in asked) == 1 and "| 2022-01-03 | 375 |" in text


def test_packed_candles_come_back_exactly_and_share_their_times():
    from datetime import datetime
    from abhi_trader.shared.clock import INDIA
    from abhi_trader.sources.market_history import Candle
    minutes = [datetime(2022, 3, 1, 9, 15 + i, tzinfo=INDIA) for i in range(3)]
    first = [Candle(t, 101.15, 102.35, 100.05, 101.95, 12345.0) for t in minutes]
    second = [Candle(datetime(2022, 3, 1, 9, 15, tzinfo=INDIA), 0.1, 0.3, 0.1, 0.2, -1.0)]
    packed, shared = {}, {}
    load_history.pack(packed, "AAA", first, shared)
    load_history.pack(packed, "BBB", second, shared)
    assert load_history.unpack(packed) == {"AAA": first, "BBB": second}
    assert packed["AAA"][0][0] is packed["BBB"][0][0]
