"""
paper_portfolio.py

WHAT IT DOES : The PAPER portfolio of the round-W1 system (docs/WORST_MONTH_STUDY.md, docs/ROI_LOOP_RESULT.md):
               from the situation entries saved today it takes, in the tested order D, F, A, E, B, I, G, H, C, each
               distinct spread once, while the capital of all open spreads stays within Rs 1.5 lakh. Capital per
               expiry = the largest loss of all open spreads on that expiry together (put and call spreads offset),
               summed over expiries. An iron condor (trade F) is taken whole or not at all. Results settle at
               NIFTY's close on expiry. Writes data/.../portfolio_paper.csv; the page shows ROI on Rs 1.5 lakh.
WHY NEEDED   : Owner (2 Dec 2026): add the tested system to the tool and paper trade it.
CHANGE IT    : CAPITAL only with the owner. The portfolio capital rule is an ASSUMPTION until Kotak's margin
               figures are checked.
BUILD STAGE  : 5 (paper)
STATUS       : BUILT. PAPER ONLY: no order code. Naked puts are not part of the system.
RUN          : used by tools/live_paper_day.py and option 8 of tools/live_day_check.py
"""
from datetime import date, datetime

import live_day_check as live
import situation_check as sc
from abhi_trader.orchestrator.stop_control import StopControl
from abhi_trader.shared.clock import Clock

CAPITAL = 150_000.0
# BUSINESS RULES of the round-W1 system (docs/ROI_LOOP_RESULT.md pass mark), enforced on every trade, whatever a card
# says: 1 lot, most it can lose Rs 31,500, no new trade once the month has lost 20% of the capital.
LOT = 65
MAX_LOSS_PER_TRADE = 31_500.0
MONTH_LOSS_LIMIT = 0.20 * CAPITAL
PRIORITY = "DFAEBIGHC"                       # 2022-24 return on capital, best first (tools/roi_loop_l1.py)
FIELDS = ("id", "day", "time", "trade", "cards", "kind", "expiry", "sold_strike", "bought_strike", "sold_price",
          "bought_price", "price_source", "credit_after_charges", "lot", "capital_after", "decision", "reason")
MTM_FIELDS = ("day", "time", "id", "sold_ask", "bought_bid", "cost_to_close", "unrealised")
LIVE = "typed real"                          # a real order needs a live bid / ask; an estimate is not tradable
A = ("quiet_up", "narrow_range", "rise_streak", "midcap_leads", "bank_leads", "many_at_high", "vix_5day_fall",
     "monthly_expiry_week")
B = ("3_days_to_expiry", "monday", "uptrend", "vix_12_16", "it_up", "first_fall")
TRADE = {**{f"nifty_{n}_put_spread_3pct_400": "A" for n in A},
         **{f"nifty_{n}_put_spread_3pct_400": "B" for n in B},
         "nifty_bearish_many_at_low_call_spread_3pct_400": "C",
         "nifty_leftover_mild_down_call_spread_1pct_400": "D",
         "nifty_expiry_day_uptrend_call_spread_3pct_400": "E",
         "nifty_expiry_day_after_down_call_spread_3pct_400": "E",
         "nifty_leftover_narrow_range_iron_condor_put_1_5pct_300": "F",
         "nifty_leftover_narrow_range_iron_condor_call_2_5pct_300": "F",
         "nifty_leftover_calm_put_spread_4_5pct_400_third": "G",
         "nifty_leftover_low_vix_put_spread_4pct_400_third": "H",
         "nifty_expiry_day_after_up_put_spread_4_5pct_400": "I"}


def book(places) -> "Path":
    return places.calls.parent / "portfolio_paper.csv"


def mtm_file(places) -> "Path":
    return places.calls.parent / "portfolio_mark_to_market.csv"


def legs(row) -> list:
    side = "CE" if row["kind"] == "CE" else "PE"
    return [(side, float(row["sold_strike"]), "sell"), (side, float(row["bought_strike"]), "buy")]


def worst_loss(group) -> float:
    """Largest loss (Rs, >= 0) of spreads settling together: [(legs, credit, lot)], at every strike and beyond."""
    ks = sorted({k for ls, _, _ in group for _, k, _ in ls})
    worst = 0.0
    for S in [ks[0] - 1000] + ks + [ks[-1] + 1000]:
        pay = sum(c for _, c, _ in group)                         # the credits are kept whatever happens
        for ls, _, lot in group:
            for typ, k, act in ls:
                v = max(k - S, 0.0) if typ == "PE" else max(S - k, 0.0)
                pay += (-v if act == "sell" else v) * lot
        worst = max(worst, -pay)
    return worst


def capital(rows) -> float:
    by = {}
    for r in rows:
        by.setdefault(r["expiry"], []).append((legs(r), float(r["credit_after_charges"]), int(r["lot"])))
    return sum(worst_loss(g) for g in by.values())


def open_rows(places, today: date) -> list:
    return [r for r in live.read_rows(book(places))
            if r["decision"] == "taken" and date.fromisoformat(r["expiry"]) >= today]


def candidates(saved: list) -> list:
    """Distinct trades from today's saved situation entries, best first: [(letter, [rows])]. Several situations with
    the same legs and expiry are ONE trade; the two condor halves are one trade."""
    groups = {}
    for s in saved:
        letter = TRADE.get(s["card"])
        if letter is None or not s.get("bought_strike"):
            continue                                              # naked puts and unknown cards are not in the system
        kind = "CE" if s["card"] in {c.name for c in sc.known_cards() if sc.is_call(c)} else "PE"
        leg = (kind, s["sold_strike"], s["bought_strike"], s["expiry"])
        key = (letter, s["expiry"]) if letter == "F" else (letter,) + leg
        g = groups.setdefault(key, {})
        g.setdefault(leg, {**s, "kind": kind, "cards": []})["cards"].append(s["card"])
    out = [(k[0], list(v.values())) for k, v in groups.items()]
    out = [(t, rows) for t, rows in out if t != "F" or len(rows) == 2]   # a condor needs both halves
    return sorted(out, key=lambda x: PRIORITY.index(x[0]))


def stop_reason(places):
    """The Stop switch (dashboard Stop / tools/stop_switch.py): when on, no new paper trade is taken."""
    folder = places.calls.parents[2] / "runtime" / "dry_run"
    folder.mkdir(parents=True, exist_ok=True)
    return StopControl(folder, Clock()).stopped_reason()


def month_result(places, today: date) -> float:
    """This month so far: spreads settled this month plus the latest marks of the open ones."""
    month = today.isoformat()[:7]
    done = sum(r["result"] for r in settle(places) if r["result"] is not None and r["expiry"][:7] == month)
    marks = latest_marks(places)
    return done + sum(marks.get(r["id"], 0.0) for r in open_rows(places, today))


def rule_breach(places, new: list, today: date, stopped, month: float):
    """Why this trade may not be taken under the business rules, or None."""
    if stopped:
        return f"Stop switch is on ({stopped}): no new trade"
    if any(int(r["lot"]) != LOT for r in new):
        return f"business rule: 1 lot ({LOT}) per trade"
    loss = worst_loss([(legs(r), float(r["credit_after_charges"]), int(r["lot"])) for r in new])
    if loss > MAX_LOSS_PER_TRADE:
        return f"business rule: it could lose Rs {loss:,.0f}, above Rs {MAX_LOSS_PER_TRADE:,.0f} a trade"
    if month <= -MONTH_LOSS_LIMIT:
        return (f"business rule: this month's result Rs {month:,.0f} reached the -20% limit "
                f"(Rs {-MONTH_LOSS_LIMIT:,.0f}); no new trade until next month")
    return None


def side_of(new: list) -> str:
    """What the trade needs from NIFTY: a sold put spread 'up', a sold call spread 'down', a condor (both) 'range'."""
    kinds = {r["kind"] for r in new}
    return "range" if kinds == {"PE", "CE"} else "down" if kinds == {"CE"} else "up"


def take(places, saved: list, now: datetime, news_veto=None) -> list:
    """Decides and saves today's portfolio entries. Returns the saved rows (taken and skipped). news_veto(side) is
    the Gemini news check (src/abhi_trader/news/analyse_news.py): a reason to BLOCK a new entry, or None. It can only
    remove a trade, never add one."""
    held = open_rows(places, now.date())
    stopped, month = stop_reason(places), month_result(places, now.date())
    out = []
    for letter, rows in candidates(saved):
        new = [{**r, "trade": letter} for r in rows]
        need = capital(held + new)
        live_prices = all(r["price_source"] == LIVE for r in new)
        breach = rule_breach(places, new, now.date(), stopped, month) or (news_veto and news_veto(side_of(new)))
        ok = need <= CAPITAL and live_prices and breach is None
        reason = ("" if ok else breach if breach
                  else "no live bid / ask with a full lot for every leg: a real order could not be placed"
                  if not live_prices else f"capital: would need Rs {need:,.0f} of Rs {CAPITAL:,.0f}")
        for r in new:
            row = {"id": f"{now:%Y%m%d}-{letter}-{r['kind']}-{float(r['sold_strike']):g}-{r['expiry']}",
                   "day": now.date().isoformat(), "time": now.strftime("%H:%M"), "trade": letter,
                   "cards": " + ".join(r["cards"]), "kind": r["kind"], "expiry": r["expiry"],
                   "sold_strike": r["sold_strike"], "bought_strike": r["bought_strike"], "sold_price": r["sold_price"],
                   "bought_price": r["bought_price"], "price_source": r["price_source"],
                   "credit_after_charges": r["credit_after_charges"], "lot": r["lot"],
                   "capital_after": round(need if ok else capital(held), 2),
                   "decision": "taken" if ok else "skipped",
                   "reason": reason}
            live.append_row(book(places), FIELDS, row)
            out.append(row)
            if ok:
                held.append(row)
    return out


def ticket(r: dict) -> list:
    """The two orders a real trade would need, hedge first (the broker then blocks spread margin, not naked)."""
    exp, lot, k = date.fromisoformat(r["expiry"]), int(r["lot"]), r["kind"]
    name = f"NIFTY {exp:%d%b%y}".upper()
    loss = abs(float(r["bought_strike"]) - float(r["sold_strike"])) * lot - float(r["credit_after_charges"])
    return [f"    1. BUY  {lot} {name} {float(r['bought_strike']):g} {k} at the ask {float(r['bought_price']):.2f}"
            "   (hedge first)",
            f"    2. SELL {lot} {name} {float(r['sold_strike']):g} {k} at the bid {float(r['sold_price']):.2f}",
            f"    Net credit after charges Rs {float(r['credit_after_charges']):,.2f}; held to expiry; most it can "
            f"lose Rs {loss:,.0f}."]


def latest_marks(places) -> dict:
    marks = {}
    for m in live.read_rows(mtm_file(places)):
        marks[m["id"]] = float(m["unrealised"])
    return marks


def account(places, today: date) -> dict:
    rows = settle(places)
    realised = sum(r["result"] for r in rows if r["result"] is not None)
    marks = latest_marks(places)
    held = open_rows(places, today)
    unrealised = sum(marks[r["id"]] for r in held if r["id"] in marks)
    used = capital(held)
    return {"realised": realised, "unrealised": unrealised, "equity": CAPITAL + realised + unrealised,
            "margin_used": used, "margin_free": CAPITAL + realised - used, "open": len(held),
            "unmarked": sum(r["id"] not in marks for r in held)}


def account_line(places, today: date) -> str:
    a = account(places, today)
    note = f" ({a['unmarked']} open spread(s) not yet marked)" if a["unmarked"] else ""
    return (f"  ACCOUNT (paper): capital Rs {CAPITAL:,.0f}; realised Rs {a['realised']:+,.0f}; unrealised "
            f"Rs {a['unrealised']:+,.0f}{note}; equity Rs {a['equity']:,.0f}; margin used Rs {a['margin_used']:,.0f}, "
            f"free Rs {a['margin_free']:,.0f}; open spreads {a['open']}.")


def explain(rows: list, places, today: date) -> str:
    out = ["", f"PAPER PORTFOLIO (round-W1 system, Rs {CAPITAL:,.0f}; paper only, no order is sent):"]
    if not rows:
        out.append("  No system trade today.")
    for r in rows:
        head = "ORDER TICKET (paper)" if r["decision"] == "taken" else "SKIPPED"
        out.append(f"  {head}: trade {r['trade']} ({r['cards']})" + (f": {r['reason']}" if r["reason"] else ""))
        if r["decision"] == "taken":
            out += ticket(r)
    out.append(account_line(places, today))
    return "\n".join(out)


def mark(places, quotes: dict, now: datetime) -> list:
    """Marks every open spread at what closing it would really cost now: buy back the sold leg at the ask, sell the
    bought leg at the bid, plus charges. quotes: {(side, strike, expiry date): quote or None}."""
    out = []
    for r in open_rows(places, now.date()):
        exp, side = date.fromisoformat(r["expiry"]), r["kind"]
        sold_q = quotes.get((side, float(r["sold_strike"]), exp))
        bought_q = quotes.get((side, float(r["bought_strike"]), exp))
        if not sold_q or not bought_q or sold_q.get("ask") is None or bought_q.get("bid") is None:
            continue
        lot = int(r["lot"])
        cost = ((sold_q["ask"] - bought_q["bid"]) * lot + sc.order_charges(sold_q["ask"], "buy", lot)
                + sc.order_charges(bought_q["bid"], "sell", lot))
        row = {"day": now.date().isoformat(), "time": now.strftime("%H:%M"), "id": r["id"],
               "sold_ask": sold_q["ask"], "bought_bid": bought_q["bid"], "cost_to_close": round(cost, 2),
               "unrealised": round(float(r["credit_after_charges"]) - cost, 2)}
        live.append_row(mtm_file(places), MTM_FIELDS, row)
        out.append(row)
    return out


def open_legs(places, today: date) -> list:
    """(side, strike, act, "", expiry) of every open spread, for quoting at the close."""
    out = []
    for r in open_rows(places, today):
        exp = date.fromisoformat(r["expiry"])
        out += [(r["kind"], float(r["sold_strike"]), "sell", "", exp),
                (r["kind"], float(r["bought_strike"]), "buy", "", exp)]
    return out


def settle(places) -> list:
    closes = {b["day"]: b["close"] for b in live.history(places)}
    out = []
    for r in live.read_rows(book(places)):
        result = end = None
        done = [d for d in closes if r["day"] <= d <= r["expiry"]]
        if r["decision"] == "taken" and done and any(d >= r["expiry"] for d in closes):
            end, lot = closes[max(done)], int(r["lot"])
            sign = -1.0 if r["kind"] == "CE" else 1.0
            short = max(sign * (float(r["sold_strike"]) - end), 0.0)
            long_ = max(sign * (float(r["bought_strike"]) - end), 0.0)
            result = float(r["credit_after_charges"]) - (short - long_) * lot - 0.00125 * long_ * lot
        out.append({**r, "settled_at": end, "result": result})
    return out


def page_section(places) -> str:
    rows = settle(places)
    out = ["", f"## Paper portfolio: round-W1 system (Rs {CAPITAL:,.0f}, `tools/paper_portfolio.py`)", ""]
    if not rows:
        return "\n".join(out + ["No portfolio entries yet.", ""])
    taken = [r for r in rows if r["decision"] == "taken"]
    done = [r for r in taken if r["result"] is not None]
    months = {}
    for r in done:
        months[r["expiry"][:7]] = months.get(r["expiry"][:7], 0.0) + r["result"]
    net = sum(r["result"] for r in done)
    out.append(f"- Taken {len(taken)}, skipped {len(rows) - len(taken)} (capital or no live price), settled "
               f"{len(done)}, won {sum(r['result'] > 0 for r in done)}; net Rs {net:,.0f}.")
    out.append("-" + account_line(places, datetime.now(live.INDIA).date())[1:])
    for m, v in sorted(months.items()):
        out.append(f"- {m}: Rs {v:,.0f} = {v / CAPITAL:+.2%} of the capital (tested: about +6% a month, worst -17%).")
    marks = latest_marks(places)
    out += ["", "| Day | Trade | Situations | Sold | Bought | Prices | Credit | Expiry | Decision | Result Rs |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["decision"] != "taken":
            res = "-"
        elif r["result"] is not None:
            res = f"{r['result']:,.0f}"
        else:
            res = f"open (marked {marks[r['id']]:+,.0f})" if r["id"] in marks else "open"
        out.append(f"| {r['day']} {r['time']} | {r['trade']} | {r['cards']} | {r['sold_strike']} @ {r['sold_price']} | "
                   f"{r['bought_strike']} @ {r['bought_price']} | {r['price_source']} | "
                   f"{float(r['credit_after_charges']):,.0f} | {r['expiry']} | {r['decision']} | {res} |")
    return "\n".join(out) + "\n"
