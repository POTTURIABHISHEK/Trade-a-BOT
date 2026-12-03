"""Checks the long-term deciding factors (technical, fundamental, management calls, news) and the factor readout with
made-up prices, made-up results files, made-up transcripts and made-up headlines."""
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research_short"))
sys.path.insert(0, str(ROOT / "long_term"))
import call_factors as calls                                                # noqa: E402
import company_facts as facts                                               # noqa: E402
import factor_card                                                          # noqa: E402
import fundamental_factors as fund                                          # noqa: E402
import news_factors as news                                                 # noqa: E402
import technical_factors as tech                                            # noqa: E402

START = date(2018, 1, 1)


def history(closes, value=1e8, eq=None):
    days = [START + timedelta(days=i) for i in range(len(closes))]
    return facts.History(days, list(closes), list(closes), list(closes), list(closes), list(closes),
                         [value] * len(closes), eq or [True] * len(closes))


def nifty_for(h, rise_per_day=0.0):
    return facts.Nifty({d: 100 * (1 + rise_per_day) ** i for i, d in enumerate(h.days)})


def by_key(found):
    return {f["key"]: f for f in found}


# ---------- technical ----------

def test_a_steady_riser_ahead_of_a_flat_nifty_supports():
    h = history([100 * 1.001 ** i for i in range(1200)])
    f = by_key(tech.all_factors(h, [], nifty_for(h)))
    for key in ("trend", "momentum", "strength3", "fromHigh", "swing", "fall3", "liquidity", "restricted"):
        assert f[key]["side"] == tech.SUPPORTS, key
    assert factor_card.technical_strong(list(f.values())) is True


def test_a_steady_faller_is_against():
    h = history([100 * 0.997 ** i for i in range(1200)], value=1e6)
    f = by_key(tech.all_factors(h, [], nifty_for(h)))
    for key in ("trend", "momentum", "strength3", "fromHigh", "fall3", "liquidity"):
        assert f[key]["side"] == tech.AGAINST, key
    assert factor_card.technical_strong(list(f.values())) is False


def test_short_history_and_untrusted_breaks_are_not_known():
    h = history([100.0] * 100)
    f = by_key(tech.all_factors(h, [], nifty_for(h)))
    assert f["trend"]["side"] == f["momentum"]["side"] == f["strength3"]["side"] == tech.NOT_KNOWN
    assert factor_card.technical_strong(list(f.values())) is None
    h = history([100.0] * 1200)
    broken = [facts.Break(1100, h.days[1100], 0.5, facts.LOOKS_LIKE_SPLIT, True)]
    f = by_key(tech.all_factors(h, broken, nifty_for(h)))
    assert f["trend"]["side"] == f["fall3"]["side"] == tech.NOT_KNOWN
    assert f["liquidity"]["side"] == tech.SUPPORTS                 # traded value does not depend on price breaks


def test_factors_as_of_an_earlier_row_use_nothing_later():
    closes = [100 * 1.001 ** i for i in range(1150)] + [10.0] * 400      # a crash after row 1149
    h = history(closes)
    early = by_key(tech.all_factors(h, [], nifty_for(h), t=1149))
    assert early["trend"]["side"] == tech.SUPPORTS and early["fall3"]["value"] == 0.0


def test_restricted_days_count_against():
    eq = [True] * 1200
    eq[-3] = False
    h = history([100.0] * 1200, eq=eq)
    f = by_key(tech.all_factors(h, [], nifty_for(h)))
    assert f["restricted"]["side"] == tech.AGAINST and f["restricted"]["value"] == 1


# ---------- fundamental ----------

YEARS = ("year_end,filed_on,sales,operating_profit,interest,net_profit,eps,equity,total_debt,cash_from_operations,"
         "financial,source\n")


def write_results(folder, rows, holding=None):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "AAA_years.csv").write_text(YEARS + "".join(rows), encoding="utf-8")
    if holding is not None:
        (folder / "AAA_holding.csv").write_text("quarter_end,filed_on,promoter_pct,pledged_pct,source\n" +
                                                "".join(holding), encoding="utf-8")


def good_company(folder):
    rows = [f"{2015 + i}-03-31,{2015 + i}-05-20,{1000 * 1.15 ** i:.0f},{200 * 1.17 ** i:.0f},10,"
            f"{120 * 1.15 ** i:.0f},{12 * 1.15 ** i:.2f},{600 * 1.12 ** i:.0f},100,{130 * 1.15 ** i:.0f},no,test\n"
            for i in range(7)]
    holding = [f"{q},{q[:8]}21,{60 + i * 0.1:.1f},0,test\n" for i, q in enumerate(
        ["2020-03-31", "2020-06-30", "2020-09-30", "2020-12-31", "2021-03-31"])]
    write_results(folder, rows, holding)


def test_no_results_file_means_every_fundamental_is_not_known(tmp_path):
    found = fund.all_factors(tmp_path, "AAA", date(2024, 1, 1))
    assert len(found) == 10 and all(f["side"] == tech.NOT_KNOWN for f in found)
    assert fund.NO_FILE in found[0]["why"]


def test_a_growing_low_debt_company_supports(tmp_path):
    good_company(tmp_path)
    found = fund.all_factors(tmp_path, "AAA", date(2021, 6, 1), price_on=lambda d: 240.0, price_now=240.0)
    f = by_key(found)
    for key in ("sales3", "profit3", "roe", "debt", "margin", "cash", "interestCover", "promoter", "pledge"):
        assert f[key]["side"] == tech.SUPPORTS, key
    assert factor_card.fundamental_strong(found) is True


def test_results_filed_after_the_as_of_day_are_not_used(tmp_path):
    good_company(tmp_path)
    years = fund.read_years(tmp_path / "AAA_years.csv", date(2019, 1, 1))
    assert [y["year_end"].year for y in years] == [2015, 2016, 2017, 2018]
    assert by_key(fund.all_factors(tmp_path, "AAA", date(2017, 1, 1)))["sales3"]["side"] == tech.NOT_KNOWN


def test_a_loss_heavy_debt_and_pledge_are_against(tmp_path):
    rows = [f"{2017 + i}-03-31,{2017 + i}-05-20,1000,{100 - 40 * i},80,{50 - 40 * i},1,500,1000,10,no,test\n"
            for i in range(4)]
    holding = [f"2020-0{m}-28,2020-0{m}-28,{60 - m:.1f},25,test\n" for m in range(1, 6)]
    write_results(tmp_path, rows, holding)
    f = by_key(fund.all_factors(tmp_path, "AAA", date(2021, 1, 1)))
    assert f["profit3"]["side"] == f["debt"]["side"] == f["pledge"]["side"] == f["promoter"]["side"] == tech.AGAINST
    assert f["interestCover"]["side"] == tech.AGAINST and f["margin"]["side"] == tech.AGAINST


def test_debt_is_not_used_for_finance_companies(tmp_path):
    write_results(tmp_path, ["2023-03-31,2023-05-01,100,50,40,20,2,100,900,10,yes,test\n"])
    f = by_key(fund.all_factors(tmp_path, "AAA", date(2024, 1, 1)))
    assert f["debt"]["side"] == tech.NOT_KNOWN and "finance" in f["debt"]["why"]


# ---------- management calls ----------

def test_call_phrases_are_scored_and_quoted():
    s = calls.score("We see strong demand and record order inflow. Margin pressure remains a headwind. "
                    "We are not seeing any slowdown. We raised our guidance for the year.")
    assert s["positive"] == 3 and s["caution"] == 2                   # "not seeing any slowdown" is not counted
    assert s["raised"] and not s["cut"]
    assert s["tone"] == (3 - 2) / 5


def test_call_factors_from_saved_transcripts(tmp_path):
    folder = tmp_path / "AAA"
    folder.mkdir()
    (folder / "2024-05-10.txt").write_text("Demand is subdued. Margin pressure and a delay in orders.", encoding="utf-8")
    (folder / "2024-08-10.txt").write_text("Strong demand, record revenue, margin expansion. We have raised our "
                                           "guidance.", encoding="utf-8")
    (folder / "2024-11-10.txt").write_text("Future call, not yet held.", encoding="utf-8")
    f = by_key(calls.all_factors(folder, date(2024, 9, 1)))
    assert f["callTone"]["side"] == tech.SUPPORTS and f["callTone"]["quotes"]["positive"]
    assert f["callChange"]["side"] == tech.SUPPORTS
    assert f["guidance"]["side"] == tech.SUPPORTS
    assert "2024-08-10" in f["callTone"]["source"]


def test_old_or_missing_transcripts_are_not_known(tmp_path):
    assert all(f["side"] == tech.NOT_KNOWN for f in calls.all_factors(tmp_path / "NONE", date(2024, 1, 1)))
    folder = tmp_path / "AAA"
    folder.mkdir()
    (folder / "2023-01-10.txt").write_text("Strong demand.", encoding="utf-8")
    found = calls.all_factors(folder, date(2024, 1, 1))
    assert all(f["side"] == tech.NOT_KNOWN for f in found) and "200 days" in found[0]["why"]


def test_a_guidance_cut_is_against(tmp_path):
    folder = tmp_path / "AAA"
    folder.mkdir()
    (folder / "2024-08-10.txt").write_text("We have lowered our guidance due to weak demand.", encoding="utf-8")
    assert by_key(calls.all_factors(folder, date(2024, 9, 1)))["guidance"]["side"] == tech.AGAINST


# ---------- news ----------

def test_news_tone_and_warnings(tmp_path):
    path = tmp_path / "headlines.csv"
    path.write_text(
        "first_seen,published,source,kind,title,link,score,words,tags\n"
        "2026-11-01T10:00:00+05:30,,X,media,AAA wins big order,l,1.0,+wins,stock:AAA\n"
        "2026-11-02T10:00:00+05:30,,X,media,AAA profit jumps,l,1.0,+jumps,stock:AAA market\n"
        "2026-11-03T10:00:00+05:30,,X,media,AAA faces SEBI order on disclosures,l,-0.5,-faces,stock:AAA\n"
        "2026-12-05T10:00:00+05:30,,X,media,AAA later news,l,-1.0,,stock:AAA\n"
        "2026-11-03T10:00:00+05:30,,X,media,Market rises,l,1.0,,market\n", encoding="utf-8")
    items = news.read_headlines(path)
    assert set(items) == {"AAA"}
    f = by_key(news.all_factors(items["AAA"], date(2026, 12, 1)))
    assert f["newsTone"]["side"] == tech.SUPPORTS and abs(f["newsTone"]["value"] - 0.5) < 1e-9
    assert f["newsWarnings"]["side"] == tech.AGAINST
    assert by_key(news.all_factors([], date(2026, 12, 1)))["newsTone"]["side"] == tech.NOT_KNOWN


# ---------- readout ----------

def test_the_readout_groups_factors_and_never_gives_a_verdict():
    h = history([100 * 1.001 ** i for i in range(1200)])
    found = tech.all_factors(h, [], nifty_for(h)) + news.all_factors([], h.days[-1])
    c = factor_card.card(h.days[-1].isoformat(), found)
    assert [g["key"] for g in c["groups"]] == ["technical", "fundamental", "calls", "news"]
    assert c["groups"][0]["counts"][tech.SUPPORTS] == 8 and c["groups"][1]["factors"] == []
    assert c["verdict"] is None and "not passed" in c["verdictNote"]


# ---------- portfolio backtest ----------

def test_backtest_costs_and_growth():
    bt = pytest.importorskip("backtest_factors", reason="research/ is not on this PC")
    q = [date(2018, 3, 29), date(2018, 6, 29), date(2018, 9, 28)]
    ends = q[1:] + [date(2018, 12, 31)]
    picks = {q[0]: {"Draft rule": [("A", 0.10), ("B", 0.10)]},
             q[1]: {"Draft rule": [("A", 0.0), ("C", 0.0)]},       # half the money moved: sell B, buy C
             q[2]: {"Draft rule": []}}                            # nothing picked: cash
    rows = bt.run({"starts": q, "ends": ends, "picks": picks}, "Draft rule")
    assert abs(rows[0][2] - (0.10 - bt.COST)) < 1e-12              # first quarter: everything bought
    assert abs(rows[1][2] - (0.0 - bt.COST * 0.5 - bt.COST * 0.5)) < 1e-12
    assert rows[2][2] == 0.0 and rows[2][3] == 0
    nifty = [(s, e, 0.0, 0) for s, e in zip(q, ends)]
    s = bt.summary(rows, nifty, 2018, 2018)
    assert abs(s["growth"] - (1 + rows[0][2]) * (1 + rows[1][2])) < 1e-12
    assert s["ahead"] == 1 and s["worst"] < 0


def test_quarter_ends_are_the_last_market_day_of_each_quarter():
    bt = pytest.importorskip("backtest_factors", reason="research/ is not on this PC")
    days = [date(2017, 12, 28), date(2017, 12, 29), date(2018, 1, 1), date(2018, 3, 28), date(2018, 4, 2)]
    assert bt.quarter_ends(days) == [date(2017, 12, 29), date(2018, 3, 28)]


# ---------- strategy search ----------

def test_strategy_holding_stops_at_a_break_or_the_last_trade():
    import numpy as np
    import strategy_search as ss
    close = np.array([[100.0, 100.0], [110.0, 90.0], [120.0, np.nan], [50.0, np.nan]])
    seg = np.array([[0, 0], [0, 0], [0, 0], [1, 0]], dtype=np.int16)
    m = {"close": close, "seg": seg}
    assert abs(ss.hold_return(m, 0, 0, 3) - 0.20) < 1e-12        # sold at 120, before the untrusted break
    assert abs(ss.hold_return(m, 1, 0, 3) + 0.10) < 1e-12        # stopped trading at 90


def test_target_loop_prefers_meeting_both_targets_then_roi():
    tl = pytest.importorskip("target_loop", reason="research/ is not on this PC")
    hit = {"win": 0.92, "roi": 0.61}
    near = {"win": 0.99, "roi": 0.59}
    assert tl.better(hit, near) and not tl.better(near, hit)
    assert tl.better({"win": 0.95, "roi": 0.70}, hit)
    assert tl.better({"win": 0.80, "roi": 0.50}, {"win": 0.95, "roi": 0.10})   # closer to both
