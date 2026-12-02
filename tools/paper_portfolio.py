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

CAPITAL = 150_000.0
PRIORITY = "DFAEBIGHC"                       # 2022-24 return on capital, best first (tools/roi_loop_l1.py)
FIELDS = ("day", "time", "trade", "cards", "kind", "expiry", "sold_strike", "bought_strike", "sold_price",
          "bought_price", "price_source", "credit_after_charges", "lot", "capital_after", "decision", "reason")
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


def take(places, saved: list, now: datetime) -> list:
    """Decides and saves today's portfolio entries. Returns the saved rows (taken and skipped)."""
    held = open_rows(places, now.date())
    out = []
    for letter, rows in candidates(saved):
        new = [{**r, "trade": letter} for r in rows]
        need = capital(held + new)
        ok = need <= CAPITAL
        for r in new:
            row = {"day": now.date().isoformat(), "time": now.strftime("%H:%M"), "trade": letter,
                   "cards": " + ".join(r["cards"]), "kind": r["kind"], "expiry": r["expiry"],
                   "sold_strike": r["sold_strike"], "bought_strike": r["bought_strike"], "sold_price": r["sold_price"],
                   "bought_price": r["bought_price"], "price_source": r["price_source"],
                   "credit_after_charges": r["credit_after_charges"], "lot": r["lot"],
                   "capital_after": round(need if ok else capital(held), 2),
                   "decision": "taken" if ok else "skipped",
                   "reason": "" if ok else f"capital: would need Rs {need:,.0f} of Rs {CAPITAL:,.0f}"}
            live.append_row(book(places), FIELDS, row)
            out.append(row)
            if ok:
                held.append(row)
    return out


def explain(rows: list, places, today: date) -> str:
    if not rows:
        return "\nPAPER PORTFOLIO (round-W1 system): no system trade today."
    out = ["", f"PAPER PORTFOLIO (round-W1 system, Rs {CAPITAL:,.0f}; paper only, no order):"]
    for r in rows:
        out.append(f"  {r['decision'].upper()}: trade {r['trade']} ({r['cards']}): sell {r['sold_strike']} / buy "
                   f"{r['bought_strike']} {r['kind']}, expiry {r['expiry']}, credit Rs {float(r['credit_after_charges']):,.0f}"
                   + (f". {r['reason']}" if r["reason"] else ""))
    held = open_rows(places, today)
    out.append(f"  Open spreads: {len(held)}; capital in use Rs {capital(held):,.0f} of Rs {CAPITAL:,.0f}.")
    return "\n".join(out)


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
    out.append(f"- Taken {len(taken)}, skipped for capital {len(rows) - len(taken)}, settled {len(done)}, won "
               f"{sum(r['result'] > 0 for r in done)}; net Rs {net:,.0f}.")
    for m, v in sorted(months.items()):
        out.append(f"- {m}: Rs {v:,.0f} = {v / CAPITAL:+.2%} of the capital (tested: about +6% a month, worst -17%).")
    out += ["", "| Day | Trade | Situations | Sold | Bought | Prices | Credit | Expiry | Decision | Result Rs |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        res = "-" if r["decision"] != "taken" else ("open" if r["result"] is None else f"{r['result']:,.0f}")
        out.append(f"| {r['day']} {r['time']} | {r['trade']} | {r['cards']} | {r['sold_strike']} @ {r['sold_price']} | "
                   f"{r['bought_strike']} @ {r['bought_price']} | {r['price_source']} | "
                   f"{float(r['credit_after_charges']):,.0f} | {r['expiry']} | {r['decision']} | {res} |")
    return "\n".join(out) + "\n"
