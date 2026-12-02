"""Checks the NSE daily downloader with made-up NSE files only (never connects): which days it fetches, the share
file conversion and its refusals, the index rows, and that saved files and rows are never changed."""
import csv
import io
import sys
import zipfile
from datetime import date, datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import download_nse_daily as dl                                             # noqa: E402

DAY = date(2026, 11, 30)
HEAD = ",".join(dl.BHAV_COLUMNS) + ",FinInstrmTp\n"


def bhav(n=dl.MIN_SHARES, day=DAY, prev=100.0, bad=None):
    lines = [HEAD]
    for k in range(n):
        o, h, lo, c = (100, 105, 99, 102) if k != bad else (100, 99, 101, 102)
        lines.append(f"{day.isoformat()},S{k},EQ,INE{k:06d},{o},{h},{lo},{c},{prev},1000,102000.5,STK\n")
    lines.append(f"{day.isoformat()},GOLDBOND,GB,INX,1,1,1,1,1,1,1,STK\n")       # other series left out
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("bhav.csv", "".join(lines))
    return buf.getvalue()


def index_file(day=DAY):
    return (f"Index Name,Index Date,Open Index Value,High Index Value,Low Index Value,Closing Index Value\n"
            f"Nifty 50,{day:%d-%m-%Y},25600,25700,25500,25650\n"
            f"India VIX,{day:%d-%m-%Y},16,17,15,16.5\n"
            f"Nifty Bank,{day:%d-%m-%Y},1,2,1,1\n").encode()


def folders(tmp_path, prev_close=100.0):
    nse, raw, idx = tmp_path / "nse", tmp_path / "raw", tmp_path / "idx"
    nse.mkdir(), idx.mkdir()
    with (nse / "20261127.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(dl.OUT_COLUMNS)
        for k in range(dl.MIN_SHARES):
            w.writerow([f"S{k}", "EQ", f"INE{k:06d}", 1, 1, 1, prev_close, 1, 1, 1])
    indexes = {}
    for name, file in (("Nifty 50", "NIFTY.csv"), ("India VIX", "INDIA_VIX.csv")):
        (idx / file).write_text("datetime,open,high,low,close,volume\n2026-11-27,1,2,1,1.5,0.0\n")
        indexes[name] = idx / file
    return nse, raw, indexes


def fake(responses):
    def fetch(url):
        for key, value in responses.items():
            if key in url:
                if isinstance(value, Exception):
                    raise value
                return value
        raise dl.NotPublished("NSE answered 404")
    return fetch


def test_days_to_get_skips_weekends_and_unfinished_today():
    evening = datetime(2026, 12, 2, 20, 0, tzinfo=dl.INDIA)
    morning = datetime(2026, 12, 2, 10, 0, tzinfo=dl.INDIA)
    assert dl.days_to_get(date(2026, 11, 27), evening) == [date(2026, 11, 30), date(2026, 12, 1), date(2026, 12, 2)]
    assert dl.days_to_get(date(2026, 11, 27), morning) == [date(2026, 11, 30), date(2026, 12, 1)]
    assert dl.days_to_get(date(2026, 12, 2), evening) == []


def test_saves_day_and_index_rows(tmp_path):
    nse, raw, indexes = folders(tmp_path)
    said = dl.get_day(DAY, fetch=fake({"BhavCopy": bhav(), "ind_close_all": index_file()}), nse_folder=nse,
                      raw_folder=raw, indexes=indexes, wait=lambda s: None)
    assert "saved 1500 shares" in said and "100% previous closes agree" in said
    rows = list(csv.DictReader((nse / "20261130.csv").open()))
    assert len(rows) == 1500 and rows[0]["symbol"] == "S0" and rows[0]["close"] == "102.0" and rows[0]["qty"] == "1000"
    assert indexes["Nifty 50"].read_text().splitlines()[-1] == "2026-11-30,25600.0,25700.0,25500.0,25650.0,0.0"
    assert indexes["India VIX"].read_text().splitlines()[-1].startswith("2026-11-30,16.0")
    assert (raw / "20261130_bhav.csv.zip").is_file() and (raw / "download_record.csv").is_file()
    again = dl.get_day(DAY, fetch=fake({}), nse_folder=nse, raw_folder=raw, indexes=indexes)
    assert again == "already saved"


@pytest.mark.parametrize("content,why", [
    (bhav(n=10), "only 10 shares"),
    (bhav(day=date(2026, 11, 27)), "trade date"),
    (bhav(bad=3), "not a possible price"),
    (bhav(prev=150.0), "previous closes agree"),
    (b"not a zip", "not a readable zip"),
], ids=["few", "date", "price", "agree", "zip"])
def test_refuses_wrong_files(tmp_path, content, why):
    nse, raw, indexes = folders(tmp_path)
    said = dl.get_day(DAY, fetch=fake({"BhavCopy": content}), nse_folder=nse, raw_folder=raw, indexes=indexes,
                      wait=lambda s: None)
    assert said.startswith("REFUSED") and why in said and not (nse / "20261130.csv").exists()


def test_not_published_writes_nothing(tmp_path):
    nse, raw, indexes = folders(tmp_path)
    said = dl.get_day(DAY, fetch=fake({}), nse_folder=nse, raw_folder=raw, indexes=indexes)
    assert said.startswith("not published") and not (nse / "20261130.csv").exists()


def test_index_rows_never_change_saved_days(tmp_path):
    _, _, indexes = folders(tmp_path)
    path = indexes["Nifty 50"]
    before = path.read_text()
    assert dl.add_index_row(path, "2026-11-27,9,9,9,9,0.0", backup=tmp_path / "b") is False
    assert path.read_text() == before
    assert dl.add_index_row(path, "2026-11-30,9,9,9,9,0.0", backup=tmp_path / "b") is True
    assert (tmp_path / "b" / "NIFTY.csv").read_text() == before
