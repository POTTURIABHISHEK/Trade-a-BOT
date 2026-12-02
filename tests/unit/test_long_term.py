"""Checks the long-term facts with made-up prices, made-up company records and made-up daily files."""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research_short"))
sys.path.insert(0, str(ROOT / "long_term"))
import build_long_term_facts as builder                                     # noqa: E402
import check_daily_data as daily                                            # noqa: E402
import company_facts as facts                                               # noqa: E402
import corporate_actions as corporate                                       # noqa: E402
import dividend_record                                                      # noqa: E402


def history(closes, start=date(2020, 1, 1), opens=None, eq=None):
    days = [start + timedelta(days=i) for i in range(len(closes))]
    opens = opens or closes
    return facts.History(days, list(opens), [c * 1.01 for c in closes], [c * 0.99 for c in closes], list(closes),
                         list(closes), [1e6] * len(closes), eq or [True] * len(closes))


def flat_nifty(days, level=100.0):
    return facts.Nifty({d: level for d in days})


# ---------- dividends ----------

@pytest.mark.parametrize("line, expected", [
    ("Annual General Meeting/Dividend - Rs 5 Per Share", [5.0]),
    ("Interim Dividend - Re 0.50 Per Share", [0.5]),
    ("Interim Dividend Rs 2.50/- Per Share (Purpose Revised)", [2.5]),
    ("Final Dividend - Rs 3 Per Share / Special Dividend - Rs 3 Per Share", [3.0, 3.0]),
    ("Bonus 1:1", []),
    ("Dividend", None),                                  # named, but no amount: unreadable, never guessed
])
def test_dividend_amounts(line, expected):
    assert dividend_record.amounts(line) == expected


def test_dividend_file_reading(tmp_path):
    (tmp_path / "a.csv").write_text(
        '"SYMBOL","COMPANY NAME","SERIES","PURPOSE","FACE VALUE","EX-DATE"\n'
        '"AAA","A Ltd","EQ","Dividend - Rs 4 Per Share","10","05-Jul-2023"\n'
        '"83GS2040","GOI","GS","Interest Payment","100","01-Jan-2024"\n'
        '"BBB","B Ltd","EQ","Final Dividend - Rs 2 Per Share / Special Dividend - Rs 2 Per Share","10","01-Aug-2023"\n'
        '"CCC","C Ltd","EQ","Dividend","10","01-Aug-2023"\n', encoding="utf-8")
    (tmp_path / "b.csv").write_text((tmp_path / "a.csv").read_text(encoding="utf-8"), encoding="utf-8")
    paid, bad = dividend_record.load(tmp_path, corporate.read_date)
    assert [(d.symbol, d.day, d.rupees) for d in paid] == [
        ("AAA", date(2023, 7, 5), 4.0), ("BBB", date(2023, 8, 1), 2.0), ("BBB", date(2023, 8, 1), 2.0)]
    assert len(bad) == 1 and bad[0][1] == "CCC"


# ---------- breaks ----------

def test_a_split_shaped_jump_is_untrusted_and_a_crash_is_not():
    closes = [100.0] * 5 + [50.0] * 5 + [27.5] * 5          # halved (split shape), then -45% (no split shape)
    h = history(closes)
    found = facts.find_breaks(h, {}, daily.nearest_ratio)
    assert [(b.row, b.untrusted) for b in found] == [(5, True), (10, False)]
    assert found[0].kind == facts.LOOKS_LIKE_SPLIT and found[1].kind == facts.LARGE_MOVE
    assert facts.trusted_from(found) == 5


def test_recorded_rights_or_demerger_is_untrusted_even_when_small():
    h = history([100.0] * 10)
    found = facts.find_breaks(h, {4: facts.RECORDED_BREAK}, daily.nearest_ratio)
    assert [(b.row, b.kind, b.untrusted) for b in found] == [(4, facts.RECORDED_BREAK, True)]


# ---------- returns ----------

def test_window_returns_and_per_year_rate():
    days = 3 * 365 + 2
    closes = [100 * (1.10 ** (i / 365.25)) for i in range(days)]
    h = history(closes)
    w = {x["years"]: x for x in facts.windows(h, [], flat_nifty(h.days))}
    assert w[1]["change"] == pytest.approx(0.10, abs=0.002) and w[1]["perYear"] is None
    assert w[3]["perYear"] == pytest.approx(0.10, abs=0.002)
    assert w[3]["niftyChange"] == 0.0
    assert w[5]["change"] is None and w[5]["notKnownBecause"] == "not enough saved history"


def test_a_window_across_an_untrusted_break_is_not_known():
    h = history([100.0] * 400 + [50.0] * 400)
    found = facts.find_breaks(h, {}, daily.nearest_ratio)
    w = {x["years"]: x for x in facts.windows(h, found, flat_nifty(h.days))}
    assert w[1]["change"] is not None                       # the last 365 days are after the break
    h2 = history([100.0] * 300 + [50.0] * 200)
    found2 = facts.find_breaks(h2, {}, daily.nearest_ratio)
    w2 = {x["years"]: x for x in facts.windows(h2, found2, flat_nifty(h2.days))}
    assert w2[1]["change"] is None and w2[1]["notKnownBecause"] == "an untrusted price break falls inside"


def test_nifty_missing_is_none_not_zero():
    h = history([100.0] * 400)
    w = facts.windows(h, [], facts.Nifty({}))
    assert w[0]["niftyChange"] is None


def test_largest_fall_and_recovery():
    h = history([100, 120, 90, 60, 80, 125, 110])
    fall = facts.largest_fall(h, 0)
    assert fall["fall"] == pytest.approx(-0.5)
    assert fall["highDay"] == h.days[1].isoformat() and fall["lowDay"] == h.days[3].isoformat()
    assert fall["backToHighDay"] == h.days[5].isoformat()
    assert facts.largest_fall(history([100, 50]), 0)["backToHighDay"] is None


def test_year_by_year_with_dividend_yield_and_part_years():
    start = date(2022, 6, 1)
    h = history([100.0 + i * 0.1 for i in range(600)], start=start)
    last_day = {y: max(d for d in h.days if d.year == y) for y in {d.year for d in h.days}}
    last_day[2023] = date(2023, 12, 31)
    rows = {r["year"]: r for r in facts.year_by_year(h, [], flat_nifty(h.days), [(date(2023, 7, 1), 2.0, 0.015)],
                                                     last_day)}
    assert rows[2022]["partYear"] is True                    # started in June
    assert rows[2023]["partYear"] is False
    assert rows[2023]["dividendRupees"] == 2.0 and rows[2023]["dividendYield"] == 0.015
    assert rows[2022]["dividendRupees"] == 0.0 and rows[2022]["dividendYield"] == 0.0
    i = h.days.index(date(2022, 12, 31))
    j = h.days.index(date(2023, 12, 31))
    assert rows[2023]["change"] == pytest.approx(h.close[j] / h.close[i] - 1, abs=1e-5)


def test_dividend_yield_uses_the_real_close_before_the_ex_date():
    h = history([200.0, 200.0, 195.0])
    rows = facts.dividend_rows(h, [dividend_record.Dividend("AAA", h.days[2], 5.0, "x")])
    assert rows[0]["yield"] == pytest.approx(0.025)
    rows = facts.dividend_rows(h, [dividend_record.Dividend("AAA", h.days[0], 5.0, "x")])
    assert rows[0]["yield"] is None                          # no price before it is saved


def test_price_swing_needs_enough_days():
    assert facts.price_swing(history([100.0] * 30), 0) is None
    assert facts.price_swing(history([100.0, 101.0] * 100), 0) > 0


def test_chart_starts_at_100_for_both_and_leaves_nifty_gaps():
    h = history([50.0, 55.0, 60.0], start=date(2024, 1, 30))
    nifty = facts.Nifty({h.days[0]: 200.0, h.days[2]: 220.0})
    points = facts.chart(h, 0, nifty)
    assert points[0][1:] == [100.0, 100.0]
    assert points[-1][1:] == [120.0, 110.0]


def test_trading_counts_restricted_days():
    sessions = [date(2024, 1, 1) + timedelta(days=i) for i in range(300)]
    h = facts.History(sessions[-100:], *[[10.0] * 100] * 5, [1e5] * 100, [True] * 90 + [False] * 10)
    t = facts.trading(h, sessions)
    assert t == {"medianValue": 100000, "daysTraded": 100, "marketDays": 250, "daysOutsideEq": 10}


# ---------- the whole build, on made-up files ----------

HEAD = "symbol,series,isin,open,high,low,close,prevclose,qty,value"


def test_build_on_made_up_files(tmp_path):
    folder = tmp_path / "daily"
    folder.mkdir()
    day, closes = date(2023, 1, 2), []
    for i in range(600):
        while day.weekday() >= 5:
            day += timedelta(days=1)
        a = 100.0 + i * 0.1
        if day >= date(2024, 6, 3):
            a /= 2                                               # recorded 1:1 bonus on 3 Jun 2024
        b = 40.0 if day < date(2025, 3, 3) else 20.0              # unrecorded halving in 2025
        rows = [f"AAA,EQ,INE000A01010,{a},{a},{a},{a},{a},10,{a * 10 * 1e5}",
                f"BBB,EQ,INE000B01010,{b},{b},{b},{b},{b},10,{b * 10 * 1e5}"]
        if i < 100:
            rows.append(f"OLD,EQ,INE000C01010,5,5,5,5,5,10,50")
        rows.append(f"NIFTYETF,EQ,INF000D01010,{a},{a},{a},{a},{a},10,100")
        (folder / f"{day:%Y%m%d}.csv").write_text(HEAD + "\n" + "\n".join(rows) + "\n", encoding="utf-8")
        closes.append(day)
        day += timedelta(days=1)
    actions = tmp_path / "actions"
    actions.mkdir()
    (actions / "ca.csv").write_text(
        '"SYMBOL","COMPANY NAME","SERIES","PURPOSE","FACE VALUE","EX-DATE"\n'
        '"AAA","A Ltd","EQ","Bonus 1:1","10","03-Jun-2024"\n'
        '"AAA","A Ltd","EQ","Dividend - Rs 2 Per Share","10","01-Jul-2024"\n', encoding="utf-8")
    nifty = tmp_path / "NIFTY.csv"
    nifty.write_text("datetime,open,high,low,close,volume\n" +
                     "".join(f"{d.isoformat()},1,1,1,{1000 + k},0\n" for k, d in enumerate(closes)), encoding="utf-8")
    companies = tmp_path / "list.csv"
    companies.write_text("SYMBOL,NAME OF COMPANY, SERIES, DATE OF LISTING, PAID UP VALUE, MARKET LOT, ISIN NUMBER, "
                         "FACE VALUE\nAAA,A Made Up Limited,EQ,06-OCT-2008,5,1,INE000A01010,5\n", encoding="utf-8")
    out = tmp_path / "out"
    result = builder.build(folder, actions, nifty, companies, out, say=lambda _t: None)
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    by = {r["symbol"]: r for r in summary["companies"]}
    assert set(by) == {"AAA", "BBB", "OLD"}                                    # the fund is left for later
    assert summary["counts"]["skipped_funds"] == 1
    assert by["AAA"]["name"] == "A Made Up Limited" and by["AAA"]["untrustedBreaks"] == 0
    assert by["AAA"]["change1"] is not None and by["AAA"]["change1"] > 0      # the bonus does not look like a fall
    assert by["BBB"]["untrustedBreaks"] == 1 and by["BBB"]["change1"] is None
    assert by["OLD"]["stillTrading"] is False
    page = json.loads((out / "companies" / "share_AAA.json").read_text(encoding="utf-8"))
    assert page["dividends"][0]["rupees"] == 2.0 and page["splitsAndBonuses"][0]["factor"] == 0.5
    assert page["chart"][0][1:] == [100.0, 100.0]
    bbb = json.loads((out / "companies" / "share_BBB.json").read_text(encoding="utf-8"))
    assert bbb["trustedFrom"] == "2025-03-03"
    assert result["summary"]["counts"]["untrusted_after_2024"] == 1
    text = builder.report(result)
    assert "Untrusted price breaks | 1 in 1 shares; 1 after 2024" in text
    assert not any(word in json.dumps(summary).lower() for word in ('"buy', '"sell', "recommend", "score", "rank"))


# ---------- refinements after the first real run (LONG_TERM_PLAN.md section 7) ----------

@pytest.mark.parametrize("line, expected", [
    ("Aannual General Meeting/Dividend - 1.40 Per Share", [1.4]),
    ("Dividend Rs - 12/- Per Share", [12.0]),
    ("Interim Dividend Rs  - Rs 2.50 Per Share", [2.5]),
    ("Annual General Meeting/Dividend - Re 0..30 Per Share", None),      # garbled amount: not read
    ("Interim Dividend", None),
    ("Annual General Meeting/Dividend - 2019", None),                      # a year is never taken as rupees
])
def test_loose_dividend_wording(line, expected):
    assert dividend_record.amounts(line) == expected


def test_a_small_rights_issue_is_shown_but_does_not_block_and_a_deep_one_does():
    small = history([100.0] * 5 + [97.0] * 5)
    found = facts.find_breaks(small, {5: facts.RECORDED_RIGHTS}, daily.nearest_ratio)
    assert [(b.kind, b.untrusted) for b in found] == [(facts.SMALL_RIGHTS, False)]
    deep = history([100.0] * 5 + [80.0] * 5)
    found = facts.find_breaks(deep, {5: facts.RECORDED_RIGHTS}, daily.nearest_ratio)
    assert [(b.kind, b.untrusted) for b in found] == [(facts.RECORDED_RIGHTS, True)]
    demerger = history([100.0] * 5 + [97.0] * 5)
    found = facts.find_breaks(demerger, {5: facts.RECORDED_BREAK}, daily.nearest_ratio)
    assert [(b.kind, b.untrusted) for b in found] == [(facts.RECORDED_BREAK, True)]


def test_rights_only_days_are_told_apart_from_demergers():
    class Made:
        name, days, blocked, unclear = "AAA", [0, 1, 2, 3], [1, 2], []
    sessions = [date(2024, 1, d) for d in (1, 2, 3, 4)]
    texts = {("AAA", sessions[1]): ["Rights 1:5 @ Premium Rs 26/-"], ("AAA", sessions[2]): ["Rights 1:5", "Demerger"]}
    assert builder.recorded_rows(Made, texts, sessions) == {1: facts.RECORDED_RIGHTS, 2: facts.RECORDED_BREAK}
