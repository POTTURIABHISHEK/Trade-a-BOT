"""Stage 6 drills with the pretend broker: duplicates, partial fills, double exits, lost replies, restarts and
the open-trade watch. Nothing here connects to a broker; every price is made up."""
from datetime import datetime, time, timedelta
from decimal import Decimal as D
from pathlib import Path

import pytest

from abhi_trader.execution.order_manager import EntryBlocked, OrderManager, OrdersNotAllowed
from abhi_trader.execution.reconcile_with_broker import check_at_start, differences
from abhi_trader.execution.simulated_broker import SimulatedBroker
from abhi_trader.orchestrator.safe_start import safe_start
from abhi_trader.orchestrator.stop_control import StopControl
from abhi_trader.portfolio.journal import Journal
from abhi_trader.position_guard.exit_rules import News, OpenTrade, Price, decide_exit, move_stop
from abhi_trader.position_guard.watch_open_trades import watch
from abhi_trader.shared.clock import INDIA, ReplayClock
from abhi_trader.shared.database import open_database
from abhi_trader.shared.settings import load_settings

SETTINGS = load_settings(Path(__file__).resolve().parents[2] / "config")
START = datetime(2026, 12, 1, 10, 0, tzinfo=INDIA)


class World:
    def __init__(self, folder, direction="buy"):
        self.folder, self.clock, self.broker = folder, ReplayClock(START), SimulatedBroker()
        self.stop = StopControl(folder, self.clock)
        self.direction = direction
        self.start()

    def start(self, per_minute=5, per_day=3):
        """A program start. Used again for a restart: same records, same broker."""
        self.database = open_database(self.folder / "journal.sqlite")
        self.journal = Journal(self.database, self.clock)
        self.manager = OrderManager(self.journal, self.broker, self.stop, self.clock, "run",
                                    max_entries_per_minute=per_minute, max_entries_per_day=per_day)
        self.report = safe_start(self.journal, self.stop, "run", "code", check_at_start(self.manager))
        self.manager.allow_entries(self.report)

    def restart(self):
        self.database.close()
        self.start()

    def enter(self, intent="e1", symbol="AAA", quantity=10):
        limit = "101" if self.direction == "buy" else "99"
        return self.manager.place_entry(intent, symbol, self.direction, quantity, limit)

    def fill(self, price, shares=None, symbol="AAA"):
        self.broker.price_moves(symbol, D(price), shares)
        return self.manager.sync()

    def protect(self, stop=None, symbol="AAA"):
        buy = self.direction == "buy"
        return self.manager.protect(symbol, stop or ("95" if buy else "105"), "90" if buy else "110")

    def held(self, symbol="AAA"):
        return self.broker.positions().get(symbol, 0)

    def working(self, order_type=None):
        return [o for o in self.broker.book if o["status"] == "open" and order_type in (None, o["order_type"])]


@pytest.fixture
def world(tmp_path):
    return World(tmp_path)


def filled_and_protected(world, quantity=10):
    world.enter(quantity=quantity)
    world.fill("100")
    assert world.protect().ok


def test_only_the_pretend_broker_is_accepted(world):
    class Real(SimulatedBroker):
        pass
    for broker in (Real(), object()):
        with pytest.raises(OrdersNotAllowed):
            OrderManager(world.journal, broker, world.stop, world.clock, "r", max_entries_per_minute=1,
                         max_entries_per_day=1)


# ---------- entries ----------
def test_a_repeated_request_sends_one_order(world):
    assert world.enter() == "accepted"
    assert world.enter() == "accepted"
    world.restart()
    assert world.enter() == "accepted" and len(world.broker.book) == 1


def test_a_second_order_for_the_same_stock_is_blocked(world):
    world.enter()
    with pytest.raises(EntryBlocked, match="already"):
        world.enter("e2")
    world.fill("100")
    with pytest.raises(EntryBlocked, match="already"):
        world.enter("e3")


@pytest.mark.parametrize("fault", ["lose_next_reply", "drop_next_order"])
def test_a_lost_reply_is_never_resent_and_blocks_new_entries(world, fault):
    setattr(world.broker, fault, True)
    assert world.enter() == "unknown"
    sent = len(world.broker.book)
    assert world.enter() in ("unknown", "accepted") and len(world.broker.book) == sent
    if fault == "drop_next_order":
        with pytest.raises(EntryBlocked):
            world.enter("e2", "BBB")
        world.restart()
        assert not world.report.start_checks_passed and len(world.broker.book) == 0
        with pytest.raises(PermissionError):
            world.manager.confirm_never_received("e1", "yes")
        world.manager.confirm_never_received("e1", "NOT AT BROKER")
        world.restart()
        assert world.report.start_checks_passed
    else:
        world.manager.sync()                       # the broker shows it, so it is known again
        assert world.journal.order("e1")["state"] == "accepted"


def test_stop_and_a_failed_start_block_entries(world):
    world.stop.stop("pressed")
    with pytest.raises(EntryBlocked, match="Stop"):
        world.enter()
    world.stop.resume("checked", "RESUME")
    world.broker.offline = True
    world.restart()
    world.broker.offline = False
    with pytest.raises(EntryBlocked, match="start checks"):
        world.enter()
    assert world.broker.book == []


def test_runaway_entries_are_limited(tmp_path):
    world = World(tmp_path)
    world.database.close()
    world.start(per_minute=2, per_day=3)
    world.enter("a", "AAA")
    world.enter("b", "BBB")
    with pytest.raises(EntryBlocked, match="minute"):
        world.enter("c", "CCC")
    world.clock.advance(61)
    world.enter("c", "CCC")
    world.clock.advance(61)
    with pytest.raises(EntryBlocked, match="today"):
        world.enter("d", "DDD")


# ---------- partial fills and protection ----------
@pytest.mark.parametrize("direction", ["buy", "short"])
def test_each_partial_fill_is_covered_by_a_stop_without_removing_the_first(tmp_path, direction):
    world = World(tmp_path, direction)
    sign = 1 if direction == "buy" else -1
    world.enter()
    world.fill("100", shares=4)
    assert world.protect().ok and [o["quantity"] for o in world.working("STOP")] == [4]
    first = world.working("STOP")[0]["client_id"]
    world.fill("100", shares=6)
    assert world.protect().ok and world.held() == 10 * sign
    assert [o["quantity"] for o in world.working("STOP")] == [4, 6]
    assert world.working("STOP")[0]["client_id"] == first
    assert world.protect().ok and len(world.working("STOP")) == 2          # asking again adds nothing
    world.fill("94" if direction == "buy" else "106")                       # the stop is hit
    assert world.held() == 0 and world.working() == []
    assert differences(world.journal, world.broker) == []


def test_a_stop_that_fills_while_part_of_the_entry_waits_cancels_the_rest(world):
    world.enter()
    world.fill("100", shares=4)
    world.protect()
    stop_order = world.working("STOP")[0]
    order = next(o for o in world.broker.book if o["client_id"] == stop_order["client_id"])
    world.broker._fill(order, 4, D("95"))                  # the stop fills first
    assert world.protect().ok
    assert world.held() == 0 and world.working() == []
    assert differences(world.journal, world.broker) == []


def test_a_later_trade_in_the_same_stock_keeps_its_unfilled_entry(world):
    filled_and_protected(world)
    world.manager.close_position("AAA", "99")
    world.fill("99")
    world.clock.advance(61)
    world.enter("e2")
    world.fill("100", shares=4)
    assert world.protect().ok
    assert sorted((o["order_type"], o["quantity"]) for o in world.working()) == [("LIMIT", 10), ("STOP", 4)]


def test_a_rejected_stop_closes_the_trade(world):
    world.enter()
    world.fill("100")
    world.broker.reject_purposes = {"STOP"}
    result = world.protect()
    assert not result.ok and "REJECTED" in result.message
    assert [(o["order_type"], o["side"], o["quantity"]) for o in world.working()] == [("PRICE_CAPPED", "SELL", 10)]
    world.fill("99")
    assert world.held() == 0


def test_a_lost_stop_reply_never_sends_a_second_stop(world):
    world.enter()
    world.fill("100")
    world.broker.drop_next_order = True
    assert not world.protect().ok
    for _ in range(2):
        result = world.protect()
        assert not result.ok and "unknown" in result.message
    assert world.working("STOP") == []


def test_a_stop_may_tighten_but_never_loosen(world):
    filled_and_protected(world)
    assert not world.protect("94").ok
    assert [str(o["trigger_price"]) for o in world.working("STOP")] == ["95"]
    assert world.protect("97").ok
    assert [str(o["trigger_price"]) for o in world.working("STOP")] == ["97"] and world.held() == 10


# ---------- one exit, never two ----------
def test_the_stop_is_cancelled_before_the_exit_and_only_one_exit_exists(world):
    filled_and_protected(world)
    assert world.manager.close_position("AAA", "99").ok
    assert world.working("STOP") == [] and len(world.working("PRICE_CAPPED")) == 1
    again = world.manager.close_position("AAA", "99")
    assert not again.ok and "already" in again.message and len(world.working()) == 1
    world.protect()
    assert len(world.working()) == 1                       # no stop is added beside a working exit
    world.fill("99")
    world.fill("80")
    assert world.held() == 0


def test_a_stop_that_fills_during_its_cancel_means_no_exit_is_sent(world):
    filled_and_protected(world)
    world.broker.fill_on_cancel = True
    result = world.manager.close_position("AAA", "99")
    assert result.ok and "no shares" in result.message
    assert world.held() == 0 and world.working() == []


def test_an_unconfirmed_stop_cancel_means_no_exit_is_sent(world):
    filled_and_protected(world)
    world.broker.fail_cancel = True
    result = world.manager.close_position("AAA", "99")
    assert not result.ok and "not confirmed" in result.message
    assert [o["order_type"] for o in world.working()] == ["STOP"]
    world.broker.fail_cancel = False
    assert world.manager.close_position("AAA", "99").ok          # it reads the broker again first
    assert [o["order_type"] for o in world.working()] == ["PRICE_CAPPED"]


def test_a_partly_filled_stop_with_a_lost_cancel_can_still_be_closed(world):
    filled_and_protected(world)
    world.fill("95", shares=3)
    world.broker.fail_cancel = True
    assert not world.manager.close_position("AAA", "94").ok
    world.broker.fail_cancel = False
    assert world.manager.close_position("AAA", "94").ok
    assert [(o["order_type"], o["quantity"]) for o in world.working()] == [("PRICE_CAPPED", 7)]
    world.fill("94")
    assert world.held() == 0 and world.journal.problems() == []


def test_if_the_share_counts_disagree_nothing_is_sent_and_the_stop_stays(world):
    filled_and_protected(world)
    world.broker.place("typed-by-hand", "AAA", "SELL", 10, "LIMIT", "90")
    hand = world.broker.book[-1]
    world.broker._fill(hand, 10, D("99"))                  # sold by hand in the broker's app
    before = len(world.broker.book)
    for result in (world.manager.close_position("AAA", "99"), world.protect("96")):
        assert not result.ok and "broker shows 0" in result.message
    assert len(world.broker.book) == before and [o["order_type"] for o in world.working()] == ["STOP"]


def test_a_rejected_exit_puts_the_stop_back(world):
    filled_and_protected(world)
    world.broker.reject_purposes = {"PRICE_CAPPED"}
    result = world.manager.close_position("AAA", "99")
    assert not result.ok and [o["order_type"] for o in world.working()] == ["STOP"]


def test_a_lost_exit_reply_is_not_followed_by_a_second_exit(world):
    filled_and_protected(world)
    world.broker.drop_next_order = True
    assert not world.manager.close_position("AAA", "99").ok
    result = world.manager.close_position("AAA", "98")
    assert not result.ok and "unknown" in result.message and world.working() == []


def test_an_exit_that_did_not_fill_is_replaced_for_what_is_left(world):
    filled_and_protected(world)
    world.manager.close_position("AAA", "99")
    world.fill("99", shares=3)
    assert world.manager.reprice_exit("AAA", "97").ok
    assert [o["quantity"] for o in world.working()] == [7]
    world.fill("97")
    assert world.held() == 0


def test_an_unreachable_broker_says_so_and_sends_nothing(world):
    filled_and_protected(world)
    world.broker.offline = True
    for result in (world.manager.close_position("AAA", "99"), world.protect()):
        assert not result.ok and "reached" in result.message
    world.broker.offline = False
    assert [o["order_type"] for o in world.working()] == ["STOP"]


def test_stop_button_cancels_unfilled_entries_and_still_allows_exits(world):
    world.enter()
    world.fill("100", shares=4)
    world.protect()
    world.stop.stop("pressed")
    assert world.manager.cancel_unfilled_entries() == []
    assert world.manager.close_position("AAA", "99").ok
    world.fill("99")
    assert world.held() == 0 and world.working() == []


# ---------- restart ----------
def test_a_restart_learns_what_filled_while_it_was_off(world):
    filled_and_protected(world)
    world.database.close()
    world.broker.price_moves("AAA", D("94"))             # the stop fills while the program is off
    world.start()
    assert world.report.start_checks_passed and world.manager.position("AAA") == 0
    assert world.journal.problems() == []


def test_an_order_unknown_to_us_blocks_the_start(world):
    world.broker.place("typed-by-hand", "ZZZ", "BUY", 1, "LIMIT", "10")
    world.restart()
    assert any("do not know" in b for b in world.report.blockers)
    with pytest.raises(EntryBlocked):
        world.enter()


# ---------- watching open trades ----------
LONG = OpenTrade("AAA", "buy", 10, D(100), D(95), D(110))
SHORT = OpenTrade("BBB", "short", 10, D(100), D(105), D(90))


def price(value, age=0, now=START):
    return Price(D(str(value)), now - timedelta(seconds=age))


def decide(trade, p, now=START, news=None):
    return decide_exit(trade, p, now, time(15, 10), 5, news).action


@pytest.mark.parametrize("trade, stop, target, middle", [(LONG, 95, 110, 101), (SHORT, 105, 90, 99)])
def test_stop_target_and_hold(trade, stop, target, middle):
    assert decide(trade, price(stop)) == "exit" and decide(trade, price(target)) == "exit"
    assert decide(trade, price(middle)) == "hold"


def test_old_or_missing_prices_are_unknown_but_time_exits_still_happen():
    assert decide(LONG, None) == "unknown" and decide(LONG, price(90, age=60)) == "unknown"
    assert decide(LONG, price(101, age=-3)) == "unknown"
    late = START.replace(hour=15, minute=10)
    assert decide(LONG, None, now=late) == "exit"
    limited = LONG._replace(close_after=START)
    assert decide(limited, None) == "exit"


@pytest.mark.parametrize("news, action", [
    (News(True, True, True), "exit"), (News(True, True, False), "hold"), (News(True, True, None), "hold"),
    (News(None, True, True), "hold"), (News(True, False, True), "hold"),
])
def test_news_closes_only_when_reliable_against_and_confirmed(news, action):
    assert decide(LONG, price(101), news=news) == action


def test_the_stop_never_waits_for_news():
    assert decide(LONG, price(95), news=News(None, None, None)) == "exit"


def test_stop_moves_only_towards_less_risk():
    assert move_stop(LONG, D(98), D(104)).stop == D(98)
    assert move_stop(SHORT, D(102), D(96)).stop == D(102)
    for trade, new, now_price in ((LONG, 94, 104), (SHORT, 106, 96), (LONG, 105, 104), (SHORT, 95, 96)):
        with pytest.raises(ValueError):
            move_stop(trade, D(new), D(now_price))


def test_the_watch_lists_exits_first_warns_at_half_loss_and_survives_a_broken_trade():
    broken = LONG._replace(symbol="BAD", direction="sideways")
    sliding, hit = LONG._replace(symbol="SLIDE"), LONG._replace(symbol="HIT")
    advice = watch([sliding, broken, hit], {"SLIDE": price("97.5"), "HIT": price(94), "BAD": price(101)},
                   START, SETTINGS)
    assert [(a.symbol, a.action) for a in advice] == [("HIT", "exit"), ("BAD", "unknown"), ("SLIDE", "hold")]
    assert "half" in advice[2].warnings[0]
    no_price = watch([sliding], {}, START, SETTINGS)[0]
    assert no_price.urgent and "yourself" in no_price.warnings[0]
