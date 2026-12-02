"""Checks the rebuilt old strategy rules with made-up prices, from single trades to the result page.
No result here says anything about real markets."""
from datetime import datetime, time, timedelta

import pytest

from abhi_trader.shared.clock import INDIA
from abhi_trader.sources.market_history import Candle
from test_full_run import ROOT, download, make_world                       # also puts the tool folders on the path

import old_strategy_rules as rules
import run_old_strategies_test as runner
from test_settings import load_test_settings

CHARGES = load_test_settings(ROOT / "config" / "orb_test.toml").charges


def at(minute):
    return datetime(2023, 3, 1, 9, 15, tzinfo=INDIA) + timedelta(minutes=minute)


def flat(minutes=375, price=100.0, changes=()):
    """A flat day; `changes` maps a minute to (open, high, low, close)."""
    changes = dict(changes)
    return [Candle(at(i), *changes.get(i, (price, price, price, price)), 100.0) for i in range(minutes)]


def order(buy=True, when=time(9, 45), stop=None, target=None, trail=False):
    return rules.Order("AAA", buy, when, stop, target, trail)


def test_entry_is_the_open_at_the_entry_time_and_the_day_closes_at_1515():
    day = flat(changes={30: (101, 101, 101, 101), 360: (105, 105, 105, 105)})
    assert rules.replay(day, order()) == (101, 105)


def test_the_stop_counts_first_and_a_jump_past_it_exits_at_that_open():
    both = flat(changes={40: (100, 110, 90, 100)})
    stop, target = (lambda e: e - 5), (lambda e: e + 5)
    assert rules.replay(both, order(stop=stop, target=target)) == (100, 95)
    jumped = flat(changes={40: (90, 91, 89, 90)})
    assert rules.replay(jumped, order(stop=stop)) == (100, 90)
    short = flat(changes={40: (100, 110, 90, 100)})
    assert rules.replay(short, order(buy=False, stop=lambda e: e + 5, target=lambda e: e - 5)) == (100, 105)


def test_a_trailing_stop_moves_only_after_the_candle_has_ended():
    day = flat(changes={40: (100, 103, 99.9, 103), 41: (103, 103, 103, 103), 42: (100, 100, 100, 100)})
    # candle 40 rose 3% and dipped: the old stop applies inside it; afterwards the stop is 0.5% above entry
    assert rules.replay(day, order(stop=lambda e: e * 0.965, trail=True)) == (100, 100)
    entry, exit_price = rules.replay(flat(changes={40: (100, 103, 100, 103), 41: (102, 102, 99, 99)}),
                                     order(stop=lambda e: e * 0.965, trail=True))
    assert exit_price == pytest.approx(100.5)


def test_no_entry_without_a_candle_near_the_entry_time():
    day = [c for c in flat() if not at(30) <= c.time < at(36)]
    assert rules.replay(day, order()) is None
    assert rules.replay(flat(20), order()) is None


def test_costs_make_a_flat_trade_lose_and_higher_slippage_lose_more():
    gross, normal = rules.net_shares(100, 100, True, CHARGES, 0.05)
    assert gross == 0 and normal < -0.001 and rules.net_shares(100, 100, True, CHARGES, 0.10)[1] < normal
    assert rules.net_shares(100, 99, False, CHARGES, 0.05)[0] == pytest.approx(0.01)
    assert rules.net_shares(40_000, 40_000, True, CHARGES, 0.05) is None


def stock(candles, gap=0.0, movement=0.02, volume=2.5, symbol="AAA", real_open=100.0):
    return rules.Facts(symbol, candles, gap, movement, volume, real_open)


def orders_of(group, name, *stocks):
    rule = next(v[3] for v in rules.versions() if v[0] == group and v[1] == name)
    return rule(list(stocks), {s.symbol: rules.bars15(s.candles) for s in stocks})


def test_there_are_105_tradable_versions_and_4_checks():
    all_versions = rules.versions()
    assert sum(v[2] for v in all_versions) == 105 and sum(not v[2] for v in all_versions) == 4
    assert len({(v[0], v[1]) for v in all_versions}) == len(all_versions)


def test_the_breakout_waits_for_a_15_minute_close_and_enters_next():
    day = flat(changes={50: (100, 102, 100, 102), 59: (102, 102, 102, 102)})
    found = orders_of("30-minute breakout", "stop far, target none, volume 2x, gap same way no", stock(day))
    assert [(o.buy, o.at) for o in found] == [(True, time(10, 15))]
    assert not orders_of("30-minute breakout", "stop far, target none, volume 2x, gap same way yes",
                         stock(day, gap=-0.01))
    assert not orders_of("30-minute breakout", "stop far, target none, volume 2x, gap same way no",
                         stock(day, volume=1.9))


def test_decisions_do_not_change_when_later_prices_change():
    """The trap found in an old result: a decision must not use prices after its entry time."""
    quiet = flat(changes={20: (100, 104, 100, 104), 29: (104, 104, 104, 104), 50: (104, 106, 104, 106)})
    for group, name, tradable, rule in rules.versions():
        if not tradable:
            continue
        for gap in (-0.05, 0.05):
            before = rule([stock(quiet, gap=gap)], {"AAA": rules.bars15(quiet)})
            for planned in before:
                cut = [c if c.time.time() < planned.at else c._replace(open=50, high=500, low=5, close=60)
                       for c in quiet]
                after = rule([stock(cut, gap=gap)], {"AAA": rules.bars15(cut)})
                assert [(o.buy, o.at) for o in after] == [(o.buy, o.at) for o in before], name


def test_gap_systems_take_the_biggest_gaps_against_the_gap():
    many = [stock(flat(), gap=g, symbol=f"S{i}") for i, g in enumerate((0.05, -0.12, 0.25, 0.03, 0.08, -0.06, 0.07))]
    found = orders_of("large gap fade", "FIRE at 09:17", *many)
    assert [(o.symbol, o.buy) for o in found] == [("S1", True), ("S4", False), ("S6", False), ("S5", True)]
    assert found[0].stop(100) == pytest.approx(96.5) and found[1].stop(100) == pytest.approx(103.5) and found[0].trail
    assert len(orders_of("large gap fade", "System E at 09:17", *many)) == 5


def test_the_fire_price_floor_uses_the_real_price_of_that_day():
    adjusted_cheap = stock(flat(price=20.0), gap=0.05, real_open=230.0)
    really_cheap = stock(flat(price=100.0), gap=0.05, real_open=40.0, symbol="BBB")
    assert [o.symbol for o in orders_of("large gap fade", "FIRE at 09:17", adjusted_cheap, really_cheap)] == ["AAA"]


def test_pass_marks_need_every_year_and_more_than_the_best_trades():
    good = [(year, 0.01, 0.008, 0.007) for year in (2022, 2023, 2024) for _ in range(100)]
    assert rules.judge(good)["passed"]
    assert not rules.judge(good[:199])["passed"]
    assert not rules.judge(good[:200] + [(2024, 0, -0.001, -0.002)] * 100)["passed"]
    lucky = [(year, 0, -0.001, -0.002) for year in (2022, 2023, 2024) for _ in range(99)]
    lucky += [(year, 0.5, 0.5, 0.5) for year in (2022, 2023, 2024)]
    assert rules.judge(lucky)["net"] > 0 and not rules.judge(lucky)["passed"]
    assert not rules.judge([])["passed"]


def test_return_on_capital_adds_daily_averages_without_compounding():
    days = [(datetime(2022, 1, 3).date(), 0.01), (datetime(2022, 1, 4).date(), -0.03),
            (datetime(2023, 1, 3).date(), 0.01)]
    found = rules.capital_return(days)
    assert found["total"] == pytest.approx(-0.01) and found["fall"] == pytest.approx(0.03)
    assert found["years"] == {2022: pytest.approx(-0.02), 2023: pytest.approx(0.01)}


def test_the_whole_retest_runs_on_a_made_up_download(tmp_path):
    places, days = make_world(tmp_path)
    download(places, days)
    result = runner.run(places, say=lambda s: None)
    assert result["sessions"] > 20 and len(result["trades"]) == len(result["versions"])
    page = (places.docs / "OLD_STRATEGIES_TEST_RESULT.md").read_text(encoding="utf-8")
    assert "of 105 tradable versions passed" in page and "could NOT really be traded" in page
    assert (places.results / "old_strategies_record.jsonl").exists() and "ROI 3 years" in page
    assert len((places.results / "old_strategies_daily.csv").read_text(encoding="utf-8").splitlines()) > 1
    assert not (places.history / "final_period").exists()
