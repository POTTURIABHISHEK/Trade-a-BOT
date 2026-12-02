"""Tries to break the path from a rule card to a suggestion. Every rule, price, cost and amount is made up."""
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from pathlib import Path
from types import SimpleNamespace

import pytest

from abhi_trader.orchestrator.make_suggestions import make_suggestions
from abhi_trader.portfolio.journal import Journal
from abhi_trader.risk.calculate_trade_size import Costs, loss_at_stop, quantity_for
from abhi_trader.risk.check_limits import DayState, Exposure, allowance, daily_room, verify_size
from abhi_trader.risk.confidence_levels import Definition, level_for
from abhi_trader.shared.clock import INDIA, ReplayClock
from abhi_trader.shared.database import open_database
from abhi_trader.shared.settings import load_settings
from abhi_trader.strategies.match_and_rank import Fact, check, match
from abhi_trader.strategies.strategy_registry import (APPROVED_FOLDER, Condition, RuleCard, RuleCardError,
                                                      load_registry)

ROOT = Path(__file__).resolve().parents[2]
REAL_SETTINGS = load_settings(ROOT / "config")
CAPPED = REAL_SETTINGS.risk.model_copy(update={"positions": REAL_SETTINGS.risk.positions.model_copy(
    update={"max_rupees_per_stock": 30000})})
SETTINGS = REAL_SETTINGS.model_copy(update={"risk": CAPPED})
NOW = datetime(2026, 12, 1, 10, 0, tzinfo=INDIA)
COSTS = Costs.from_text(brokerage_per_order_rupees="10", brokerage_percent="0.05", securities_tax_sell_percent="0.025",
                        exchange_percent="0.003", sebi_percent="0.0001", stamp_buy_percent="0.003", gst_percent="18",
                        slippage_percent_per_side="0.05")
PROVEN = (Definition("high", 100, 0.2), Definition("medium", 30, 0.05))


def card_data(name="breakout_buy", direction="buy", rank=1, **changes):
    data = dict(name=name, version="1", status="approved", source="made up for a test", direction=direction,
                rank=rank, use_from="09:20", use_until="14:45", suggestion_lives_seconds=120,
                approved_by_owner=True,
                required=[dict(fact="stock.relative_volume", test=">=", value=2.0)],
                block_if=[dict(fact="stock.bad_news", test="==", value=True)],
                plan=dict(entry_price_fact="stock.entry_level", stop_price_fact="stock.stop_level",
                          maximum_entry_distance_percent=0.2, target_in_risks=2.0, exit_rule="stop, target or 15:10"),
                evidence=dict(similar_trades=50, versions_tried=1, report="made-up.md", profit_per_rupee_risked=0.1))
    data.update(changes)
    return data


def approved(**changes) -> RuleCard:
    card = RuleCard.model_validate(card_data(**changes))
    return card.model_copy(update={"approved_fingerprint": card.fingerprint()})


def fact(value, known=-5, lives=60):
    return Fact(value, NOW + timedelta(seconds=known), NOW + timedelta(seconds=lives))


def stock_facts(buy=True, sector="steel", **changes):
    values = {"stock.relative_volume": 3.0, "stock.bad_news": False, "stock.data_usable": True,
              "stock.sector": sector, "stock.maximum_quantity": 10_000, "stock.price": "500.10",
              "stock.price_step": "0.05", "stock.entry_level": "500.00",
              "stock.stop_level": "494.00" if buy else "506.00"}
    if not buy:
        values["stock.price"] = "499.90"
    values.update({f"stock.{k}": v for k, v in changes.items()})
    return {name: fact(value) for name, value in values.items()}


def day(**changes):
    values = dict(day=NOW.date(), net_realised_today=D(0), account_value=D(60000), highest_account_value=D(60000),
                  available_cash=D(60000), open=(), new_trades_today=0, losing_trades_today=0,
                  trades_since_pause=0, stopped_out_today=frozenset(), paused_for_review=False)
    values.update(changes)
    return DayState(**values)


def market_reading(as_of=NOW, blockers=(), **values):
    return SimpleNamespace(as_of=as_of, blockers=blockers, factors={},
                           rule_values=lambda: {f"market.{k}": v for k, v in values.items()})


GOOD_MARKET = market_reading()


def decide(cards=None, facts=None, **more):
    registry = SimpleNamespace(usable=tuple(cards if cards is not None else [approved()]), not_usable={})
    values = dict(registry=registry, facts_by_symbol=facts if facts is not None else {"AAA": stock_facts()},
                  market=GOOD_MARKET, state=day(), costs=COSTS, settings=SETTINGS, stop_reason=None, now=NOW,
                  definitions=PROVEN)
    values.update(more)
    return make_suggestions(**values)


# ---------- rule cards ----------
def toml_card(path, data):
    def value(v):
        return ("true" if v else "false") if isinstance(v, bool) else f'"{v}"' if isinstance(v, str) else str(v)

    lines = [f"{k} = {value(v)}" for k, v in data.items() if not isinstance(v, (dict, list))]
    for key in ("required", "block_if"):
        for item in data[key]:
            lines += [f"[[{key}]]"] + [f"{k} = {value(v)}" for k, v in item.items()]
    for key in ("plan", "evidence"):
        lines += [f"[{key}]"] + [f"{k} = {value(v)}" for k, v in data[key].items()]
    path.write_text("\n".join(lines), encoding="utf-8")


def test_there_is_no_approved_rule_today_so_the_answer_is_no_trade():
    registry = load_registry(APPROVED_FOLDER)
    assert registry.usable == ()
    assert registry.not_usable == {"nifty_put_sell_2pct": "status is paper",        # 1 Dec 2026: only clear cards
                                   "nifty_put_sell_1pct": "status is tested",
                                   "nifty_quiet_up_put_spread_3pct_400": "status is tested",
                                   "nifty_narrow_range_put_spread_3pct_400": "status is tested",
                                   "nifty_rise_streak_put_spread_3pct_400": "status is tested",
                                   "nifty_midcap_leads_put_spread_3pct_400": "status is tested",
                                   "nifty_bank_leads_put_spread_3pct_400": "status is tested",
                                   "nifty_3_days_to_expiry_put_spread_3pct_400": "status is tested",
                                   "nifty_monday_put_spread_3pct_400": "status is tested",
                                   "nifty_uptrend_put_spread_3pct_400": "status is tested",
                                   "nifty_vix_12_16_put_spread_3pct_400": "status is tested",
                                   "nifty_many_at_high_put_spread_3pct_400": "status is tested",
                                   "nifty_vix_5day_fall_put_spread_3pct_400": "status is tested",
                                   "nifty_monthly_expiry_week_put_spread_3pct_400": "status is tested",
                                   "nifty_it_up_put_spread_3pct_400": "status is tested",
                                   "nifty_bearish_many_at_low_call_spread_3pct_400": "status is tested",
                                   "nifty_first_fall_put_spread_3pct_400": "status is tested",
                                   "nifty_leftover_mild_down_call_spread_1pct_400": "status is tested",
                                   "nifty_expiry_day_uptrend_call_spread_3pct_400": "status is tested",
                                   "nifty_leftover_narrow_range_iron_condor_put_1_5pct_300": "status is tested",
                                   "nifty_leftover_narrow_range_iron_condor_call_2_5pct_300": "status is tested",
                                   "nifty_leftover_calm_put_spread_4_5pct_400_third": "status is tested",
                                   "nifty_leftover_low_vix_put_spread_4pct_400_third": "status is tested",
                                   "nifty_expiry_day_after_up_put_spread_4_5pct_400": "status is tested",
                                   "nifty_expiry_day_after_down_call_spread_3pct_400": "status is tested",
                                   "nifty_call_sell_2pct": "status is paused"}
    decision = decide(registry=registry)
    assert decision.suggestions == () and "there is no approved rule" in decision.no_trade_reasons


def test_the_real_settings_also_block_because_the_stock_limit_is_not_set():
    assert any("limit for one stock" in r for r in decide(settings=REAL_SETTINGS).no_trade_reasons)


def test_only_an_unchanged_approved_card_is_usable(tmp_path):
    good = card_data()
    good["approved_fingerprint"] = RuleCard.model_validate(good).fingerprint()
    toml_card(tmp_path / "good.toml", good)
    changed = dict(good, name="changed", rank=2,
                   required=[dict(fact="stock.relative_volume", test=">=", value=1.0)])
    toml_card(tmp_path / "changed.toml", changed)
    for i, (name, change) in enumerate([("paused", {"status": "paused"}), ("unsigned", {"approved_by_owner": False})], 3):
        other = card_data(name=name, rank=i, **change)
        other["approved_fingerprint"] = RuleCard.model_validate(other).fingerprint()
        toml_card(tmp_path / f"{name}.toml", other)
    registry = load_registry(tmp_path)
    assert [c.name for c in registry.usable] == ["breakout_buy"]
    assert set(registry.not_usable) == {"changed", "paused", "unsigned"}


def test_a_broken_card_or_a_repeated_rank_stops_loading(tmp_path):
    for name in ("one", "two"):
        data = card_data(name=name)
        data["approved_fingerprint"] = RuleCard.model_validate(data).fingerprint()
        toml_card(tmp_path / f"{name}.toml", data)
    with pytest.raises(RuleCardError, match="rank"):
        load_registry(tmp_path)
    (tmp_path / "two.toml").write_text("nonsense =", encoding="utf-8")
    with pytest.raises(RuleCardError, match="two.toml"):
        load_registry(tmp_path)


# ---------- true, false, unknown ----------
@pytest.mark.parametrize("facts", [
    {}, {"x": fact(None)}, {"x": fact(5, known=1)}, {"x": fact(5, lives=0)}, {"x": fact(float("nan"))},
    {"x": fact("5")}, {"x": fact(True)},
])
@pytest.mark.parametrize("test_name", [">=", "!="])
def test_a_fact_that_cannot_be_used_is_unknown_even_for_not_equal(facts, test_name):
    assert check(Condition(fact="x", test=test_name, value=1), facts, NOW) is None


def test_unknown_never_matches_and_an_unknown_blocker_blocks():
    cards = [approved()]
    assert list(match(cards, {"AAA": stock_facts()}, NOW).chosen) == ["AAA"]
    for change in ({"relative_volume": None}, {"bad_news": None}, {"bad_news": True}, {"relative_volume": 1.9}):
        assert match(cards, {"AAA": stock_facts(**change)}, NOW).chosen == {}


def test_outside_the_rule_time_nothing_matches():
    late = NOW.replace(hour=14, minute=45)
    facts = {name: f._replace(valid_until=late + timedelta(hours=1)) for name, f in stock_facts().items()}
    assert match([approved()], {"AAA": facts}, late).chosen == {}


def test_buy_and_short_together_give_no_trade_and_same_side_gives_one():
    clash = match([approved(), approved(name="fade", direction="short", rank=2)], {"AAA": stock_facts()}, NOW)
    assert clash.chosen == {} and "no trade" in clash.rejected["AAA"][0]
    two = match([approved(name="second", rank=2), approved()], {"AAA": stock_facts()}, NOW)
    assert two.chosen["AAA"].name == "breakout_buy"


# ---------- size ----------
@pytest.mark.parametrize("direction, stop", [("buy", D("494")), ("short", D("506"))])
@pytest.mark.parametrize("risk", [D(50), D(150), D(300)])
def test_the_size_is_the_largest_that_fits(direction, stop, risk):
    q = quantity_for(direction, D(500), stop, risk, D(60000), D(60000), 10**6, COSTS)
    assert q > 0 and loss_at_stop(q, direction, D(500), stop, COSTS) <= risk
    if (q + 1) * 500 <= 60000:
        assert loss_at_stop(q + 1, direction, D(500), stop, COSTS) > risk
    assert q < risk / 6                      # charges and slippage make it smaller than price risk alone


def test_cash_cap_and_liquidity_each_limit_the_size():
    def q(cash=60000, cap=30000, liquid=10**6):
        return quantity_for("buy", D(500), D(499), D(300), D(cash), D(cap), liquid, COSTS)

    assert q(cash=2600) == 5 and q(cap=3600) == 7 and q(liquid=3) == 3 and q(cash=400) == 0 and q(cap=0) == 0


def test_a_stop_on_the_wrong_side_is_an_error_not_a_size():
    with pytest.raises(ValueError):
        quantity_for("buy", D(500), D(501), D(300), D(60000), D(30000), 10, COSTS)
    with pytest.raises(ValueError):
        loss_at_stop(1, "short", D(500), D(499), COSTS)


def test_the_second_look_catches_a_size_that_is_too_big():
    args = ("buy", D(500), D(494), D(150), D(60000), D(30000), 100, COSTS)
    assert verify_size(quantity_for(*args), *args) == []
    assert len(verify_size(200, *args)) == 4 and verify_size(0, *args)


# ---------- limits ----------
def allowed(level="medium", state=None, now=NOW, symbol="AAA", sector="steel", stop=None):
    return allowance(state or day(), level, symbol, sector, SETTINGS, now, stop)


def test_risk_by_confidence():
    assert allowed("high").risk == 300 and allowed("medium").risk == 150
    assert allowed("low").risk == 0 and allowed("unproven").risk == 0


@pytest.mark.parametrize("name", [n for n in DayState._fields if n != "day"])
def test_any_unknown_day_figure_blocks(name):
    result = allowed(state=day(**{name: None}))
    assert result.risk == 0 and name in result.blockers[0]


def exposure(symbol="BBB", sector="banks", risk=150, losing=0):
    return Exposure(symbol, sector, D(risk), D(losing), D(10000))


@pytest.mark.parametrize("changes, words", [
    (dict(state=day(day=date(2026, 11, 30))), "another day"),
    (dict(now=NOW.replace(hour=14, minute=45)), "time"),
    (dict(now=NOW.replace(hour=9, minute=14)), "time"),
    (dict(stop="pressed"), "Stop"),
    (dict(state=day(paused_for_review=True)), "review"),
    (dict(state=day(account_value=D(54000))), "fallen"),
    (dict(state=day(open=(exposure(), exposure("CCC", "autos")))), "open positions"),
    (dict(state=day(open=(exposure("AAA"),))), "already open"),
    (dict(state=day(open=(exposure(sector="steel"),))), "sector"),
    (dict(sector=""), "sector"),
    (dict(state=day(new_trades_today=3)), "most new trades"),
    (dict(state=day(stopped_out_today=frozenset({"AAA"}))), "stop today"),
    (dict(state=day(losing_trades_today=2)), "only a high"),
    (dict(level="high", state=day(losing_trades_today=2, trades_since_pause=1)), "already used"),
    (dict(state=day(net_realised_today=D(-900))), "daily loss"),
])
def test_each_limit_blocks(changes, words):
    result = allowed(**changes)
    assert result.risk == 0 and any(words in b for b in result.blockers), result.blockers


def test_one_more_high_trade_after_two_losses():
    assert allowed("high", day(losing_trades_today=2, net_realised_today=D(-400))).risk == 300


def test_the_daily_room_shrinks_with_losses_and_open_risk_and_profit_adds_nothing():
    assert daily_room(day(net_realised_today=D(2000)), SETTINGS) == 900
    assert daily_room(day(net_realised_today=D(-500), open=(exposure(losing=200),)), SETTINGS) == 200
    assert allowed("high", day(net_realised_today=D(-780))).risk == 120


def test_confidence_stays_unproven_until_the_numbers_are_approved():
    evidence = approved().evidence
    assert level_for(evidence) == "unproven" and level_for(evidence, PROVEN) == "medium"
    assert level_for(evidence.model_copy(update={"similar_trades": 0}), PROVEN) == "unproven"
    blocked = make_suggestions(registry=SimpleNamespace(usable=(approved(),)), facts_by_symbol={"AAA": stock_facts()},
                               market=GOOD_MARKET, state=day(), costs=COSTS, settings=SETTINGS, stop_reason=None,
                               now=NOW)
    assert blocked.suggestions == () and "unproven" in blocked.rejected["AAA"][0]


# ---------- the whole path ----------
def test_a_complete_match_gives_a_full_suggestion():
    (s,), blockers, rejected = decide()
    assert blockers == () and rejected == {}
    assert (s.symbol, s.direction, s.entry_limit, s.stop, s.confidence) == ("AAA", "buy", D("501.00"), D("494.00"), "medium")
    assert 0 < s.quantity and s.loss_at_stop <= 150 and s.target == D("515.00")
    assert s.expires_at == NOW + timedelta(seconds=120) and s.rule == "breakout_buy" and s.conditions_passed


def test_a_short_suggestion_is_the_mirror_image():
    (s,), _, _ = decide([approved(direction="short")], {"AAA": stock_facts(buy=False)})
    assert (s.entry_limit, s.stop, s.target) == (D("499.00"), D("506.00"), D("485.00"))


@pytest.mark.parametrize("change, words", [
    (dict(price="499.95"), "not been triggered"), (dict(price="501.05"), "too far"),
    (dict(stop_level="500.00"), "wrong side"), (dict(price_step=None), "not known"),
    (dict(maximum_quantity=None), "liquidity"), (dict(data_usable=None), "usable"),
    (dict(sector=None), "sector"), (dict(maximum_quantity=0), "not even one"),
])
def test_missing_or_bad_stock_facts_give_no_trade(change, words):
    decision = decide(facts={"AAA": stock_facts(**change)})
    assert decision.suggestions == () and words in decision.rejected["AAA"][0]


@pytest.mark.parametrize("changes", [
    dict(market=None), dict(market=market_reading(blockers=("stress is unknown",))),
    dict(market=market_reading(as_of=NOW - timedelta(minutes=20))),
    dict(market=market_reading(as_of=NOW + timedelta(seconds=1))),
    dict(state=None), dict(costs=None), dict(stop_reason="pressed"),
])
def test_a_failed_safety_check_blocks_everything(changes):
    decision = decide(**changes)
    assert decision.suggestions == () and decision.no_trade_reasons


def test_market_facts_come_only_from_the_market_reading():
    needs_bullish = approved(required=[dict(fact="market.direction", test="==", value="bullish")])
    spoofed = {"AAA": {**stock_facts(), "market.direction": fact("bullish")}}
    assert decide([needs_bullish], spoofed).suggestions == ()
    assert decide([needs_bullish], spoofed, market=market_reading(direction=None)).suggestions == ()
    assert decide([needs_bullish], spoofed, market=market_reading(direction="bearish")).suggestions == ()
    assert len(decide([needs_bullish], market=market_reading(direction="bullish")).suggestions) == 1


def test_a_suggestion_never_lasts_past_the_last_entry_time():
    late = NOW.replace(hour=14, minute=44, second=30)
    facts = {"AAA": {n: f._replace(known_at=late, valid_until=late + timedelta(minutes=5))
                     for n, f in stock_facts().items()}}
    (s,), _, _ = decide(facts=facts, now=late, market=market_reading(as_of=late))
    assert s.expires_at == late.replace(minute=45, second=0)


def test_waiting_suggestions_use_up_positions_sector_and_cash():
    facts = {name: stock_facts(sector=sector) for name, sector in
             [("AAA", "steel"), ("BBB", "steel"), ("CCC", "banks"), ("DDD", "autos")]}
    decision = decide(facts=facts)
    assert [s.symbol for s in decision.suggestions] == ["AAA", "CCC"]          # sector, then two open at most
    assert "sector" in decision.rejected["BBB"][0] and "open positions" in decision.rejected["DDD"][0]
    low_cash = decide(facts=facts, state=day(available_cash=D(13000)))
    assert sum(s.quantity * s.entry_limit for s in low_cash.suggestions) <= 13000


def test_waiting_suggestions_use_up_the_daily_loss_room():
    facts = {"AAA": stock_facts(), "CCC": stock_facts(sector="banks")}
    decision = decide(facts=facts, state=day(net_realised_today=D(-700)))
    assert sum(s.loss_at_stop for s in decision.suggestions) <= 200


def test_every_decision_is_recorded_with_what_was_known(tmp_path):
    journal = Journal(open_database(tmp_path / "journal.db"), ReplayClock(NOW))
    decide(journal=journal, run_id="r1")
    decide(journal=journal, run_id="r1", costs=None)
    first, second = journal.events("r1")
    assert first["details"]["suggestions"][0]["symbol"] == "AAA"
    assert first["details"]["facts"]["AAA"]["stock.price"][0] == "500.10"
    assert second["details"]["suggestions"] == [] and second["details"]["no_trade_reasons"]
    assert journal.problems() == []


OPTION = dict(underlying="NIFTY", strike_below_percent=2.0, protection_points=0, expiry="nearest_weekly",
              hold="to_expiry", lot_size=65)


def test_a_put_sell_card_needs_its_option_section_and_only_it_may_have_one():
    assert approved(direction="sell_put", option=OPTION).option.strike_below_percent == 2.0
    with pytest.raises(ValueError, match="sell_put"):
        RuleCard.model_validate(card_data(direction="sell_put"))
    with pytest.raises(ValueError, match="sell_put"):
        RuleCard.model_validate(card_data(direction="buy", option=OPTION))


def test_an_approved_option_card_never_becomes_a_share_suggestion():
    decision = decide([approved(direction="sell_put", option=OPTION)])
    assert decision.suggestions == ()


def test_sell_call_cards_need_the_strike_above_and_give_no_share_suggestion():
    call = {**OPTION, "strike_below_percent": None, "strike_above_percent": 2.0}
    assert approved(direction="sell_call", option=call).option.strike_above_percent == 2.0
    with pytest.raises(ValueError, match="sell_call"):
        RuleCard.model_validate(card_data(direction="sell_call", option=OPTION))      # put strike on a call card
    with pytest.raises(ValueError, match="sell_put"):
        RuleCard.model_validate(card_data(direction="sell_put", option=call))
    with pytest.raises(ValueError, match="sell_call"):
        RuleCard.model_validate(card_data(direction="sell_call"))                     # no [option] section
    assert decide([approved(direction="sell_call", option=call)]).suggestions == ()
