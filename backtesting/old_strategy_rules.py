"""
old_strategy_rules.py

WHAT IT DOES : The old tool's same-day strategy rules, rewritten, with one minute-by-minute trade replay.
WHY NEEDED   : The owner asked for the old strategies to be tested again, independently, on the new data.
CHANGE IT    : do not change a rule after seeing its result; add a new version and say so in the plan.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT for research only, tested with made-up prices. Nothing here is approved for trading.

The rules and pass marks are written in docs/OLD_STRATEGIES_TEST_PLAN.md. Only rules were taken from the old tool.
"""
import itertools
from datetime import datetime, time, timedelta
from typing import NamedTuple

from abhi_trader.strategies.opening_range_breakout import is_impossible
from trading_costs import round_trip_charges, worse_price

RUPEES_PER_TRADE = 30_000
CLOSE_AT = time(15, 15)
ENTRY_WAIT = timedelta(minutes=5)
VOLUME_DAYS = 20


class Facts(NamedTuple):
    symbol: str
    candles: list            # today's cleaned 1-minute candles, oldest first
    gap: float | None        # NSE official open against NSE previous close, as a share
    movement: float          # normal daily movement as a share of the previous close (earlier days only)
    volume_ratio: float | None     # first 30 minutes against the earlier normal; None until enough days are seen
    real_open: float | None = None  # NSE official open: the price of that day, before any later adjustment


class Order(NamedTuple):
    symbol: str
    buy: bool
    at: time                      # entry time
    stop: object = None           # a function of the entry price, or None
    target: object = None         # a function of the entry price, or None
    trail: bool = False           # the FIRE lock and trail


def bars15(candles: list) -> dict:
    """{bar number from 9:15: (open, high, low, close, volume)} from the good 1-minute candles."""
    bars = {}
    for c in candles:
        if is_impossible(c):
            continue
        number = ((c.time.hour * 60 + c.time.minute) - (9 * 60 + 15)) // 15
        if number not in bars:
            bars[number] = [c.open, c.high, c.low, c.close, c.volume]
        else:
            bar = bars[number]
            bar[1], bar[2], bar[3] = max(bar[1], c.high), min(bar[2], c.low), c.close
            bar[4] += c.volume
    return bars


def bar_time(number: int) -> time:
    minutes = 9 * 60 + 15 + 15 * number
    return time(minutes // 60, minutes % 60)


def replay(candles: list, order: Order):
    """(entry price, exit price) as shown on the chart, before slippage; None when there is no entry."""
    day = candles[0].time.date()
    start = datetime.combine(day, order.at, candles[0].time.tzinfo)
    good = [c for c in candles if c.time >= start and not is_impossible(c)]
    if not good or good[0].time - start >= ENTRY_WAIT or good[0].time.time() >= CLOSE_AT:
        return None
    side = 1 if order.buy else -1
    entry = good[0].open
    stop = order.stop(entry) if order.stop else None
    target = order.target(entry) if order.target else None
    if (stop is not None and side * (entry - stop) <= 0) or (target is not None and side * (target - entry) <= 0):
        return None
    best = 0.0
    for index, c in enumerate(good):
        if index and c.time.time() >= CLOSE_AT:
            return entry, c.open
        worst, favourable = (c.low, c.high) if order.buy else (c.high, c.low)
        if stop is not None:
            if index and side * (c.open - stop) <= 0:
                return entry, c.open
            if side * (worst - stop) <= 0:
                return entry, stop
        if target is not None and side * (favourable - target) >= 0:
            return entry, target
        if order.trail:                       # moves only after the candle has ended
            best = max(best, side * (favourable / entry - 1))
            levels = [stop]
            if best >= 0.02:
                levels.append(entry * (1 + side * 0.005))
            if best >= 0.025:
                levels.append(entry * (1 + side * (best - 0.025)))
            stop = max(levels) if order.buy else min(levels)
    return entry, good[-1].close


def net_shares(entry: float, exit_price: float, buy: bool, charges, slippage: float):
    """(before costs, after costs) as shares of the money in the trade; None if one share is too dear."""
    quantity = int(RUPEES_PER_TRADE // entry)
    if quantity < 1:
        return None
    side = 1 if buy else -1
    paid, got = worse_price(entry, buy, slippage), worse_price(exit_price, not buy, slippage)
    buy_value, sell_value = (paid, got) if buy else (got, paid)
    buy_value, sell_value = buy_value * quantity, sell_value * quantity
    profit = sell_value - buy_value - round_trip_charges(buy_value, sell_value, charges)
    return side * (exit_price / entry - 1), profit / (entry * quantity)


def _breakout(stock, bars, stop_kind, multiple, volume_needed, with_gap):
    if stock.volume_ratio is None or stock.volume_ratio < volume_needed or 0 not in bars or 1 not in bars:
        return None
    high, low = max(bars[0][1], bars[1][1]), min(bars[0][2], bars[1][2])
    for number in range(2, 11):
        if number not in bars:
            continue
        close = bars[number][3]
        side = 1 if close > high else -1 if close < low else 0
        if not side:
            continue
        if with_gap and (stock.gap is None or side * stock.gap <= 0):
            return None
        level = (low if side > 0 else high) if stop_kind == "far" else (high + low) / 2
        target = (lambda e: e + multiple * (e - level)) if multiple else None
        return Order(stock.symbol, side > 0, bar_time(number + 1), lambda e: level, target)
    return None


def _small_gap_fade(stock, bars, smallest, to_previous_close):
    if stock.gap is None or abs(stock.gap) < smallest or 0 not in bars or 1 not in bars:
        return None
    side = -1 if stock.gap > 0 else 1
    opened, close = bars[0][0], bars[1][3]
    if (side < 0 and close > opened * 1.002) or (side > 0 and close < opened * 0.998):
        return None
    extreme = max(bars[0][1], bars[1][1]) if side < 0 else min(bars[0][2], bars[1][2])
    previous = opened / (1 + stock.gap)             # yesterday's close on the same price scale as today's candles
    return Order(stock.symbol, side > 0, bar_time(2), lambda e: extreme,
                 (lambda e: previous) if to_previous_close else None)


def _big_move(stock, bars, entry_bar, size, volume_needed, follow, stop_size):
    if stock.volume_ratio is None or stock.volume_ratio < volume_needed or 0 not in bars or entry_bar - 1 not in bars:
        return None
    opened = bars[0][0]
    previous = opened / (1 + stock.gap) if stock.gap is not None else opened
    daily = stock.movement * previous
    move = (bars[entry_bar - 1][3] - opened) / daily if daily > 0 else 0.0
    if abs(move) < size:
        return None
    side = (1 if move > 0 else -1) * (1 if follow else -1)
    stop = (lambda e: e - side * stop_size * daily) if stop_size else None
    return Order(stock.symbol, side > 0, bar_time(entry_bar), stop)


def _first_rise(stock, bars):
    if 0 not in bars or 1 not in bars:
        return None
    opened = bars[0][0]
    previous = opened / (1 + stock.gap) if stock.gap is not None else opened
    daily = stock.movement * previous
    return Order(stock.symbol, True, bar_time(2)) if daily > 0 and (bars[1][3] - opened) / daily >= 1.5 else None


def _gap_down(stock, at):
    return Order(stock.symbol, True, at) if stock.gap is not None and stock.gap <= -0.03 else None


def _biggest_gaps(stocks, count, at, fire):
    chosen = [s for s in stocks if s.gap is not None and 0.04 <= abs(s.gap) < 0.20
              and (not fire or (s.real_open is not None and s.real_open >= 50))]
    orders = []
    for s in sorted(chosen, key=lambda s: (-abs(s.gap), s.symbol))[:count]:
        buy = s.gap < 0
        stop = (lambda e, side=1 if buy else -1: e * (1 - side * 0.035)) if fire else None
        orders.append(Order(s.symbol, buy, at, stop, None, fire))
    return orders


def versions() -> list:
    """[(group, name, tradable, function(stocks, bars by symbol) -> orders)]"""
    found = []

    def each(rule, *extra):
        return lambda stocks, bars: [o for o in (rule(s, bars[s.symbol], *extra) for s in stocks) if o]

    for stop, multiple, volume, with_gap in itertools.product(("middle", "far"), (None, 1.5, 3.0), (1.0, 2.0),
                                                              (False, True)):
        found.append(("30-minute breakout", f"stop {stop}, target {multiple or 'none'}, volume {volume:g}x, "
                      f"gap same way {'yes' if with_gap else 'no'}", True, each(_breakout, stop, multiple, volume, with_gap)))
    for smallest, to_close in itertools.product((0.008, 0.015), (True, False)):
        found.append(("small gap fade", f"gap {smallest:.1%}, target {'previous close' if to_close else 'none'}", True,
                      each(_small_gap_fade, smallest, to_close)))
    for entry_bar, size, volume, follow, stop in itertools.product((4, 10, 16), (0.5, 1.0, 1.5), (1.0, 2.0),
                                                                   (True, False), (None, 1.0)):
        found.append(("big move", f"{'follow' if follow else 'fade'} at {bar_time(entry_bar):%H:%M}, move {size:g}, "
                      f"volume {volume:g}x, stop {stop or 'none'}", True,
                      each(_big_move, entry_bar, size, volume, follow, stop)))
    found.append(("first 30-minute rise", "buy at 09:45", True, each(_first_rise)))
    for at, tradable in ((time(9, 30), True), (time(9, 15), False)):
        found.append(("gap down", f"buy at {at:%H:%M}", tradable,
                      lambda stocks, bars, at=at: [o for o in (_gap_down(s, at) for s in stocks) if o]))
    for name, count, fire in (("FIRE", 4, True), ("System E", 5, False), ("System H", 4, False)):
        for at, tradable in ((time(9, 17), True), (time(9, 15), False)):
            found.append(("large gap fade", f"{name} at {at:%H:%M}", tradable,
                          lambda stocks, bars, c=count, at=at, f=fire: _biggest_gaps(stocks, c, at, f)))
    return found


def run_day(stocks: list, all_versions: list, charges, slippages: tuple) -> list:
    """[(version number, buy, before costs, after normal costs, after higher costs)] for one day."""
    bars = {s.symbol: bars15(s.candles) for s in stocks}
    candles = {s.symbol: s.candles for s in stocks}
    results = []
    for number, (_group, _name, _tradable, rule) in enumerate(all_versions):
        for order in rule(stocks, bars):
            filled = replay(candles[order.symbol], order)
            if filled is None:
                continue
            normal = net_shares(*filled, order.buy, charges, slippages[0])
            if normal is None:
                continue
            higher = net_shares(*filled, order.buy, charges, slippages[1])
            results.append((number, order.buy, normal[0], normal[1], higher[1]))
    return results


def capital_return(days: list) -> dict:
    """`days` are (day, average share after costs of that day's trades), oldest first. Money is a fixed amount split
    equally over each day's trades: nothing borrowed, nothing compounded."""
    years, total, highest, fall = {}, 0.0, 0.0, 0.0
    for day, share in days:
        years[day.year] = years.get(day.year, 0.0) + share
        total += share
        highest = max(highest, total)
        fall = max(fall, highest - total)
    return {"years": years, "total": total, "fall": fall, "days": len(days)}


def judge(trades: list) -> dict:
    """`trades` are (year, before costs, after normal, after higher). Applies the written pass marks."""
    count = len(trades)
    if not count:
        return {"trades": 0, "gross": None, "net": None, "higher": None, "win": None, "years": {}, "rest": None,
                "passed": False}
    mean = lambda values: sum(values) / len(values)
    years = {}
    for year, _gross, net, _higher in trades:
        years.setdefault(year, []).append(net)
    years = {year: mean(values) for year, values in sorted(years.items())}
    nets = sorted(t[2] for t in trades)
    dropped = max(1, int(count * 0.05 + 0.999999))
    rest = sum(nets[:-dropped])
    result = {"trades": count, "gross": mean([t[1] for t in trades]), "net": mean([t[2] for t in trades]),
              "higher": mean([t[3] for t in trades]), "win": mean([1.0 if t[2] > 0 else 0.0 for t in trades]),
              "years": years, "rest": rest}
    result["passed"] = (count >= 200 and result["net"] > 0 and result["higher"] > 0 and rest > 0
                        and set(years) >= {2022, 2023, 2024} and all(v > 0 for v in years.values()))
    return result
