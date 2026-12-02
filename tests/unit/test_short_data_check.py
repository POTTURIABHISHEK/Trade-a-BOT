"""Checks the short-term data check with made-up daily files."""
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "research_short"))
import check_daily_data as check                                            # noqa: E402

HEAD = "symbol,series,isin,open,high,low,close,prevclose,qty,value"


def write(folder, day, rows):
    (folder / f"{day:%Y%m%d}.csv").write_text("\n".join([HEAD, *rows]), encoding="utf-8")


def row(symbol, open_, close, prev, isin="X1", series="EQ"):
    return f"{symbol},{series},{isin},{open_},{max(open_, close) + 1},{min(open_, close) - 1},{close},{prev},100,1000"


def test_files_from_2025_are_never_opened(tmp_path):
    for day in (date(2024, 12, 31), date(2025, 1, 1), date(2026, 3, 2)):
        write(tmp_path, day, [row("AAA", 100, 100, 100)])
    assert [p.stem for p in check.files_to_read(tmp_path)] == ["20241231"]


def test_an_unadjusted_bonus_is_found_and_ordinary_moves_are_not(tmp_path):
    start = date(2020, 1, 6)
    write(tmp_path, start, [row("AAA", 1640, 1645.4, 1630), row("BBB", 100, 100, 100, "Y1"),
                            row("CCC", 100, 100, 100, "Z1")])
    write(tmp_path, start + timedelta(1), [row("AAA", 823, 818, 1645.4), row("BBB", 90, 92, 100, "Y1"),
                                           row("CCC", 10.2, 10.3, 10, "Z2")])
    found = check.scan(check.files_to_read(tmp_path))
    breaks = {b["symbol"]: b for b in found["breaks"]}
    assert set(breaks) == {"AAA", "CCC"}
    assert breaks["AAA"]["looks_like"].startswith("halved") and not breaks["AAA"]["isin_changed"]
    assert breaks["CCC"]["looks_like"] == "one tenth" and breaks["CCC"]["isin_changed"]
    assert found["prev_same"] == 2 and found["prev_differs"] == 1        # CCC's NSE previous close differs


def test_bad_rows_are_counted_and_a_missing_day_is_not_called_a_break(tmp_path):
    write(tmp_path, date(2020, 1, 6), [row("AAA", 100, 100, 100), "BBB,EQ,Y1,abc,1,1,1,1,1,1",
                                       "CCC,EQ,Z1,100,90,80,100,100,5,5", row("GOV", 1, 1, 1, "G1", "GB")])
    write(tmp_path, date(2020, 1, 7), [row("DDD", 100, 100, 100, "W1")])
    write(tmp_path, date(2020, 1, 20), [row("AAA", 50, 50, 100), row("AAA", 50, 50, 100)])
    found = check.scan(check.files_to_read(tmp_path))
    assert (found["unreadable"], found["impossible"], found["repeated"], found["rows"]) == (1, 1, 1, 6)
    assert found["breaks"] == [] and found["long_gaps"] == [(date(2020, 1, 7), date(2020, 1, 20))]


def test_the_report_is_written_and_says_what_prices_cannot_show(tmp_path):
    folder = tmp_path / "files"
    folder.mkdir()
    write(folder, date(2020, 1, 6), [row("AAA", 100, 100, 100)])
    write(folder, date(2020, 1, 7), [row("AAA", 101, 102, 100)])
    nifty = tmp_path / "NIFTY.csv"
    nifty.write_text("datetime,open,high,low,close,volume\n2020-01-06,1,1,1,1,0\n", encoding="utf-8")
    report, suspects = tmp_path / "report.md", tmp_path / "out" / "breaks.csv"
    assert check.main(folder, nifty, report, suspects, say=lambda text: None) == 0
    text = report.read_text(encoding="utf-8")
    assert "2025 on were not opened" in text and "What prices alone cannot find" in text
    assert "1 of the 2 share trading days" in text and suspects.exists()
