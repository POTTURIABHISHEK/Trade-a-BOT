"""Situation check (tools/situation_check.py): which tested situation fits now and its trade; paper only."""
import csv
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import situation_check as bs                                                     # noqa: E402
import live_day_check as live                                                  # noqa: E402

PREVIOUS = 20079.0
GOOD = {19650: 30.0, 18850: 3.0, 20450: 20.0, 20500: 12.0, 19850: 50.0, 19050: 5.0}   # premiums before slippage, NIFTY 20,100; 20,450 = call 1.5% above


@pytest.fixture
def places(tmp_path):
    p = live.Places(tmp_path)
    p.nifty.parent.mkdir(parents=True)
    days, day = [], date(2026, 11, 30)
    while len(days) < 80:
        if day.weekday() < 5:
            days.append(day)
        day -= timedelta(days=1)
    for path, value in ((p.nifty, lambda i: 20000 + i), (p.vix, lambda i: 17.0)):       # outside the VIX 12-16 situation
        with open(path, "w", newline="") as handle:
            w = csv.writer(handle)
            w.writerow(["datetime", "open", "high", "low", "close", "volume"])
            for i, d in enumerate(days[::-1]):
                v = value(i)
                w.writerow([d.isoformat(), v, v, v, v, 0])
    return p


def at(day, hour=15, minute=10):      # inside every card's entry window
    return datetime(2026, 12, day, hour, minute, tzinfo=live.INDIA)


def fake(prices):
    return lambda nifty, strike, now, expiry, vix, side="PE": prices.get(strike, 0.0)


from abhi_trader.strategies.strategy_registry import NOT_CLEAR_FOLDER                       # noqa: E402

# The mechanics are tested on every card, attached or detached; what is attached is tested separately.
ALL = sorted(bs.option_cards() + bs.option_cards(NOT_CLEAR_FOLDER, require_clear=False), key=lambda c: c.rank)


def cards():
    return {c.name: c for c in ALL}


NEW_911 = ("nifty_midcap_leads_put_spread_3pct_400", "nifty_bank_leads_put_spread_3pct_400",
           "nifty_3_days_to_expiry_put_spread_3pct_400", "nifty_monday_put_spread_3pct_400",
           "nifty_uptrend_put_spread_3pct_400", "nifty_vix_12_16_put_spread_3pct_400",
           "nifty_many_at_high_put_spread_3pct_400",                                       # round 13
           "nifty_vix_5day_fall_put_spread_3pct_400",                                      # round 14
           "nifty_monthly_expiry_week_put_spread_3pct_400",                                # round 16
           "nifty_it_up_put_spread_3pct_400",                                              # round 17
           "nifty_bearish_many_at_low_call_spread_3pct_400",                               # round 18 (bearish)
           "nifty_first_fall_put_spread_3pct_400",                                         # round 19 (bearish)
           "nifty_leftover_mild_down_call_spread_1pct_400",                                # round 28a (real dev)
           "nifty_expiry_day_uptrend_call_spread_3pct_400",                                # round 28b (expiry day)
           "nifty_leftover_narrow_range_iron_condor_put_1_5pct_300",                       # round 29a: condor,
           "nifty_leftover_narrow_range_iron_condor_call_2_5pct_300",                      # both halves or none
           "nifty_leftover_calm_put_spread_4_5pct_400_third",                              # round 30a
           "nifty_leftover_low_vix_put_spread_4pct_400_third",
           "nifty_expiry_day_after_up_put_spread_4_5pct_400",                              # round 30b
           "nifty_expiry_day_after_down_call_spread_3pct_400")
BULL = ("nifty_put_sell_2pct", "nifty_put_sell_1pct", "nifty_bull_put_spread_1pct_800",
        "nifty_bull_put_spread_2pct_800", "nifty_bull_put_spread_2pct_800_s2")
BEAR = "nifty_bear_call_spread_1_5pct_50"


def by_name(results):
    return {r["card"].name: r for r in results}


def run(places, call="bullish", expiry=date(2026, 12, 8), now=None, typed=None, prices=GOOD):
    return bs.check(places, call, 20100.0, 14.0, expiry, now or at(2), typed, cards=ALL, estimator=fake(prices))


BULLISH_ROW = {"counted": "yes", "result": "bullish", "nifty": 20100.0}


def test_only_clear_strategies_are_attached():
    attached = bs.option_cards()
    assert [c.name for c in attached] == ["nifty_put_sell_2pct", "nifty_put_sell_1pct",   # spread: climate test
                                          "nifty_quiet_up_put_spread_3pct_400",           # round 7: quiet up
                                          "nifty_narrow_range_put_spread_3pct_400",       # round 8
                                          "nifty_rise_streak_put_spread_3pct_400",
                                          *NEW_911]                                       # rounds 9-11
    assert all(c.evidence.real_price_clear and not c.approved_by_owner for c in attached)   # naked call: clear, paused
    assert [c.status for c in attached] == ["paper"] + ["tested"] * 24
    assert all((c.use_from.hour, c.use_until.minute) == (15, 25) for c in attached)        # entry near the close
    detached = bs.option_cards(NOT_CLEAR_FOLDER, require_clear=False)
    assert {c.name for c in detached} == {"nifty_bull_put_spread_2pct_800", "nifty_bull_put_spread_2pct_800_s2", BEAR,
                                          "nifty_bear_call_spread_2pct_500", "nifty_bull_put_spread_1pct_800"}
    assert not any(c.evidence.real_price_clear for c in detached)
    assert bs.option_cards(NOT_CLEAR_FOLDER) == []                               # never attached, whatever the status


def test_an_unclear_card_is_not_attached_even_if_approved(tmp_path):
    text = (NOT_CLEAR_FOLDER / "nifty_bull_put_spread_2pct_800.toml").read_text(encoding="utf-8")
    (tmp_path / "x.toml").write_text(text.replace('status = "tested"', 'status = "approved"'), encoding="utf-8")
    assert bs.option_cards(tmp_path) == []


def test_strikes_are_2_percent_below_rounded_down_to_50_and_800_lower():
    c = cards()
    assert bs.strikes(c["nifty_put_sell_2pct"], 20000.0) == (19600, None)
    assert bs.strikes(c["nifty_bull_put_spread_2pct_800"], 20100.0) == (19650, 18850)


def test_default_expiry_is_the_next_tuesday_after_today():
    assert bs.default_expiry(date(2026, 11, 30)) == date(2026, 12, 1)     # Monday -> tomorrow
    assert bs.default_expiry(date(2026, 12, 1)) == date(2026, 12, 8)      # Tuesday (expiry day) -> next week
    assert bs.default_expiry(date(2026, 12, 2)) == date(2026, 12, 8)
    assert bs.looks_like_expiry_day(date(2026, 12, 1)) and not bs.looks_like_expiry_day(date(2026, 12, 2))


def test_bullish_situations_never_enter_on_an_expiry_day(places):
    res = by_name(bs.check(places, "bullish", 20100.0, 14.0, date(2026, 12, 8), at(2), cards=ALL,
                           estimator=fake(GOOD), today_is_expiry=True))
    assert not any(res[n]["matches"] for n in ("nifty_put_sell_2pct", "nifty_put_sell_1pct", "nifty_bull_put_spread_1pct_800"))
    assert any("market.today_is_expiry == True" in p for p in res["nifty_put_sell_1pct"]["problems"])


def test_charges_match_the_backtest_formula():
    value = 20.0 * 65
    base = 10 + value * 0.0003503 + value * 0.000001
    assert bs.order_charges(20.0, "sell", 65) == pytest.approx(base + value * 0.001 + 0.18 * base)
    assert bs.order_charges(20.0, "buy", 65) == pytest.approx(base + value * 0.00003 + 0.18 * base)


def test_bullish_day_with_good_credit_matches_all_three(places):
    res = by_name(run(places))
    assert all(res[n]["matches"] for n in BULL) and not res[BEAR]["matches"]
    s3 = res["nifty_bull_put_spread_2pct_800"]
    assert (s3["sold_price"], s3["bought_price"]) == (29.0, 4.0)          # 1 point worse each leg
    expected = 25 * 65 - bs.order_charges(29, "sell", 65) - bs.order_charges(4, "buy", 65)
    assert s3["credit_after_charges"] == pytest.approx(expected, abs=0.01)
    assert s3["max_loss"] == pytest.approx(800 * 65 - expected, abs=0.01)
    assert res["nifty_put_sell_2pct"]["max_loss"] is None


def test_small_credit_fails_only_the_s3_card(places):
    res = by_name(run(places, prices={19650: 6.0, 18850: 1.0}))
    s3 = res["nifty_bull_put_spread_2pct_800"]
    assert not s3["matches"] and any("credit_after_charges >= 300" in p for p in s3["problems"])
    assert res["nifty_bull_put_spread_2pct_800_s2"]["matches"]


def test_not_a_bullish_call_matches_no_bullish_situation(places):
    for call in ("bearish", "sideways", "wait"):
        res = by_name(run(places, call=call))
        assert not any(res[n]["matches"] for n in BULL)
        assert res[BEAR]["matches"] == (call == "bearish")


def test_bearish_situation_is_a_capped_call_spread_1_5_percent_above(places):
    c = cards()[BEAR]
    assert bs.strikes(c, 20100.0) == (20450, 20500) and bs.kind(c) == "CE"
    r = by_name(run(places, call="bearish"))[BEAR]
    assert r["matches"] and (r["sold_price"], r["bought_price"]) == (19.0, 13.0)
    assert r["max_loss"] == pytest.approx(50 * 65 - r["credit_after_charges"], abs=0.01) and r["max_loss"] < 5000
    assert "sell the NIFTY call 1.5% above, buy the call 50 points higher" in bs.describe(c)


def test_the_uncapped_naked_call_is_paused_and_not_checked():
    assert "nifty_call_sell_2pct" not in cards()
    assert any(p.name == "nifty_call_sell_2pct.toml" for p in bs.APPROVED_FOLDER.glob("*.toml"))


def test_a_bearish_spread_paying_nothing_does_not_fit(places):
    r = by_name(run(places, call="bearish", prices={**GOOD, 20450: 14.0, 20500: 13.0}))[BEAR]
    assert not r["matches"]


def test_bearish_paper_entry_settles_as_a_call(places):
    row = {**BULLISH_ROW, "result": "bearish"}
    saved = bs.record(places, run(places, call="bearish"), row, 20100.0, 14.0, date(2026, 12, 8), at(2))
    assert [s["card"] for s in saved] == [BEAR]
    _type_close(places, "2026-12-08", 20750.0)                                # far above both calls
    r = bs.settle(places)[0]
    assert r["result"] == pytest.approx(float(r["credit_after_charges"]) - 50 * 65 - 0.00125 * 250 * 65, abs=0.01)
    assert r["result"] >= -5000


def test_bearish_day_stands_aside_and_records_the_watch_spread(places, monkeypatch):
    monkeypatch.setattr(bs, "estimate",                    # a lower put is cheaper: the put spread has a real credit
                        lambda nifty, strike, now, expiry, vix, side="PE": 20.0 if side == "CE" or strike >= 18900 else 5.0)
    asked = []
    # expiry day (1 Dec): Enter = yes; next expiry 8 Dec; two real call prices typed
    answers = iter(["6", str(PREVIOUS * 0.988), "8", "", "", "", "", "", "", "", "14", "", "", "", "", "21.5", "4.0",
                    "", "", "5"])
    # NIFTY, day high, Midcap / Bank / IT moves, shares at high / low (Enter), VIX, expiry day, next expiry, the one
    # after, the third, 2 call prices, then 2 put prices (Enter): on this expiry day only the round 30b expiry-day
    # put spread can fit (yesterday was up); cards blocked on expiry days are not asked
    now = [at(1, 11, 17)]

    def ask(q):
        asked.append(q)
        a = next(answers)
        if a == "8":
            now[0] = at(1, 15, 5)
        return a
    said = []
    live.menu(places, ask=ask, say=said.append, clock=lambda: now[0])
    text = "\n".join(said)
    assert sum(" CE now" in q for q in asked) == 2 and sum(" PE now" in q for q in asked) == 2   # expiry day after up
    assert "STAND ASIDE" in text and "blocked: do not trade if market.today_is_expiry == True" in text
    # expiry day: every card is blocked except the round 30b expiry-day card (yesterday was up)
    assert "Situation now: nifty_expiry_day_after_up_put_spread_4_5pct_400" in text
    assert "WATCH ONLY - NOT A SITUATION, NOT A TRADE" in text and "WATCH ENTRY SAVED" in text
    rows = live.read_rows(bs.setups_file(places))
    assert [(r["card"], r["card_status"], r["expiry"], r["price_source"]) for r in rows] == [
        ("nifty_expiry_day_after_up_put_spread_4_5pct_400", "tested", "2026-12-15", "estimate"),   # after next
        ("nifty_bear_call_spread_2pct_500", "watch", "2026-12-08", "typed real")]
    assert "nifty_bear_call_spread_2pct_500" in bs.page_section(places)


def test_expiry_more_than_a_week_away_is_blocked(places):
    assert not any(r["matches"] for r in run(places, expiry=date(2026, 12, 15)))


def test_outside_the_rule_time_matches_nothing(places):
    assert not any(r["matches"] for r in run(places, now=at(2, 9, 30)))
    assert not any(r["matches"] for r in run(places, now=at(2, 15, 26)))


def test_no_entry_on_an_expiry_day(places):
    res = by_name(run(places, expiry=date(2026, 12, 8), now=datetime(2026, 12, 8, 15, 10, tzinfo=live.INDIA)))
    assert not any(res[n]["matches"] for n in ("nifty_put_sell_2pct", "nifty_put_sell_1pct", "nifty_bull_put_spread_1pct_800"))


def test_a_worthless_sold_put_matches_nothing(places):
    assert not any(r["matches"] for r in run(places, prices={19650: 0.5, 18850: 0.05}))


def test_typed_real_prices_are_used_without_slippage(places):
    s3 = by_name(run(places, typed={("PE", 19650): 31.5, ("PE", 18850): 2.5}))["nifty_bull_put_spread_2pct_800"]
    assert (s3["sold_price"], s3["bought_price"], s3["price_source"]) == (31.5, 2.5, "typed real")


def test_bad_inputs_are_refused(places):
    with pytest.raises(live.Refused):
        bs.check(places, "bullish", 20100.0, 0.5, date(2026, 12, 8), at(2), estimator=fake(GOOD))
    with pytest.raises(live.Refused):
        run(places, expiry=date(2026, 11, 30))


def test_one_at_a_time_blocks_the_spreads_but_not_the_naked_put(places):
    assert len(bs.record(places, run(places), BULLISH_ROW, 20100.0, 14.0, date(2026, 12, 8), at(2))) == len(BULL)
    again = by_name(run(places, now=at(3)))
    assert not again["nifty_bull_put_spread_2pct_800"]["matches"]
    assert not again["nifty_bull_put_spread_2pct_800_s2"]["matches"]
    assert again["nifty_put_sell_2pct"]["matches"]
    later = by_name(run(places, expiry=date(2026, 12, 15), now=at(9)))
    assert later["nifty_bull_put_spread_2pct_800"]["matches"]              # the first spread has expired


def test_a_call_that_was_not_counted_is_not_saved(places):
    res = run(places)
    assert bs.record(places, res, {**BULLISH_ROW, "counted": "no"}, 20100.0, 14.0, date(2026, 12, 8), at(2)) == []
    assert "Not saved" in bs.explain(res, [])


def _type_close(places, day, close):
    live.append_row(places.typed, ("day", "open", "high", "low", "close", "vix_close", "typed_at"),
                    {"day": day, "open": close, "high": close, "low": close, "close": close, "vix_close": 14,
                     "typed_at": "x"})


def test_paper_entries_settle_at_the_expiry_close(places):
    bs.record(places, run(places), BULLISH_ROW, 20100.0, 14.0, date(2026, 12, 8), at(2))
    assert all(r["result"] is None for r in bs.settle(places))              # expiry not reached
    _type_close(places, "2026-12-08", 19000.0)                               # between the strikes
    s3 = {r["card"]: r for r in bs.settle(places)}["nifty_bull_put_spread_2pct_800"]
    assert s3["result"] == pytest.approx(float(s3["credit_after_charges"]) - 650 * 65, abs=0.01)
    _type_close(places, "2026-12-09", 25000.0)                               # later days do not change it
    assert {r["card"]: r for r in bs.settle(places)}["nifty_bull_put_spread_2pct_800"]["result"] == pytest.approx(s3["result"])
    page = bs.page_section(places)
    assert "won 0 (0%)" in page and "PAPER" in page


def test_a_crash_loses_at_most_the_protected_amount(places):
    bs.record(places, run(places), BULLISH_ROW, 20100.0, 14.0, date(2026, 12, 8), at(2))
    _type_close(places, "2026-12-08", 15000.0)
    got = {r["card"]: r for r in bs.settle(places)}
    s3 = got["nifty_bull_put_spread_2pct_800"]
    assert s3["result"] == pytest.approx(-float(s3["max_loss"]) - 0.00125 * 3850 * 65, abs=0.01)
    assert got["nifty_put_sell_2pct"]["result"] < -250_000                   # naked: no limit


def test_a_win_when_nifty_stays_above_the_sold_put(places):
    bs.record(places, run(places), BULLISH_ROW, 20100.0, 14.0, date(2026, 12, 8), at(2))
    _type_close(places, "2026-12-08", 20200.0)
    for r in bs.settle(places):
        assert r["result"] == pytest.approx(float(r["credit_after_charges"]))
    assert "won 1 (100%)" in bs.page_section(places)


def test_the_day_nature_check_no_longer_asks_about_setups(places):
    answers = iter(["6", str(PREVIOUS * 1.012), "5"])
    said = []
    live.menu(places, ask=lambda q: next(answers), say=said.append, clock=lambda: at(1, 11, 17))
    text = "\n".join(said)
    assert "CALL: BULLISH" in text and "SITUATION" not in text
    assert not bs.setups_file(places).exists()


def test_without_an_in_day_call_only_the_day_situations_can_fit(places, monkeypatch):
    monkeypatch.setattr(bs, "estimate", lambda nifty, strike, now, expiry, vix, side="PE": 40.0 if strike > 19200 else 4.0)
    asked = []
    # quiet up: +0.2% at 15:10 on Wed 2 Dec; no in-day call; next expiry 8 Dec, the one after 15 Dec
    answers = iter(["8", str(PREVIOUS * 1.002), "20150", "20100", "", "", "", "", "", "14", "", "", "", "", "", "", "", "", "", "", "", "", "5"])

    def ask(q):
        asked.append(q)
        return next(answers)
    said = []
    live.menu(places, ask=ask, say=said.append, clock=lambda: at(2, 15, 10))
    text = "\n".join(said)
    assert "No in-day call today" in text and "move today so far: +0.20%" in text
    assert "Day range so far: 0.25%" in text and "up closes in a row before today: 79" in text
    assert sum("2026-12-15" in q and " PE now" in q for q in asked) == 2           # the same two legs, asked once
    names = ("nifty_quiet_up_put_spread_3pct_400", "nifty_narrow_range_put_spread_3pct_400",
             "nifty_rise_streak_put_spread_3pct_400")
    assert all(f"[FITS] {n} " in text for n in names) and "Expiry: 2026-12-15." in text
    assert "ONE TRADE: " + ", ".join(names) in text and "take it ONCE" in text
    assert "[FITS] nifty_put_sell_2pct " not in text                                 # needs a bullish call
    rows = live.read_rows(bs.setups_file(places))
    assert [(r["card"], r["call"], r["expiry"], r["sold_strike"], r["bought_strike"]) for r in rows] == [
        (n, "none", "2026-12-15", "19500", "19100") for n in names]                   # 400-point wing (round W1)
    assert all(float(r["max_loss"]) <= 31500 for r in rows)


def test_day_facts(places):
    d = bs.day_facts(places, date(2026, 12, 2), 20100.0, day_high=20120.0, day_low=19990.0)
    assert d["market.move_percent"] == pytest.approx(0.105, abs=0.001)
    assert d["market.range_percent"] == pytest.approx(130 / 20079 * 100, abs=0.001)
    assert d["market.up_closes_before"] == 79
    assert bs.day_facts(places, date(2026, 12, 2), 20200.0, day_high=20120.0, day_low=19990.0)[
        "market.range_percent"] == pytest.approx(210 / 20079 * 100, abs=0.001)   # NIFTY now above the typed high
    assert bs.day_facts(places, date(2026, 12, 2), 20100.0)["market.range_percent"] is None


def test_narrow_range_and_rise_streak_need_their_facts(places):
    cards = {c.name: c for c in bs.option_cards()}
    prices = fake({19450: 40.0, 18950: 4.0, 19500: 40.0, 19000: 4.0})

    def fits(name, nifty, **day):
        return bs.check(places, "none", nifty, 14.0, date(2026, 12, 8), at(2), {}, cards=[cards[name]],
                        estimator=prices, prev_close=20079.0, **day)[0]["matches"]
    narrow = "nifty_narrow_range_put_spread_3pct_400"
    assert fits(narrow, 20079.0, day_high=20100.0, day_low=20000.0)                # 0.5%
    assert not fits(narrow, 20079.0, day_high=20200.0, day_low=20000.0)            # 1.0%
    assert not fits(narrow, 20079.0)                                               # range not known
    streak = "nifty_rise_streak_put_spread_3pct_400"
    assert fits(streak, 20090.0, up_closes=2) and not fits(streak, 20090.0, up_closes=1)
    assert not fits(streak, 20070.0, up_closes=5)                                  # down today


def test_quiet_up_needs_the_move_and_a_capped_loss(places):
    card = [c for c in bs.option_cards() if c.name == "nifty_quiet_up_put_spread_3pct_400"]
    prices = {19500: 40.0, 19100: 4.0}                                              # 400-point wing (round W1)

    def one(nifty, prev=20079.0, p=prices):
        return bs.check(places, "none", nifty, 14.0, date(2026, 12, 8), at(2), {}, cards=card,
                        estimator=fake(p), prev_close=prev)[0]
    assert one(20079.0 * 1.002)["matches"] and one(20079.0 * 1.002)["expiry"] == "2026-12-15"
    assert not one(20079.0 * 1.005)["matches"]                                      # +0.5%: not quiet
    assert not one(20079.0 * 1.0005)["matches"]                                     # +0.05%: sideways
    r = one(20079.0 * 1.002, p={19500: 5.0, 19100: 4.0})                            # no credit left after slippage
    assert not r["matches"] and any("credit after charges is not above zero" in p for p in r["problems"])
    assert one(20079.0 * 1.002, p={19500: 10.0, 19100: 4.0})["matches"]            # small credit: 400 x 65 is under the cap


def test_situation_check_in_the_menu(places, monkeypatch):
    monkeypatch.setattr(bs, "estimate", lambda nifty, strike, now, expiry, vix, side="PE": 40.0 if strike > 19500 else 4.0)
    answers = iter(["6", str(PREVIOUS * 1.012), "8", "", "", "", "", "", "", "", "14", "no", "2026-12-08", "", "", "", "", "", "", "9",
                    "5"])
    now = [at(1, 11, 17)]                                    # the call at 11:17; the situation check at 15:05

    def ask(q):
        a = next(answers)
        if a == "8":
            now[0] = at(1, 15, 5)
        return a
    said = []
    live.menu(places, ask=ask, say=said.append, clock=lambda: now[0])
    text = "\n".join(said)
    assert "Today's in-day call: BULLISH" in text and "[FITS] nifty_put_sell_2pct " in text
    assert "[FITS] nifty_put_sell_1pct " in text and "nifty_bull_put_spread_1pct_800" not in text
    assert "nifty_bull_put_spread_2pct" not in text                             # detached: not clear
    assert "WHEN today's in-day call == bullish" in text
    assert "PAPER ENTRY SAVED" in text and "Situation now: nifty_put_sell_2pct" in text
    assert [r["card"] for r in live.read_rows(bs.setups_file(places))] == [
        "nifty_put_sell_2pct", "nifty_put_sell_1pct", "nifty_rise_streak_put_spread_3pct_400"]
    assert "Situations, PAPER" in text


def _long_places(tmp_path, vix=14.0, days=210):
    p = live.Places(tmp_path)
    p.nifty.parent.mkdir(parents=True)
    out, day = [], date(2026, 12, 4)                       # history up to Fri 4 Dec
    while len(out) < days:
        if day.weekday() < 5:
            out.append(day)
        day -= timedelta(days=1)
    for path, value in ((p.nifty, lambda i: 20000 + i), (p.vix, lambda i: vix)):
        with open(path, "w", newline="") as handle:
            w = csv.writer(handle)
            w.writerow(["datetime", "open", "high", "low", "close", "volume"])
            for i, d in enumerate(out[::-1]):
                w.writerow([d.isoformat(), value(i), value(i), value(i), value(i), 0])
    return p


def test_rounds_9_to_11_situations(tmp_path):
    p = _long_places(tmp_path)
    cards = {c.name: c for c in bs.option_cards()}
    prev = 20209.0                                          # the last saved close
    monday = datetime(2026, 12, 7, 15, 10, tzinfo=live.INDIA)
    prices = fake({19600: 40.0, 19200: 4.0, 19100: 4.0})     # NIFTY 20,215: 3% below = 19,600

    def fits(name, now=monday, expiry=date(2026, 12, 8), nifty=20215.0, places=p, **more):
        return bs.check(places, "none", nifty, 14.0, expiry, now, {}, cards=[cards[name]], estimator=prices,
                        **more)[0]

    d = bs.day_facts(p, monday.date(), 20215.0, midcap_move=1.0, bank_move=0.2)
    assert d["market.weekday"] == "Monday" and d["market.previous_vix"] == 14.0
    assert d["market.above_50_day"] is True and d["market.above_200_day"] is True
    assert d["market.midcap_lead"] == pytest.approx(1.0 - (20215 / prev - 1) * 100, abs=0.001)
    assert bs.trading_days_to(date(2026, 12, 3), date(2026, 12, 8)) == 3        # Fri, Mon, Tue
    # Monday, uptrend and VIX 12-16 fit; the 3-days card needs Thursday 3 Dec with the 8 Dec expiry
    for name in ("nifty_monday_put_spread_3pct_400", "nifty_uptrend_put_spread_3pct_400",
                 "nifty_vix_12_16_put_spread_3pct_400"):
        r = fits(name)
        assert r["matches"], (name, r["problems"])
        assert (r["sold_strike"], r["bought_strike"], r["expiry"]) == (19600, 19200, "2026-12-08")
    assert not fits("nifty_3_days_to_expiry_put_spread_3pct_400")["matches"]
    assert not fits("nifty_monday_put_spread_3pct_400", now=monday + timedelta(days=1), expiry=date(2026, 12, 15))[
        "matches"]
    assert not fits("nifty_vix_12_16_put_spread_3pct_400", places=_long_places(tmp_path / "v", vix=17.0))["matches"]
    assert not fits("nifty_uptrend_put_spread_3pct_400", places=_long_places(tmp_path / "s", days=120))["matches"]
    # Midcap / Bank leads: expiry after next (15 Dec), need the index move typed or quoted
    m = "nifty_midcap_leads_put_spread_3pct_400"
    prices2 = fake({19600: 40.0, 19100: 4.0})
    assert bs.check(p, "none", 20215.0, 14.0, date(2026, 12, 8), monday, {}, cards=[cards[m]], estimator=prices2,
                    midcap_move=0.7)[0]["matches"]
    assert not bs.check(p, "none", 20215.0, 14.0, date(2026, 12, 8), monday, {}, cards=[cards[m]],
                        estimator=prices2, midcap_move=0.3)[0]["matches"]
    assert not bs.check(p, "none", 20215.0, 14.0, date(2026, 12, 8), monday, {}, cards=[cards[m]],
                        estimator=prices2)[0]["matches"]                         # move not known: no fit
    b = "nifty_bank_leads_put_spread_3pct_400"
    assert bs.check(p, "none", 20215.0, 14.0, date(2026, 12, 8), monday, {}, cards=[cards[b]], estimator=prices2,
                    bank_move=0.6)[0]["matches"]


def test_many_at_the_high_needs_half_the_large_shares(places):
    card = [c for c in bs.option_cards() if c.name == "nifty_many_at_high_put_spread_3pct_400"]
    prices = fake({19450: 40.0, 18950: 4.0})

    def fits(share):
        return bs.check(places, "none", 20100.0, 14.0, date(2026, 12, 8), at(2), {}, cards=card, estimator=prices,
                        large_at_high=share)[0]["matches"]
    assert fits(0.5) and fits(0.8) and not fits(0.4) and not fits(None)


def test_vix_5day_fall(tmp_path):
    p = _long_places(tmp_path, days=60)
    rows = live.read_rows(p.vix)
    for i, r in enumerate(rows[-6:]):                       # 20 -> 17 over the last 5 closes: -15%
        r["close"] = str(20.0 - (i and 3.0))
    with open(p.vix, "w", newline="") as handle:
        w = csv.DictWriter(handle, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    d = bs.day_facts(p, date(2026, 12, 7), 20100.0)
    assert d["market.vix_5day_change"] == pytest.approx(-15.0)
    card = [c for c in bs.option_cards() if c.name == "nifty_vix_5day_fall_put_spread_3pct_400"]
    r = bs.check(p, "none", 20100.0, 14.0, date(2026, 12, 8), datetime(2026, 12, 7, 15, 10, tzinfo=live.INDIA), {},
                 cards=card, estimator=fake({19450: 40.0, 18950: 4.0}))[0]
    assert r["matches"], r["problems"]
    assert bs.vix_5day_change([{"vix": 20.0}] * 3) is None


def test_monthly_expiry_week(places):
    assert bs.monthly_expiry_week(date(2026, 12, 29)) and not bs.monthly_expiry_week(date(2026, 12, 22))
    assert bs.monthly_expiry_week(date(2026, 12, 22), date(2027, 1, 5))        # typed: the 29th is a holiday
    card = [c for c in bs.option_cards() if c.name == "nifty_monthly_expiry_week_put_spread_3pct_400"]
    prices = fake({19450: 40.0, 18950: 4.0})
    now = datetime(2026, 12, 23, 15, 10, tzinfo=live.INDIA)

    def one(expiry):
        return bs.check(places, "none", 20100.0, 14.0, expiry, now, {}, cards=card, estimator=prices)[0]
    r = one(date(2026, 12, 29))
    assert r["matches"], r["problems"]
    assert r["expiry"] == "2027-01-05"                                           # next month's first weekly
    assert not one(date(2026, 12, 24))["matches"]                               # not the month's last expiry


def test_it_up_needs_the_it_move(places):
    card = [c for c in bs.option_cards() if c.name == "nifty_it_up_put_spread_3pct_400"]
    prices = fake({19450: 40.0, 19050: 4.0})

    def fits(move):
        return bs.check(places, "none", 20100.0, 14.0, date(2026, 12, 8), at(2), {}, cards=card, estimator=prices,
                        it_move=move)[0]["matches"]
    assert fits(1.2) and not fits(0.8) and not fits(None)


def test_bearish_many_at_the_low_sells_a_call_spread(places):
    card = [c for c in bs.option_cards() if c.name == "nifty_bearish_many_at_low_call_spread_3pct_400"]
    prices = fake({20600: 30.0, 21000: 4.0})                    # NIFTY 20,000 (-0.39%): 3% above = 20,600
    nifty = 20079.0 * (1 - 0.004)

    def one(nifty=nifty, low=0.6):
        return bs.check(places, "none", nifty, 14.0, date(2026, 12, 8), at(2), {}, cards=card, estimator=prices,
                        large_at_low=low)[0]
    r = one()
    assert r["matches"], r["problems"]
    assert (r["sold_strike"], r["bought_strike"], r["expiry"]) == (20600, 21000, "2026-12-15")
    assert not one(low=0.4)["matches"] and not one(low=None)["matches"]
    assert not one(nifty=20079.0 * 0.998)["matches"]                         # -0.2%: not a bearish day


def test_first_fall_after_up_closes(places):
    card = [c for c in bs.option_cards() if c.name == "nifty_first_fall_put_spread_3pct_400"]
    nifty = 20079.0 * 0.995                                     # -0.5%; 3% below = 19,350
    prices = fake({19350: 40.0, 18950: 4.0})

    def fits(up_closes, n=nifty):
        return bs.check(places, "none", n, 14.0, date(2026, 12, 8), at(2), {}, cards=card, estimator=prices,
                        up_closes=up_closes)[0]["matches"]
    assert fits(2) and fits(5) and not fits(1) and not fits(3, n=20079.0 * 0.998)


def test_leftover_mild_down_fits_only_when_no_other_situation_does(places):
    card = [c for c in bs.option_cards() if c.name == "nifty_leftover_mild_down_call_spread_1pct_400"]
    monday = at(7)
    nifty = 20079.0 * 0.998                                     # -0.2%; 1% above = 20,250, bought 20,650

    def run(prices, n=nifty):
        return bs.check(places, "none", n, 17.0, date(2026, 12, 8), monday, {}, cards=card, estimator=fake(prices))[0]
    alone = run({20250: 60.0, 20650: 5.0})
    assert alone["matches"], alone["problems"]
    assert (alone["sold_strike"], alone["bought_strike"], alone["expiry"]) == (20250, 20650, "2026-12-08")
    # the Monday put spread (3% below = 19,400 / 19,000) also gives a trade -> not a leftover day
    assert not run({20250: 60.0, 20650: 5.0, 19400: 40.0, 19000: 4.0})["matches"]
    assert not run({20250: 60.0, 20650: 5.0}, n=20079.0 * 0.995)["matches"]      # -0.5%: bearish, not mild down
    assert not run({20250: 60.0, 20650: 5.0}, n=20079.0 * 0.9995)["matches"]     # -0.05%: sideways


def test_expiry_day_uptrend_trades_the_next_expiry_only_on_an_expiry_day(tmp_path):
    p = _long_places(tmp_path)
    card = [c for c in bs.option_cards() if c.name == "nifty_expiry_day_uptrend_call_spread_3pct_400"]
    tuesday = datetime(2026, 12, 8, 15, 10, tzinfo=live.INDIA)
    prices = fake({20850: 40.0, 21250: 4.0})                    # NIFTY 20,215: 3% above = 20,850, bought 21,250

    def run(expiry_day, places=p):
        return bs.check(places, "none", 20215.0, 14.0, date(2026, 12, 15), tuesday, {}, cards=card,
                        estimator=prices, today_is_expiry=expiry_day)[0]
    r = run(True)
    assert r["matches"], r["problems"]
    assert (r["sold_strike"], r["bought_strike"], r["expiry"]) == (20850, 21250, "2026-12-15")
    assert not run(False)["matches"]                                              # only on an expiry day
    assert not run(True, places=_long_places(tmp_path / "s", days=120))["matches"]  # trend not known


def test_leftover_iron_condor_needs_both_halves_and_no_other_situation(places):
    names = ("nifty_leftover_narrow_range_iron_condor_put_1_5pct_300",
             "nifty_leftover_narrow_range_iron_condor_call_2_5pct_300")
    card = [c for c in bs.option_cards() if c.name in names]
    wed = at(2)
    nifty = 20079.0 * 1.0005                                    # +0.05%: put 1.5% below = 19,750 / 19,450,
    both = {19750: 30.0, 19450: 8.0, 20600: 25.0, 20300: 0.0, 20900: 6.0,   # call 2.5% above = 20,600 / 20,900
            19050: 7.0}                                         # trade A (19,450 / 19,050) has no credit: it does not fit

    def run(prices, high=20100.0, low=20000.0):
        return bs.check(places, "none", nifty, 17.0, date(2026, 12, 8), wed, {}, cards=card, estimator=fake(prices),
                        day_high=high, day_low=low)
    rs = run(both)
    assert [r["matches"] for r in rs] == [True, True], [r["problems"] for r in rs]
    assert [(r["sold_strike"], r["bought_strike"]) for r in rs] == [(19750, 19450), (20600, 20900)]
    one = run({19750: 30.0, 19450: 8.0, 19050: 7.0})            # the call half has no price -> neither half
    assert [r["matches"] for r in one] == [False, False]
    assert any("other half" in p for p in one[0]["problems"])
    assert [r["matches"] for r in run(both, high=20200.0, low=19990.0)] == [False, False]   # range 1.05%: not narrow
    other = run({k: v for k, v in both.items() if k != 19050})  # trade A now has a credit and fits: the condor waits
    assert [r["matches"] for r in other] == [False, False]
    assert any("no_other_situation_trades" in p for p in other[0]["problems"])


def test_third_expiry_and_yesterday_move(places):
    cards = {c.name: c for c in bs.option_cards()}
    third = cards["nifty_leftover_calm_put_spread_4_5pct_400_third"]
    assert bs.card_expiry(third, date(2026, 12, 8), date(2026, 12, 15), date(2026, 12, 22)) == date(2026, 12, 22)
    assert bs.card_expiry(third, date(2026, 12, 8)) == date(2026, 12, 22)                   # weekly guess
    d = bs.day_facts(places, date(2026, 12, 2), 20100.0)
    assert d["market.yesterday_move"] == pytest.approx((20079 / 20078 - 1) * 100, abs=0.001)
    # calm leftover day: put 4.5% below 20,089 = 19,150, bought 18,750, on the third expiry
    nifty = 20079.0 * 1.0005
    r = bs.check(places, "none", nifty, 17.0, date(2026, 12, 8), at(2), {}, cards=[third],
                 estimator=fake({19150: 30.0, 18750: 8.0}), second_expiry=date(2026, 12, 15),
                 third_expiry=date(2026, 12, 22))[0]
    assert r["matches"], r["problems"]
    assert (r["sold_strike"], r["bought_strike"], r["expiry"]) == (19150, 18750, "2026-12-22")


def test_expiry_day_after_up_and_down(places):
    cards = {c.name: c for c in bs.option_cards()}
    up = cards["nifty_expiry_day_after_up_put_spread_4_5pct_400"]
    down = cards["nifty_expiry_day_after_down_call_spread_3pct_400"]
    tuesday = at(8)                                              # history rises every day: yesterday was UP
    nifty = 20079.0                                              # put 4.5% below = 19,150 / 18,750
    prices = fake({19150: 30.0, 18750: 8.0, 20700: 30.0, 21100: 8.0})   # call 3% above = 20,700 / 21,100

    def run(card, expiry_day=True):
        return bs.check(places, "none", nifty, 17.0, date(2026, 12, 15), tuesday, {}, cards=[card], estimator=prices,
                        second_expiry=date(2026, 12, 22), today_is_expiry=expiry_day)[0]
    r = run(up)
    assert r["matches"], r["problems"]
    assert (r["sold_strike"], r["bought_strike"], r["expiry"]) == (19150, 18750, "2026-12-22")   # after next
    assert not run(up, expiry_day=False)["matches"]
    assert not run(down)["matches"]                              # yesterday was not a down day


def test_trading_days_to_expiry_skip_market_holidays(places):
    christmas = {date(2026, 12, 25)}
    assert bs.trading_days_to(date(2026, 12, 23), date(2026, 12, 29)) == 4              # Thu, Fri, Mon, Tue
    assert bs.trading_days_to(date(2026, 12, 23), date(2026, 12, 29), christmas) == 3   # Fri 25 Dec is closed
    assert date(2026, 12, 25) in bs.market_holidays()                                    # config/market_holidays.toml
    live.record_holiday(places, date(2026, 12, 2), "test", at(3))
    assert date(2026, 12, 2) in bs.market_holidays(places)                               # found by the live tool too
