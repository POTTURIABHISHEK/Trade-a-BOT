"""Checks the NIFTY / India VIX gap fill and the index calendar with made-up files. Nothing is downloaded."""
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / name) for name in ("src", "tools")]

import fill_index_gaps as fill                                                    # noqa: E402
from abhi_trader.sources.market_history import index_trading_days, nse_trading_days  # noqa: E402

# 2024-01-01 Mon .. 2024-01-12 Fri, plus a Saturday special session on 2024-01-06
WEEKDAYS = [date(2024, 1, d) for d in (1, 2, 3, 4, 5, 8, 9, 10, 11, 12)]
SATURDAY = date(2024, 1, 6)


def nse_folder(tmp_path):
    folder = tmp_path / "nse"
    folder.mkdir()
    for day in WEEKDAYS + [SATURDAY]:
        (folder / f"{day:%Y%m%d}.csv").write_text("symbol\n", encoding="utf-8")
    return folder


def saved_file(folder, name, days, close=100.0):
    folder.mkdir(parents=True, exist_ok=True)
    lines = ["datetime,open,high,low,close,volume"] + [f"{d.isoformat()},{close},{close + 1},{close - 1},{close},0.0" for d in days]
    (folder / f"{name}.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")


def nse_download(folder, name, days, close=100.0, file="part.csv"):
    (folder / name).mkdir(parents=True, exist_ok=True)
    lines = ['"Date ","Open ","High ","Low ","Close ","Shares Traded "']
    lines += [f'"{d:%d-%b-%Y}","{close:,.2f}","{close + 2:,.2f}","{close - 2:,.2f}","{close:,.2f}","1000"' for d in days]
    (folder / name / file).write_text("﻿" + "\n".join(lines) + "\n", encoding="utf-8")


def test_weekend_special_sessions_are_not_required_in_index_files(tmp_path):
    folder = nse_folder(tmp_path)
    assert SATURDAY in nse_trading_days(folder)
    assert index_trading_days(folder) == WEEKDAYS


def test_missing_weekday_is_filled_and_nothing_else_changes(tmp_path):
    required = index_trading_days(nse_folder(tmp_path))
    index, downloads = tmp_path / "index", tmp_path / "downloads"
    have = [d for d in WEEKDAYS if d != date(2024, 1, 9)]
    saved_file(index, "INDIA_VIX", have, close=14.0)
    before = (index / "INDIA_VIX.csv").read_text(encoding="utf-8").splitlines()
    nse_download(downloads, "INDIA_VIX", WEEKDAYS, close=14.02)
    result = fill.fill_one("INDIA_VIX", required, index_folder=index, downloads=downloads, apply=True)
    assert list(result["add"]) == [date(2024, 1, 9)] and result["still_missing"] == [] and result["written"]
    after = (index / "INDIA_VIX.csv").read_text(encoding="utf-8").splitlines()
    assert set(before) < set(after) and len(after) == len(before) + 1
    assert "2024-01-09,14.02,16.02,12.02,14.02,0.0" in after
    assert (index / "originals" / "INDIA_VIX.csv").read_text(encoding="utf-8").splitlines() == before


def test_check_only_changes_nothing(tmp_path):
    required = index_trading_days(nse_folder(tmp_path))
    index, downloads = tmp_path / "index", tmp_path / "downloads"
    saved_file(index, "NIFTY", WEEKDAYS[:3] + WEEKDAYS[4:])
    before = (index / "NIFTY.csv").read_bytes()
    nse_download(downloads, "NIFTY", WEEKDAYS)
    result = fill.fill_one("NIFTY", required, index_folder=index, downloads=downloads, apply=False)
    assert list(result["add"]) == [WEEKDAYS[3]] and not result["written"]
    assert (index / "NIFTY.csv").read_bytes() == before and not (index / "originals").exists()


def test_a_download_of_the_wrong_index_is_refused(tmp_path):
    required = index_trading_days(nse_folder(tmp_path))
    index, downloads = tmp_path / "index", tmp_path / "downloads"
    saved_file(index, "INDIA_VIX", WEEKDAYS[1:], close=14.0)
    nse_download(downloads, "INDIA_VIX", WEEKDAYS, close=21000.0)      # a NIFTY file put in the VIX folder
    with pytest.raises(fill.FillError, match="disagree"):
        fill.fill_one("INDIA_VIX", required, index_folder=index, downloads=downloads, apply=True)
    assert not (index / "originals").exists()


def test_too_few_shared_days_are_refused_and_broken_rows_set_aside():
    with pytest.raises(fill.FillError, match="shared|both files"):
        fill.plan_fill({date(2024, 1, 2): 100.0}, {date(2024, 1, 2): (100, 101, 99, 100)}, WEEKDAYS)
    # NSE's own files have rows like 12-FEB-2021 with only a close: never used, never repaired
    bad = b'Date,Open,High,Low,Close\n09-JAN-2024,100,101,99,105\n12-FEB-2021,0,0,0,23.045\n10-JAN-2024,100,101,99,100\n'
    rows, skipped = fill.read_nse_download(bad, "bad.csv")
    assert list(rows) == [date(2024, 1, 10)] and len(skipped) == 2


def test_days_not_in_the_download_are_reported_as_still_missing(tmp_path):
    required = index_trading_days(nse_folder(tmp_path))
    index, downloads = tmp_path / "index", tmp_path / "downloads"
    saved_file(index, "NIFTY", [d for d in WEEKDAYS if d not in (date(2024, 1, 3), date(2024, 1, 10))])
    nse_download(downloads, "NIFTY", [d for d in WEEKDAYS if d != date(2024, 1, 10)])
    result = fill.fill_one("NIFTY", required, index_folder=index, downloads=downloads)
    assert list(result["add"]) == [date(2024, 1, 3)] and result["still_missing"] == [date(2024, 1, 10)]


def test_nse_date_styles_are_read():
    for text in ("13-FEB-2019", "13-Feb-2019", "13 Feb 2019", "2019-02-13", "13-02-2019"):
        assert fill._day(text) == date(2019, 2, 13)


def test_extend_back_adds_earlier_days_only_when_asked(tmp_path):
    required = index_trading_days(nse_folder(tmp_path))
    index, downloads = tmp_path / "index", tmp_path / "downloads"
    saved_file(index, "INDIA_VIX", WEEKDAYS[5:], close=14.0)            # saved file starts on 8 Jan
    nse_download(downloads, "INDIA_VIX", WEEKDAYS[1:], close=14.0)      # download starts on 2 Jan
    normal = fill.fill_one("INDIA_VIX", required, index_folder=index, downloads=downloads)
    assert normal["add"] == {} and normal["still_missing"] == []
    back = fill.fill_one("INDIA_VIX", required, index_folder=index, downloads=downloads, apply=True, extend_back=True)
    assert sorted(back["add"]) == WEEKDAYS[1:5] and back["still_missing"] == []   # Saturday not added
    lines = (index / "INDIA_VIX.csv").read_text(encoding="utf-8").splitlines()
    assert lines[1].startswith("2024-01-02,") and len(lines) == 1 + 9
