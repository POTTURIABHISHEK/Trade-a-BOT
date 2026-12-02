"""
situation_check.py

WHAT IT DOES : The situation check, kept apart from the day-nature checks. Each option rule card (direction
               "sell_put", not removed) describes one SITUATION: the facts that must be true (for example "today's
               in-day call is bullish, the nearest expiry is within 7 days, the credit after charges is Rs 300+, no
               spread of this kind is open") and the trade that goes with it. The check reads today's in-day call
               (made separately with option 6), takes NIFTY / VIX / expiry / option prices, and says which situation
               fits now, the trade's exact strikes, the credit and the most it can lose, and why the others do not
               fit. A fitting situation is saved as a PAPER entry (data/live_day_check/option_setups.csv) and settled
               at expiry from the saved closes.
WHY NEEDED   : The owner asked the tool to recognise "this is the situation, so this is the trade", without mixing it
               into the day-nature check. Paper entries with typed real prices are the live evidence the backtests
               (estimated prices) could not give.
CHANGE IT    : a new situation = a new card in src/abhi_trader/strategies/approved/ that passed
               tools/real_price_check.py (evidence.real_price_clear = true); others stay in strategies/not_clear/. Pricing and charges here match
               tools/bullish_loop.py.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT. Paper only: no suggestion with money, no order, no connection. Cards are "paper" (owner, 1 Dec 2026).
RUN          : "Live Day Check.bat", option 8 (situation check) and option 9 (score the paper situations)
"""
import math
import sys
import tomllib
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src")]

import live_day_check as live                                                 # noqa: E402
from abhi_trader.strategies.match_and_rank import Fact, why_not              # noqa: E402
from abhi_trader.strategies.match_and_rank import check as condition_holds     # noqa: E402
from abhi_trader.strategies.strategy_registry import APPROVED_FOLDER, NOT_CLEAR_FOLDER, RuleCard  # noqa: E402

RULES_VERSION = "situations-1"
SLIP_POINTS = 1.0                  # an estimated price is made 1 point worse per leg, as in the backtests
YEAR_MINUTES = 252 * 375
EXPIRY_WEEKDAY = 1                 # NIFTY weekly expiry: Tuesday (Monday when Tuesday is a holiday: type it)
FIELDS = ("day", "time", "rules_version", "card", "card_status", "call", "nifty", "vix", "expiry", "sold_strike",
          "bought_strike", "sold_price", "bought_price", "price_source", "credit_after_charges", "max_loss", "lot")
DAY_NOTE = {   # what the tests say about each day type (docs/BULLISH_95_ROUND2.md, docs/BEARISH_ROUND4.md)
    "bullish": ("Bullish days: two clear situations (real prices, docs/REAL_PRICE_CHECK.md and "
                "docs/SITUATIONS_REAL_RESULT.md). Enter 15:00-15:25. A loss, when it comes, is large (Rs 25,000-40,000)."),
    "bearish": ("Bearish days (docs/CLIMATE_TEST_RESULT.md rounds 18-19): one clear bearish trade, the call spread "
                "3% / 400 on the expiry after next when half the 48 large shares sit at their day low; and after 2+ up "
                "closes, the FIRST FALL takes the put spread 3% / 400 (nearest expiry). The put "
                "spreads of VIX 12-16 and monthly-expiry week also held on bearish days. Otherwise STAND ASIDE."),
    "sideways": ("Sideways days: no sideways-only situation (rounds 4-7, 20-21; condors, spreads, bought options all "
                 "failed). The day situations below (uptrend, VIX 12-16, narrow range, ...) still apply: on 92% of "
                 "sideways days their day condition held, but a trade was taken on only 32% (credit / loss cap). "
                 "If none fits: STAND ASIDE."),
}
MOVE_NOTE = ("Day situations (any in-day call; docs/CLIMATE_TEST_RESULT.md rounds 7-12). Trade A, put spread 3% / 500 "
             "on the expiry after next: QUIET UP, NARROW RANGE, RISE STREAK, MIDCAP LEADS, BANK LEADS, MANY AT THE HIGH, VIX 5-DAY FALL, MONTHLY-EXPIRY WEEK. Trade B, put "
             "spread 3% / 400 on the nearest expiry: 3 DAYS BEFORE EXPIRY, MONDAY, UPTREND, VIX 12-16, IT UP 1%+. Loss capped at "
             "Rs 31,500. Several fitting situations with the same trade are ONE trade. LEFTOVER situations "
             "(rounds 28-30; only when nothing above fits): mild down -> call spread 1% / 400; narrow range -> iron "
             "condor (both halves); calm or VIX under 13 -> put spread 4-4.5% on the THIRD expiry. EXPIRY DAY "
             "(entered on it, never today's contracts): uptrend or after a down day -> call spread 3% / 400 next "
             "expiry; after an up day -> put spread 4.5% / 400 after next. If none fits: STAND ASIDE.")
WATCH = ("nifty_bear_call_spread_2pct_500",)   # NOT clear, not attached: paper-recorded as WATCH ONLY for live evidence
YESTERDAY = "market.yesterday_move"
OTHERS = "market.no_other_situation_trades"   # round 28: true when no OTHER situation card fits today
CONDOR = "nifty_leftover_narrow_range_iron_condor"   # round 29: an iron condor = these two spread cards, BOTH or none
PAIRS = {f"{CONDOR}_put_1_5pct_300": CONDOR, f"{CONDOR}_call_2_5pct_300": CONDOR}
PLAIN = {OTHERS: "no other situation gives a trade today", YESTERDAY: "NIFTY's move yesterday (%)", "market.large_shares_at_low": "share of the 48 large shares within 0.5% of their day low",
         "market.it_move": "Nifty IT's move today so far (%)", "market.monthly_expiry_week": "the nearest expiry is the last of its month", "market.vix_5day_change": "India VIX's 5-day change (%)", "market.large_shares_at_high": "share of the 48 large shares within 0.5% of their day high",
         "market.weekday": "today's weekday", "market.previous_vix": "India VIX's previous close",
         "market.above_50_day": "previous close above its 50-day average",
         "market.above_200_day": "previous close above its 200-day average",
         "market.midcap_lead": "Midcap 100's move minus NIFTY's move (% points)",
         "market.bank_lead": "Nifty Bank's move minus NIFTY's move (% points)",
         "market.trading_days_to_expiry": "trading days to the expiry",
         "market.move_percent": "NIFTY's move today so far (%)", "market.range_percent": "today's high - low so far (% of the previous close)",
         "market.up_closes_before": "up closes in a row before today", "option.max_loss": "the most the trade can lose (Rs)",
         "market.today_is_expiry": "today is a NIFTY expiry day", "market.in_day_call": "today's in-day call", "market.days_to_expiry": "days to the nearest expiry",
         "option.credit_after_charges": "credit after charges (Rs)",
         "account.open_option_positions": "open trades of this situation"}


def setups_file(places: live.Places) -> Path:
    return places.calls.parent / "option_setups.csv"


def option_cards(folder: Path = APPROVED_FOLDER, require_clear: bool = True) -> list:
    """The attached situations. Owner (1 Dec 2026): never attach a strategy that is not clear, so a card must have
    passed the real-price check (evidence.real_price_clear) and not be removed or paused."""
    cards = [RuleCard.model_validate(tomllib.loads(p.read_text(encoding="utf-8"))) for p in sorted(Path(folder).glob("*.toml"))]
    return sorted((c for c in cards if c.option is not None and c.status not in ("removed", "paused")
                   and (c.evidence.real_price_clear or not require_clear)), key=lambda c: c.rank)


def known_cards() -> list:
    """Every option card ever attached (approved folder and not_clear), whatever its status: to settle old entries."""
    return [RuleCard.model_validate(tomllib.loads(p.read_text(encoding="utf-8")))
            for f in (APPROVED_FOLDER, NOT_CLEAR_FOLDER) for p in sorted(Path(f).glob("*.toml"))]


def describe(card) -> str:
    """The situation in plain words, from the card's own conditions."""
    when = [f"{PLAIN.get(c.fact, c.fact)} {c.test} {c.value}" for c in card.required]
    when += [f"NOT {PLAIN.get(c.fact, c.fact)} {c.test} {c.value}" for c in card.block_if]
    o = card.option
    if is_call(card):
        trade = f"sell the NIFTY call {o.strike_above_percent}% above"
        trade += f", buy the call {o.protection_points} points higher" if o.protection_points else " (no protection)"
    else:
        trade = f"sell the NIFTY put {o.strike_below_percent}% below"
        trade += f", buy the put {o.protection_points} points lower" if o.protection_points else " (no protection)"
    hold = "the weekly expiry after the nearest one" if o.expiry == "second_weekly" else "the nearest weekly expiry"
    return (f"WHEN {'; '.join(when)}; between {card.use_from:%H:%M} and {card.use_until:%H:%M}"
            f"  ->  {trade}, hold to {hold}.")


def default_expiry(day: date) -> date:
    """The next expiry weekday strictly after `day`: no situation enters with today's expiry."""
    return day + timedelta(days=(EXPIRY_WEEKDAY - day.weekday()) % 7 or 7)


def card_expiry(card, nearest: date, second: date = None, third: date = None) -> date:
    """The expiry this card trades: the nearest one after today, or the one after it (typed, else next expiry weekday)."""
    if card.option.expiry == "nearest_weekly":
        return nearest
    second = second or default_expiry(nearest)
    if card.option.expiry == "third_weekly":                 # round 30: the third expiry after today
        return third or default_expiry(second)
    return second


def uses_call(card) -> bool:
    """Does the situation need today's in-day call? Move situations do not."""
    return any(c.fact == "market.in_day_call" for c in card.required + card.block_if)


def previous_close(places, today: date):
    """The last saved NIFTY close before today, or None."""
    days = [b for b in live.history(places) if b["day"] < today.isoformat()]
    return days[-1]["close"] if days else None


def up_closes_before(places, today: date):
    """How many closes in a row before today were up (each above the one before), or None without 3 saved days."""
    closes = [b["close"] for b in live.history(places) if b["day"] < today.isoformat()]
    if len(closes) < 3:
        return None
    n = 0
    while n + 1 < len(closes) and closes[-1 - n] > closes[-2 - n]:
        n += 1
    return n


def day_facts(places, today: date, nifty: float, prev_close=None, day_high=None, day_low=None, up_closes=None,
              midcap_move=None, bank_move=None, large_at_high=None, it_move=None, large_at_low=None) -> dict:
    """The day's facts known at 15:05: move, range (needs the day's high and low), the run of up closes, the weekday,
    the previous VIX, the 50 / 200-day trend, and how much Midcap 100 / Bank moved more than NIFTY (moves in %)."""
    bars = [b for b in live.history(places) if b["day"] < today.isoformat()]
    closes = [b["close"] for b in bars]
    prev_close = prev_close if prev_close is not None else (closes[-1] if closes else None)
    move = round((nifty / prev_close - 1) * 100, 3) if prev_close else None
    out = {"market.move_percent": move,
           "market.range_percent": None,
           "market.up_closes_before": up_closes if up_closes is not None else up_closes_before(places, today),
           "market.weekday": today.strftime("%A"),
           "market.previous_vix": bars[-1]["vix"] if bars and bars[-1]["vix"] is not None else None,
           "market.above_50_day": closes[-1] > sum(closes[-50:]) / 50 if len(closes) >= 50 else None,
           "market.above_200_day": closes[-1] > sum(closes[-200:]) / 200 if len(closes) >= 200 else None,
           "market.midcap_lead": round(midcap_move - move, 3) if midcap_move is not None and move is not None else None,
           "market.bank_lead": round(bank_move - move, 3) if bank_move is not None and move is not None else None,
           "market.large_shares_at_high": large_at_high,
           "market.vix_5day_change": vix_5day_change(bars),
           "market.it_move": it_move,
           "market.large_shares_at_low": large_at_low,
           "market.yesterday_move": round((closes[-1] / closes[-2] - 1) * 100, 3) if len(closes) >= 2 else None}
    if prev_close and day_high is not None and day_low is not None:
        high, low = max(day_high, nifty), min(day_low, nifty)
        out["market.range_percent"] = round((high - low) / prev_close * 100, 3)
    return out


def vix_5day_change(bars: list):
    """Previous VIX close against the close 5 trading days before it, in %, or None."""
    v = [b["vix"] for b in bars[-6:]]
    if len(v) < 6 or any(x is None or x <= 0 for x in (v[0], v[-1])):
        return None
    return round((v[-1] / v[0] - 1) * 100, 3)


def monthly_expiry_week(nearest: date, second: date = None) -> bool:
    """Is the nearest expiry the last of its month? (the one after it falls in another month)"""
    return (second or default_expiry(nearest)).month != nearest.month


HOLIDAYS_FILE = ROOT / "config" / "market_holidays.toml"


def market_holidays(places=None) -> set:
    """NSE holidays typed by the owner (config/market_holidays.toml) and those the live tool found itself."""
    try:
        typed = {date.fromisoformat(d) for d in tomllib.loads(HOLIDAYS_FILE.read_text(encoding="utf-8"))["holidays"]}
    except (OSError, KeyError, ValueError):
        typed = set()
    return typed | (live.holidays(places) if places is not None else set())


def trading_days_to(today: date, expiry: date, closed=()) -> int:
    """Trading days after today up to and including the expiry: weekdays, less the market holidays in `closed`
    (the backtests counted the real trading calendar)."""
    return sum(1 for n in range(1, (expiry - today).days + 1)
               if (today + timedelta(days=n)).weekday() < 5 and today + timedelta(days=n) not in closed)


def looks_like_expiry_day(day: date) -> bool:
    return day.weekday() == EXPIRY_WEEKDAY


def watch_cards() -> list:
    """Detached cards kept under live watch (paper evidence only, never a situation)."""
    return [c for c in option_cards(NOT_CLEAR_FOLDER, require_clear=False) if c.name in WATCH]


def order_charges(premium: float, side: str, lot: int) -> float:
    """Kotak Rs 10 per order; STT 0.1% on sell; exchange 0.03503%; SEBI 0.0001%; stamp 0.003% on buy; GST 18%."""
    value = premium * lot
    exch, sebi = value * 0.0003503, value * 0.000001
    stt = value * 0.001 if side == "sell" else 0.0
    stamp = value * 0.00003 if side == "buy" else 0.0
    return 10 + exch + sebi + stt + stamp + 0.18 * (10 + exch + sebi)


def is_call(card) -> bool:
    return card.direction == "sell_call"


def kind(card) -> str:
    return "CE" if is_call(card) else "PE"


def strikes(card, nifty: float) -> tuple:
    o = card.option
    if is_call(card):
        sold = math.ceil(nifty * (1 + o.strike_above_percent / 100) / 50) * 50
        return sold, (sold + o.protection_points if o.protection_points else None)
    sold = math.floor(nifty * (1 - o.strike_below_percent / 100) / 50) * 50
    return sold, (sold - o.protection_points if o.protection_points else None)


def years_left(now: datetime, expiry: date) -> float:
    """Trading minutes left: the rest of today plus 375 per weekday after today up to expiry (holidays not known)."""
    today = max(0, 15 * 60 + 30 - (now.hour * 60 + now.minute))
    days = sum(1 for n in range(1, (expiry - now.date()).days + 1) if (now.date() + timedelta(days=n)).weekday() < 5)
    return (today + 375 * days) / YEAR_MINUTES


def estimate(nifty, strike, now, expiry, vix, side="PE"):
    import option_price_estimate as ope                                       # loads the saved option file once
    fn = ope.estimate_call if side == "CE" else ope.estimate_put
    return fn(nifty, strike, years_left(now, expiry), vix)


def price(card, nifty: float, vix: float, now: datetime, expiry: date, typed: dict, estimator=None,
          nearest: bool = True) -> dict:
    """typed: (PE/CE, strike, expiry) -> real price the owner read (bid for the sold option, ask for the bought one).
    (PE/CE, strike) without an expiry means the nearest expiry."""
    estimator = estimator or estimate
    lot, side = card.option.lot_size, kind(card)
    sold_k, bought_k = strikes(card, nifty)

    def got(k):
        return typed.get((side, k, expiry), typed.get((side, k)) if nearest else None)
    real = got(sold_k) is not None and (bought_k is None or got(bought_k) is not None)
    if real:
        sold, bought = got(sold_k), got(bought_k) if bought_k else 0.0
    else:
        sold = max(estimator(nifty, sold_k, now, expiry, vix, side) - SLIP_POINTS, 0.0)
        bought = estimator(nifty, bought_k, now, expiry, vix, side) + SLIP_POINTS if bought_k else 0.0
    credit = (sold - bought) * lot
    charges = order_charges(sold, "sell", lot) + (order_charges(bought, "buy", lot) if bought_k else 0.0)
    after = credit - charges
    max_loss = card.option.protection_points * lot - after if bought_k else None
    return {"sold_strike": sold_k, "bought_strike": bought_k, "sold_price": round(sold, 2), "bought_price": round(bought, 2),
            "price_source": "typed real" if real else "estimate", "credit_after_charges": round(after, 2),
            "max_loss": None if max_loss is None else round(max_loss, 2), "lot": lot, "expiry": expiry.isoformat()}


def open_positions(places: live.Places, card_name: str, today: date) -> int:
    return sum(1 for r in live.read_rows(setups_file(places))
               if r["card"] == card_name and date.fromisoformat(r["expiry"]) >= today)


def todays_call(places: live.Places, today: date):
    """Today's final in-day call (first counted non-wait row of the current rules), or None."""
    import in_day_check
    return next((r for r in in_day_check.todays_rows(places, today)
                 if r["counted"] == "yes" and r["result"] != "wait" and r["rules_version"] == in_day_check.RULES_VERSION),
                None)


def check(places, call: str, nifty: float, vix: float, expiry: date, now: datetime, typed: dict = None,
          cards=None, estimator=None, today_is_expiry: bool = None, prev_close: float = None,
          second_expiry: date = None, third_expiry: date = None, day_high: float = None, day_low: float = None, up_closes: int = None,
          midcap_move: float = None, bank_move: float = None, large_at_high: float = None,
          it_move: float = None, large_at_low: float = None) -> list:
    """One result per situation card: does the situation fit now, and if not, why not."""
    if expiry < now.date():
        raise live.Refused("The expiry is before today.")
    if not (math.isfinite(vix) and 5 <= vix <= 100):
        raise live.Refused("That is not an India VIX value.")
    if not (math.isfinite(nifty) and nifty > 0):
        raise live.Refused("That is not a NIFTY value.")
    typed = typed or {}
    if today_is_expiry is None:
        today_is_expiry = looks_like_expiry_day(now.date())
    day = day_facts(places, now.date(), nifty, prev_close, day_high, day_low, up_closes, midcap_move, bank_move,
                    large_at_high, it_move, large_at_low)
    closed = market_holidays(places)
    out = []

    def evaluate(card, others=None):
        exp = card_expiry(card, expiry, second_expiry, third_expiry)
        priced = price(card, nifty, vix, now, exp, typed, estimator, nearest=exp == expiry)
        until = now + timedelta(seconds=card.suggestion_lives_seconds)
        values = {"market.today_is_expiry": bool(today_is_expiry), "market.in_day_call": call,
                  "market.days_to_expiry": (exp - now.date()).days, **day,
                  "market.trading_days_to_expiry": trading_days_to(now.date(), exp, closed),
                  "market.monthly_expiry_week": monthly_expiry_week(expiry, second_expiry),
                  "option.max_loss": priced["max_loss"],
                  "option.credit_after_charges": priced["credit_after_charges"],
                  "account.open_option_positions": open_positions(places, card.name, now.date()),
                  "index.nifty_price": nifty, OTHERS: others}
        facts = {k: Fact(v, now, until) for k, v in values.items() if v is not None}
        problems = why_not(card, facts, now)
        if priced["sold_price"] <= 0.05:
            problems.append("the sold option is worth nothing")
        if priced["bought_strike"] is not None and priced["credit_after_charges"] <= 0:
            problems.append("the credit after charges is not above zero (the tests never take such a trade)")
        return {"card": card, "matches": not problems, "problems": problems, **priced}

    every = list(cards if cards is not None else option_cards())
    pool = every if cards is None else option_cards()
    out = {c.name: evaluate(c) for c in every if not needs_others(c)}
    if any(needs_others(c) for c in every):
        # Leftover situations (rounds 28-29): only when no OTHER situation gives a trade. Ordinary cards first, then
        # the leftover ones in rank order, as in the tests; the two halves of an iron condor count as one.
        base = out if cards is None else {c.name: evaluate(c) for c in pool if not needs_others(c)}
        taken = any(r["matches"] for r in base.values())
        groups = {}
        for c in sorted({c.name: c for c in list(pool) + every if needs_others(c)}.values(), key=lambda c: c.rank):
            groups.setdefault(PAIRS.get(c.name, c.name), []).append(c)
        for group in groups.values():
            rs = [evaluate(c, not taken) for c in group]
            whole = all(r["matches"] for r in rs)
            for r in rs:
                if r["matches"] and not whole:
                    r["matches"] = False
                    r["problems"].append("the other half of this iron condor does not fit: take both or none")
                out.setdefault(r["card"].name, r)
            taken = taken or whole
    return [out[c.name] for c in every]


def needs_others(card) -> bool:
    return any(c.fact == OTHERS for c in card.required + card.block_if)


def record(places, results: list, call_row: dict, nifty: float, vix: float, expiry: date, now: datetime,
           status: str = None) -> list:
    """Saves fitting situations as paper entries. A situation that uses the in-day call is saved only when today's
    call was counted; a move situation does not need the call."""
    saved = []
    counted = bool(call_row) and call_row.get("counted") == "yes"
    for r in results:
        if not r["matches"] or (uses_call(r["card"]) and not counted):
            continue
        priced = {k: ("" if r[k] is None else r[k]) for k in FIELDS if k in r and k != "card"}
        row = {"day": now.date().isoformat(), "time": now.strftime("%H:%M"), "rules_version": RULES_VERSION,
               "card": r["card"].name, "card_status": status or r["card"].status,
               "call": call_row["result"] if counted else "none", "nifty": nifty, "vix": vix,
               "expiry": expiry.isoformat(), **priced}
        live.append_row(setups_file(places), FIELDS, row)
        saved.append(row)
    return saved


def explain(results: list, saved: list, call: str = None, watch: list = (), watch_saved: list = ()) -> str:
    if not results and not watch:
        return "No situation cards found."
    out = ["", "SITUATION CHECK (paper only: no money, no order)"]
    if call in DAY_NOTE:
        out.append("  " + DAY_NOTE[call])
    out.append("  " + MOVE_NOTE)
    out += _cards(results, {s["card"] for s in saved})
    first = next((r for r in results if r["matches"]), None)
    out.append("\n  Situation now: " + (f"{first['card'].name} (best rank that fits)." if first else "none fits."))
    out += same_trade_notes(results)
    out.append("  Risk limit is Rs 300 per trade: every situation above can lose more. None is approved for money.")
    if watch:
        out += ["", "WATCH ONLY - NOT A SITUATION, NOT A TRADE (not clear; recorded on paper to gather live evidence):"]
        out += _cards(watch, {s["card"] for s in watch_saved}, saved_text="    WATCH ENTRY SAVED (paper evidence only).")
    return "\n".join(out)


def same_trade_notes(results) -> list:
    """Situations that fit with the same legs and expiry are ONE trade, not several."""
    groups = {}
    for r in results:
        if r["matches"]:
            groups.setdefault((kind(r["card"]), r["sold_strike"], r["bought_strike"], r.get("expiry")), []).append(r)
    return [f"  ONE TRADE: {', '.join(x['card'].name for x in g)} fit with the same trade "
            f"(sell {g[0]['sold_strike']}, buy {g[0]['bought_strike'] or '-'}, expiry {g[0].get('expiry')}): take it ONCE."
            for g in groups.values() if len(g) > 1]


def _cards(results, names, saved_text="    PAPER ENTRY SAVED."):
    out = []
    for r in results:
        c = r["card"]
        legs = f"SELL NIFTY {r['sold_strike']} {kind(c)} @ {r['sold_price']:.2f}"
        if r["bought_strike"]:
            legs += f", BUY NIFTY {r['bought_strike']} {kind(c)} @ {r['bought_price']:.2f}"
        loss = "NO LIMIT (naked)" if r["max_loss"] is None else f"Rs {r['max_loss']:,.0f}"
        out.append(f"\n  [{'FITS' if r['matches'] else 'does not fit'}] {c.name} (rank {c.rank}, {c.status})")
        out.append(f"    {describe(c)}")
        out.append(f"    Trade: {legs}  x {r['lot']}  ({r['price_source']} prices)")
        out.append(f"    Credit after charges Rs {r['credit_after_charges']:,.0f}; most it can lose {loss}. "
                   f"Evidence: {c.evidence.report}")
        for p in r["problems"]:
            out.append(f"    - {p}")
        if r.get("expiry"):
            out.append(f"    Expiry: {r['expiry']}.")
        if r["matches"]:
            out.append(saved_text if c.name in names else "    Not saved: today's in-day call was not counted.")
    return out


def menu_step(places, ask, say, now: datetime) -> None:
    """Option 8. Uses today's in-day call (option 6); never makes one."""
    call_row = todays_call(places, now.date())
    call = call_row["result"] if call_row else "none"
    if call_row is None:
        say("No in-day call today (option 6): only the move situations (quiet up) can fit.")
        text = ask("NIFTY 50 now: ").strip()
        nifty = float(text.replace(",", ""))
    else:
        say(f"Today's in-day call: {call.upper()} at {call_row['checkpoint']} (NIFTY {float(call_row['nifty']):,.2f}).")
        text = ask(f"NIFTY 50 now (Enter for {float(call_row['nifty']):,.2f}): ").strip()
        nifty = float(text.replace(",", "")) if text else float(call_row["nifty"])
    prev = previous_close(places, now.date())
    if prev is None:
        prev = live.ask_number("NIFTY's previous close (not saved): ", ask)
    say(f"NIFTY's move today so far: {(nifty / prev - 1) * 100:+.2f}% (previous close {prev:,.2f}).")
    text = ask("NIFTY's day HIGH so far (Enter = not known): ").strip()
    high = float(text.replace(",", "")) if text else None
    low = None
    if high is not None:
        low = live.ask_number("NIFTY's day LOW so far: ", ask)
    text = ask("Nifty Midcap 100 move today so far, % (Enter = not known): ").strip()
    midcap = float(text) if text else None
    text = ask("Nifty Bank move today so far, % (Enter = not known): ").strip()
    bank = float(text) if text else None
    text = ask("Nifty IT move today so far, % (Enter = not known): ").strip()
    it = float(text) if text else None
    text = ask("How many of the 48 large shares are within 0.5% of their day high? (Enter = not known): ").strip()
    at_high = int(text) / 48 if text else None
    text = ask("How many of the 48 large shares are within 0.5% of their day low? (Enter = not known): ").strip()
    at_low = int(text) / 48 if text else None
    day = day_facts(places, now.date(), nifty, prev, high, low, midcap_move=midcap, bank_move=bank,
                    large_at_high=at_high, it_move=it, large_at_low=at_low)
    rng = day["market.range_percent"]
    say(f"Day range so far: {'not known' if rng is None else format(rng, '.2f') + '%'}; "
        f"up closes in a row before today: {day['market.up_closes_before']}.")
    vix = live.ask_number("India VIX now: ", ask)
    guess = looks_like_expiry_day(now.date())
    text = ask(f"Is today a NIFTY expiry day? (yes/no, Enter for {'yes' if guess else 'no'}): ").strip().lower()
    today_is_expiry = guess if not text else text.startswith("y")
    expiry = live.ask_day("Next NIFTY weekly expiry AFTER today", default_expiry(now.date()), ask)
    cards = option_cards() + watch_cards()
    second = None
    third = None
    if any(c.option.expiry in ("second_weekly", "third_weekly") for c in cards):
        second = live.ask_day("The weekly expiry AFTER that one", default_expiry(expiry), ask)
    if any(c.option.expiry == "third_weekly" for c in cards):
        third = live.ask_day("The THIRD weekly expiry after today", default_expiry(second), ask)
    typed = {}
    for side, k, exp in possible_legs(cards, call, nifty, expiry, second, day, now, third, today_is_expiry):
        text = ask(f"  Real price of NIFTY {exp} {k} {side} now (bid if sold, ask if bought; Enter = estimate): ").strip()
        if text:
            typed[(side, k, exp)] = float(text.replace(",", ""))
    more = dict(today_is_expiry=today_is_expiry, prev_close=prev, second_expiry=second, third_expiry=third,
                day_high=high, day_low=low,
                midcap_move=midcap, bank_move=bank, large_at_high=at_high, it_move=it, large_at_low=at_low)
    results = check(places, call, nifty, vix, expiry, now, typed, **more)
    watch = check(places, call, nifty, vix, expiry, now, typed, cards=watch_cards(), **more)
    saved = record(places, results, call_row, nifty, vix, expiry, now)
    watch_saved = record(places, watch, call_row, nifty, vix, expiry, now, status="watch")
    say(explain(results, saved, call, watch, watch_saved))
    import paper_portfolio as pp                                  # the round-W1 system takes its trades from these
    say(pp.explain(pp.take(places, saved, now), places, now.date()))


DAY_FACTS = ("market.move_percent", "market.range_percent", "market.up_closes_before", "market.weekday",
             "market.previous_vix", "market.above_50_day", "market.above_200_day", "market.midcap_lead",
             "market.bank_lead", "market.trading_days_to_expiry", "market.large_shares_at_high",
             "market.vix_5day_change", "market.monthly_expiry_week", "market.it_move",
             "market.large_shares_at_low", "market.yesterday_move")


def day_fits(card, day: dict, now: datetime) -> bool:
    """Do the card's conditions on the day's facts hold? (True when it has none; False when a needed fact is unknown.)"""
    facts = {k: Fact(v, now, now + timedelta(minutes=1)) for k, v in day.items() if v is not None}
    return all(condition_holds(c, facts, now) is True for c in card.required if c.fact in DAY_FACTS)


def possible_legs(cards, call: str, nifty: float, expiry: date, second: date = None, day: dict = None,
                  now: datetime = None, third: date = None, today_is_expiry: bool = None) -> list:
    """(side, strike, expiry) of every card that could fit today: call situations of today's call's side, and the
    day situations whose day conditions hold."""
    wanted = {"bullish": "PE", "bearish": "CE"}.get(call)

    def expiry_rule_ok(c):
        """A card that needs an expiry day cannot fit on another day, and one blocked on an expiry day cannot fit on one."""
        if today_is_expiry is None:
            return True
        on = lambda conds: any(x.fact == "market.today_is_expiry" and x.test == "==" and x.value is True for x in conds)  # noqa: E731
        return not ((on(c.required) and not today_is_expiry) or (on(c.block_if) and today_is_expiry))

    def could_fit(c):
        if not expiry_rule_ok(c):
            return False
        if uses_call(c):
            return kind(c) == wanted
        if day is None:
            return True
        days = trading_days_to(now.date(), card_expiry(c, expiry, second, third), market_holidays())
        return day_fits(c, {**day, "market.trading_days_to_expiry": days,
                            "market.monthly_expiry_week": monthly_expiry_week(expiry, second)}, now)
    return sorted({(kind(c), k, card_expiry(c, expiry, second, third)) for c in cards if could_fit(c)
                   for k in strikes(c, nifty) if k})


def settle(places) -> list:
    """Paper entries with their result once NIFTY's close on (or the last trading day before) expiry is saved."""
    closes = {b["day"]: b["close"] for b in live.history(places)}
    calls = {c.name for c in known_cards() if is_call(c)}           # also detached or paused cards
    out = []
    for r in live.read_rows(setups_file(places)):
        expiry = r["expiry"]
        done = [d for d in closes if r["day"] <= d <= expiry]
        end = result = None
        if done and any(d >= expiry for d in closes):
            end, lot = closes[max(done)], int(r["lot"])
            sold_k = float(r["sold_strike"])
            bought_k = float(r["bought_strike"]) if r["bought_strike"] else None
            sign = -1.0 if r["card"] in calls else 1.0                       # call: worth NIFTY - strike
            short_val = max(sign * (sold_k - end), 0.0)
            long_val = max(sign * (bought_k - end), 0.0) if bought_k else 0.0
            result = float(r["credit_after_charges"]) - (short_val - long_val) * lot - 0.00125 * long_val * lot
        out.append({**r, "settled_at": end, "result": result})
    return out


def page_section(places) -> str:
    rows = settle(places)
    done = [r for r in rows if r["result"] is not None]
    out = ["", f"## Situations, PAPER (rules {RULES_VERSION}, `tools/situation_check.py`)", ""]
    if not rows:
        return "\n".join(out + ["No paper entries yet.", ""])
    for name in sorted({r["card"] for r in rows}):
        mine = [r for r in done if r["card"] == name]
        won = sum(r["result"] > 0 for r in mine)
        net = sum(r["result"] for r in mine)
        rate = f"{won / len(mine):.0%}" if mine else "-"
        tag = " (WATCH ONLY, not a situation)" if name in WATCH else ""
        out.append(f"- **{name}**{tag}: settled {len(mine)}, won {won} ({rate}), net Rs {net:,.0f}; "
                   f"worst Rs {min((r['result'] for r in mine), default=0):,.0f}.")
    out += ["", "| Day | Situation | Sold | Bought | Prices | Credit | Expiry | NIFTY at expiry | Result Rs |",
            "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        res = "open" if r["result"] is None else f"{r['result']:,.0f}"
        at = "-" if r["settled_at"] is None else f"{r['settled_at']:,.2f}"
        who = r["card"] + (" (watch)" if r.get("card_status") == "watch" else "")
        out.append(f"| {r['day']} {r['time']} | {who} | {r['sold_strike']} @ {r['sold_price']} | "
                   f"{r['bought_strike'] or '-'} @ {r['bought_price']} | {r['price_source']} | "
                   f"{float(r['credit_after_charges']):,.0f} | {r['expiry']} | {at} | {res} |")
    return "\n".join(out) + "\n"
