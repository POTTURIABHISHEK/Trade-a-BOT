"""
paper_long_term.py

WHAT IT DOES : PAPER trades the chosen long-term strategy (risk-adjusted momentum, top 10, skip yearly swing over
               60%, 6-month hold) from the 30 Nov 2026 month-end close on Rs 1,00,000 of paper money. Each run
               processes only the saved trading days after the last processed one, appends buys and sells to
               data/long_term/paper/paper_trades.csv and writes PAPER_REPORT.md and paper.json (Long term page).
WHY NEEDED   : Owner (2 Dec 2026): "do the paper trading". Backtests can flatter; only days after today are unseen.
CHANGE IT    : only by changing docs/LONG_TERM_FACTORS_PLAN.md section 13 first. Rows already written are never changed.
BUILD STAGE  : 5 (paper)
STATUS       : BUILT. PAPER ONLY: no broker, no orders, not a suggestion to buy or sell.
               3 Dec 2026: the dashboard runs it by itself every weekday evening (long_term/paper_auto.py) and it
               writes the plan for the next month-end (docs/TRADING_AUTOMATION_PLAN.md). The rule is unchanged.
RUN          : python -I long_term/paper_long_term.py   (rebuilds the price table when new daily files are saved,
               about 15 minutes; otherwise seconds)
"""
import csv
import json
import sys
import warnings
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import strategy_search as ss                   # noqa: E402
from abhi_trader.orchestrator.stop_control import StopControl   # noqa: E402
from abhi_trader.shared.clock import Clock      # noqa: E402

INDIA = timezone(timedelta(hours=5, minutes=30))
START = date(2026, 11, 30)                     # first buys at this month-end close (plan section 13)
CAPITAL = 100_000.0
SLOTS, HOLD_MONTHS, MAX_SWING, COST = 10, 6, 0.60, 0.003
LONGEST_GAP = 10                               # trading days without a price before a position is ended
FOLDER = ss.b.OUT / "paper"
STATE = FOLDER / "paper_state.json"
TRADES = FOLDER / "paper_trades.csv"
REPORT = FOLDER / "PAPER_REPORT.md"
DASHBOARD = FOLDER / "paper.json"                  # read by the Long term page
NSE_DAILY = ss.b.ROOT / "data" / "daily_prices" / "nse_official_daily_files"
FIELDS = ("day", "action", "slot", "share", "price", "money", "change", "why")


# ---------- state ----------

def new_state() -> dict:
    return {"rule": "ramom top 10, skip swing > 60%, hold 6 months", "start": START.isoformat(),
            "capital": CAPITAL, "processed_through": None, "nifty_start": None,
            "slots": [{"money": CAPITAL / SLOTS, "pos": None} for _ in range(SLOTS)]}


def load_state(path: Path = STATE) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else new_state()


def save_state(state: dict, path: Path = STATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=1), encoding="utf-8")
    tmp.replace(path)


def row_key(r: dict) -> tuple:
    return (str(r["day"]), str(r["action"]), str(r["slot"]), str(r["share"]))


def append_rows(rows: list, path: Path = TRADES) -> None:
    """Adds ledger rows; a row already written (same day, action, slot, share) is never written twice, so a run
    stopped between writing the rows and saving the state does not book the same trade again."""
    have = {row_key(r) for r in read_rows(path)}
    rows = [r for r in rows if row_key(r) not in have]
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.is_file()
    with path.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerows(rows)


def read_rows(path: Path = TRADES) -> list:
    if not path.is_file():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# ---------- the rule ----------

def months_between(a: date, b: date) -> int:
    return (b.year - a.year) * 12 + b.month - a.month


def candidates(m: dict, t: int) -> list:
    """Shares by risk-adjusted momentum, best first, swing over 60% left out (same as target_loop with max_vol)."""
    f = ss.features(m, t)
    idx = np.where(f["universe"] & np.isfinite(f["ramom"]) & (f["vol"] <= MAX_SWING))[0]
    return [int(j) for j in idx[np.argsort(-f["ramom"][idx])]]


def sell(slot: dict, k: int, price: float, day: date, why: str) -> dict:
    p = slot["pos"]
    slot["money"] = p["money_in"] * (price / p["entry"]) * (1 - COST)
    r = (price / p["entry"]) * (1 - COST) ** 2 - 1
    slot["pos"] = None
    return {"day": day.isoformat(), "action": "SELL", "slot": k, "share": p["share"], "price": round(price, 2),
            "money": round(slot["money"], 2), "change": round(r, 5), "why": why}


def stop_reason(root: Path = ss.b.ROOT):
    """The Stop switch (dashboard Stop / tools/stop_switch.py): when on, no new paper buy is made."""
    folder = Path(root) / "runtime" / "dry_run"
    folder.mkdir(parents=True, exist_ok=True)
    return StopControl(folder, Clock()).stopped_reason()


def step(state: dict, m: dict, month_end: set, i: int, stopped=None, veto=None) -> list:
    """Process one saved trading day i. Returns the ledger rows it made. With the Stop switch on (stopped = its
    reason) held shares are still sold on time, but no new share is bought. veto(share, day) is the Gemini news
    check: a reason to SKIP buying that share (the next candidate is taken instead), or None. It can never buy."""
    c, seg, dates, names = m["close"], m["seg"], m["dates"], list(m["names"])
    day, rows = dates[i], []
    for k, slot in enumerate(state["slots"]):
        p = slot["pos"]
        if p is None:
            continue
        j = names.index(p["share"]) if p["share"] in names else None
        price = c[i, j] if j is not None else np.nan
        broken = j is not None and int(seg[i, j]) != p["seg"]
        if broken or not np.isfinite(price):
            if broken or j is None or i - p["last_i"] > LONGEST_GAP:
                rows.append(sell(slot, k, p["last"], day, "price break or stopped trading"))
            continue
        p["last"], p["last_i"], p["last_day"] = float(price), i, day.isoformat()
        if i in month_end and months_between(date.fromisoformat(p["day"]), day) >= HOLD_MONTHS:
            rows.append(sell(slot, k, float(price), day, f"held {HOLD_MONTHS} months"))
    if i in month_end and day >= START:
        if state["nifty_start"] is None:
            state["nifty_start"] = {"day": day.isoformat(), "close": float(m["nifty"][i])}
        held = {s["pos"]["share"] for s in state["slots"] if s["pos"]}
        queue = [] if stopped else [j for j in candidates(m, i) if names[j] not in held]
        for k, slot in enumerate(state["slots"]):
            while slot["pos"] is None and queue and veto is not None:
                why = veto(str(names[queue[0]]), day)
                if not why:
                    break
                state.setdefault("newsSkips", []).append({"day": day.isoformat(), "share": str(names[queue[0]]),
                                                          "why": why})
                queue.pop(0)
            if slot["pos"] is None and queue:
                j = queue.pop(0)
                slot["money"] *= 1 - COST
                price = float(c[i, j])
                slot["pos"] = {"share": str(names[j]), "entry": price, "day": day.isoformat(), "seg": int(seg[i, j]),
                               "money_in": slot["money"], "last": price, "last_i": i, "last_day": day.isoformat()}
                rows.append({"day": day.isoformat(), "action": "BUY", "slot": k, "share": str(names[j]),
                             "price": round(price, 2), "money": round(slot["money"], 2), "change": "",
                             "why": "month-end momentum pick"})
    state["processed_through"] = day.isoformat()
    return rows


def run(state: dict, m: dict, stopped=None, veto=None) -> list:
    """Every saved day after processed_through. Returns new ledger rows. The newest saved day waits for the next
    run: it can only be called a month-end once the following trading day is saved."""
    done = date.fromisoformat(state["processed_through"]) if state["processed_through"] else None
    dates = m["dates"]
    month_end = set(ss.month_ends(dates))
    rows = []
    for i in range(len(dates) - 1):
        d = dates[i]
        if done is not None and d <= done:
            continue
        if state["nifty_start"] is None and not (i in month_end and d >= START):
            continue                               # nothing is held before the first buys
        rows += step(state, m, month_end, i, stopped, veto)
    return rows


def marks(state: dict, m: dict) -> list:
    """(price, day) of each open slot at the newest saved day, for the report only (state is not changed)."""
    names, i = list(m["names"]), len(m["dates"]) - 1
    out = []
    for s in state["slots"]:
        p = s["pos"]
        if p is None:
            out.append(None)
            continue
        j = names.index(p["share"]) if p["share"] in names else None
        ok = j is not None and np.isfinite(m["close"][i, j]) and int(m["seg"][i, j]) == p["seg"]
        out.append((float(m["close"][i, j]), m["dates"][i].isoformat()) if ok else (p["last"], p["last_day"]))
    return out


# ---------- report ----------

def value_now(state: dict, mk: list) -> float:
    return sum(s["money"] if s["pos"] is None else s["pos"]["money_in"] * x[0] / s["pos"]["entry"]
               for s, x in zip(state["slots"], mk))


def due_month(bought: str) -> str:
    d = date.fromisoformat(bought)
    return f"{date(d.year + (d.month + HOLD_MONTHS - 1) // 12, (d.month + HOLD_MONTHS - 1) % 12 + 1, 1):%b %Y}"


def finite(x):
    return float(x) if x is not None and np.isfinite(x) else None


def summary(state: dict, rows: list, m: dict) -> dict:
    """Everything the dashboard and the report show. Plain JSON types only (no NaN)."""
    newest = m["dates"][-1]
    out = {"paperOnly": True, "madeAt": datetime.now().isoformat(timespec="minutes"), "rule": state["rule"],
           "capital": state["capital"], "start": START.isoformat(), "newestPrices": newest.isoformat(),
           "status": "waiting", "firstBuyDay": None, "value": None, "change": None, "niftyChange": None,
           "closed": 0, "won": 0, "open": [], "empty": [], "history": []}
    if state["nifty_start"] is None:
        out["message"] = (f"Waiting for the first paper buys at the {START:%d %b %Y} month-end close. That day's NSE "
                          "daily file and the next trading day's file are not saved yet. Run Long Term Paper Trading "
                          "(it downloads them first).")
        return out
    mk = marks(state, m)
    value = value_now(state, mk)
    n0, n1 = finite(state["nifty_start"]["close"]), finite(m["nifty"][-1])
    sells = [r for r in rows if r["action"] == "SELL"]
    out.update(status="running", firstBuyDay=state["nifty_start"]["day"], value=round(value, 2),
               change=round(value / state["capital"] - 1, 5),
               niftyChange=round(n1 / n0 - 1, 5) if n0 and n1 else None,
               closed=len(sells), won=sum(1 for r in sells if float(r["change"]) > 0),
               message="Judge it after 3 years (plan section 13); one month or one trade says little.")
    for k, (slot, x) in enumerate(zip(state["slots"], mk)):
        p = slot["pos"]
        if p is None:
            out["empty"].append({"slot": k + 1, "money": round(slot["money"], 2)})
            continue
        out["open"].append({"slot": k + 1, "share": p["share"], "boughtOn": p["day"], "buyPrice": p["entry"],
                            "lastPrice": x[0], "lastDay": x[1], "change": round(x[0] / p["entry"] - 1, 5),
                            "sellFrom": due_month(p["day"])})
    out["history"] = [{"day": r["day"], "action": r["action"], "share": r["share"], "price": float(r["price"]),
                       "money": float(r["money"]),
                       "change": float(r["change"]) if r["change"] not in ("", None) else None, "why": r["why"]}
                      for r in reversed(rows)]
    for o, slot in zip(out["open"], [s for s in state["slots"] if s["pos"]]):
        o["shares"] = whole_shares(slot["pos"]["money_in"], slot["pos"]["entry"])
    return out


# ---------- the plan (docs/TRADING_AUTOMATION_PLAN.md section 2): shown only, never booked ----------

def whole_shares(money: float, at: float) -> int:
    """Whole shares the money buys at the price (the paper record keeps exact money, as the backtest did)."""
    return int(money // at) if at and at > 0 and np.isfinite(at) else 0


def month_end_of(day: date) -> date:
    nxt = date(day.year + day.month // 12, day.month % 12 + 1, 1)
    return nxt - timedelta(days=1)


def next_decision(processed_through: str | None, start: date = START) -> date:
    """The calendar month-end of the next paper decision not yet booked (the first is the START month-end)."""
    if not processed_through:
        return month_end_of(start)
    return month_end_of(date.fromisoformat(processed_through) + timedelta(days=1))


def plan(state: dict, m: dict, stopped=None) -> dict:
    """What the paper system will do at the next month-end close: shares due to be sold, and the shares the rule
    would buy if the month ended on the newest saved day (the real pick is made on the month-end close)."""
    newest = m["dates"][-1]
    decide = next_decision(state["processed_through"])
    names, i = list(m["names"]), len(m["dates"]) - 1
    due = [{"share": s["pos"]["share"], "boughtOn": s["pos"]["day"]} for s in state["slots"]
           if s["pos"] and months_between(date.fromisoformat(s["pos"]["day"]), decide) >= HOLD_MONTHS]
    free = [s["money"] for s in state["slots"] if s["pos"] is None]
    free += [s["pos"]["money_in"] * s["pos"]["last"] / s["pos"]["entry"] * (1 - COST) for s in state["slots"]
             if s["pos"] and months_between(date.fromisoformat(s["pos"]["day"]), decide) >= HOLD_MONTHS]
    held = {s["pos"]["share"] for s in state["slots"] if s["pos"]} - {d["share"] for d in due}
    picks = []
    if not stopped and free:
        queue = [j for j in candidates(m, i) if names[j] not in held][:len(free)]
        for j, money in zip(queue, free):
            at = float(m["close"][i, j])
            picks.append({"share": str(names[j]), "price": round(at, 2), "money": round(money * (1 - COST), 2),
                          "shares": whole_shares(money * (1 - COST), at)})
    return {"decisionMonthEnd": decide.isoformat(), "pricesFrom": newest.isoformat(), "dueToSell": due,
            "slotsToFill": len(free), "wouldBuy": picks,
            "stopped": stopped or "",
            "note": ("The paper system decides on the last trading day of the month, at the close, and books it once "
                     "the next day's prices are saved. 'Would buy' uses the newest saved prices, so it can change "
                     "until then. Paper only: not a suggestion to buy or sell.")}


def report(sm: dict) -> str:
    out = ["# Long term paper trading", "",
           f"Made by `long_term/paper_long_term.py` on {sm['madeAt'].replace('T', ' ')}. Rules: "
           "`docs/LONG_TERM_FACTORS_PLAN.md` section 13. **PAPER ONLY: no orders, not a suggestion to buy or sell.**",
           "", f"Rule: {sm['rule']}. Paper money Rs {sm['capital']:,.0f}. Newest saved prices: {sm['newestPrices']}.", ""]
    if sm["status"] == "waiting":
        return "\n".join(out + [f"**Waiting.** {sm['message']}", ""])
    pc = lambda x: "-" if x is None else f"{x * 100:+.1f}%"            # noqa: E731
    out += ["## Money", "", "| Since | Paper money now | Change | NIFTY 50 same days | Closed trades | Won |",
            "|---|---|---|---|---|---|",
            f"| {sm['firstBuyDay']} | Rs {sm['value']:,.0f} | {pc(sm['change'])} | {pc(sm['niftyChange'])} | "
            f"{sm['closed']} | " + (f"{sm['won']} ({sm['won'] / sm['closed'] * 100:.0f}%)" if sm["closed"] else "-")
            + " |", "", sm["message"], "",
            "## Open paper positions", "", "| Slot | Share | Bought on | Buy price | Last price (day) | Change | "
            "Sell due from |", "|---|---|---|---|---|---|---|"]
    for o in sm["open"]:
        out.append(f"| {o['slot']} | {o['share']} | {o['boughtOn']} | {o['buyPrice']:,.2f} | {o['lastPrice']:,.2f} "
                   f"({o['lastDay']}) | {pc(o['change'])} | month-end of {o['sellFrom']} |")
    for e in sm["empty"]:
        out.append(f"| {e['slot']} | (empty, Rs {e['money']:,.0f}) | | | | | |")
    out += ["", "## Every paper buy and sell (newest first)", "", "| Day | Action | Share | Price | Slot money after | "
            "Trade change | Why |", "|---|---|---|---|---|---|---|"]
    for r in sm["history"]:
        out.append(f"| {r['day']} | {r['action']} | {r['share']} | {r['price']:,.2f} | Rs {r['money']:,.0f} | "
                   f"{pc(r['change']) if r['change'] is not None else ''} | {r['why']} |")
    out += ["", "Costs 0.3% on each buy and sell are included. Dividends are not counted.", ""]
    return "\n".join(out + plan_lines(sm.get("plan")))


def plan_lines(pl: dict | None) -> list:
    if not pl:
        return []
    out = ["## Paper plan for the next month-end", "",
           f"Next decision: last trading day of {date.fromisoformat(pl['decisionMonthEnd']):%B %Y}. {pl['note']}", ""]
    if pl["stopped"]:
        out += [f"The Stop switch is ON ({pl['stopped']}): no new paper buy will be made.", ""]
    out.append("Due to be sold then: " + (", ".join(d["share"] for d in pl["dueToSell"]) or "none") + ".")
    if pl["wouldBuy"]:
        out += ["", f"Would buy for {pl['slotsToFill']} slot(s), on prices of {pl['pricesFrom']}:", "",
                "| Share | Price | Slot money | Whole shares |", "|---|---|---|---|"]
        out += [f"| {w['share']} | {w['price']:,.2f} | Rs {w['money']:,.0f} | {w['shares']} |" for w in pl["wouldBuy"]]
    return out + [""]


# ---------- main ----------

def newest_daily_file(folder: Path = NSE_DAILY):
    days = sorted(p.stem for p in folder.glob("*.csv") if p.stem.isdigit() and len(p.stem) == 8)
    return datetime.strptime(days[-1], "%Y%m%d").date() if days else None


def news_veto(share: str, day: date, now: datetime | None = None, check=None):
    """Gemini news veto for a buy (src/abhi_trader/news/analyse_news.py). Only for a buy made in the last 7 days
    (news is checked as of now, so an older day being caught up is not judged by later news). Gemini is asked only
    when a saved headline about the share names a serious event."""
    from abhi_trader.news import analyse_news as news_ai
    now = now or datetime.now(INDIA)
    if (now.date() - day).days > 7:
        return None
    result = (check or news_ai.share_check)(share, now)
    if result["state"] != "no trigger":
        print(news_ai.explain(result))
    return news_ai.veto(result, "up")


def main() -> int:
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    newest = newest_daily_file()
    m = ss.load_cache() if ss.CACHE.is_file() else None
    if m is None or (newest is not None and newest > m["dates"][-1]):
        print("New daily files saved: rebuilding the price table (about 15 minutes) ...")
        ss.make_cache()
        m = ss.load_cache()
    state = load_state()
    stopped = stop_reason()
    if stopped:
        print(f"The Stop switch is ON ({stopped}): held shares are sold on time, no new share is bought.")
    rows = run(state, m, stopped, news_veto)
    append_rows(rows)
    save_state(state)
    sm = summary(state, read_rows(), m)
    sm["plan"] = plan(state, m, stopped)
    REPORT.write_text(report(sm), encoding="utf-8", newline="\n")
    tmp = DASHBOARD.with_suffix(".tmp")
    tmp.write_text(json.dumps(sm, indent=1), encoding="utf-8")
    tmp.replace(DASHBOARD)
    print(f"{len(rows)} new paper rows. Report: {REPORT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
