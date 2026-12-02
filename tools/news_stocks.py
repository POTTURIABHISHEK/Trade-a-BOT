"""
news_stocks.py

WHAT IT DOES : The news -> stock pipeline. Every step is shown and recorded:
               STEP 1 NEWS      : stocks with clearly bullish or bearish news since the previous close (headline
                                  names matched to the 48 large NIFTY shares by fixed aliases; 2+ headlines, average
                                  score +-0.5 or beyond; at most 5 each way, as config/trading_rules.toml says);
               STEP 2 DAY       : does the news side agree with today's in-day call (bullish / bearish)?
               STEP 3 SITUATION : is there an attached, tested STOCK situation (a rule card with direction "buy" or
                                  "short" that is usable)? Today there is none, so the decision is always WATCH;
               DECISION         : TRADE only if all three agree; otherwise WATCH (recorded, never traded).
               With live prices (Live Paper Day) each candidate's price is saved when found and at the close, so the
               record shows whether "news + day agree" really moved the stock: the evidence a stock situation needs.
WHY NEEDED   : Owner (1 Dec 2026): news can suggest stocks, but it is never the final condition; the system must check
               the situation and trade only if the situation aligns.
CHANGE IT    : ALIASES (names in headlines); MIN_HEADLINES / MIN_SCORE / MAX_EACH (fixed 1 Dec 2026, before results).
BUILD STAGE  : 4 (Analysis)
STATUS       : BUILT. Watch only: no stock situation has passed a test, so no stock trade is ever suggested.
RUN          : Live Day Check option 11; Live Paper Day (at each checkpoint after the news view)
"""
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import live_day_check as live                                               # noqa: E402
import news_check                                                           # noqa: E402

MIN_HEADLINES, MIN_SCORE, MAX_EACH = 2, 0.5, 5
FIELDS = ("made_at", "symbol", "news_side", "headlines", "score", "day_call", "agrees", "situation", "decision",
          "price_found", "price_close", "move_percent", "example")
# Fixed names that headlines use for the 48 large NIFTY shares (tools/intraday_nifty_copy.py SHARES).
ALIASES = {
    "RELIANCE": ("Reliance Industries", "Reliance", "RIL"), "HDFCBANK": ("HDFC Bank",), "ICICIBANK": ("ICICI Bank",),
    "INFY": ("Infosys",), "TCS": ("TCS", "Tata Consultancy"), "BHARTIARTL": ("Bharti Airtel", "Airtel"),
    "LT": ("Larsen & Toubro", "Larsen", "L&T"), "ITC": ("ITC",), "SBIN": ("State Bank of India", "SBI"),
    "KOTAKBANK": ("Kotak Mahindra Bank", "Kotak Bank", "Kotak Mahindra"), "AXISBANK": ("Axis Bank",),
    "HINDUNILVR": ("Hindustan Unilever", "HUL"), "BAJFINANCE": ("Bajaj Finance",), "M&M": ("Mahindra & Mahindra", "M&M"),
    "MARUTI": ("Maruti Suzuki", "Maruti"), "SUNPHARMA": ("Sun Pharma",), "NTPC": ("NTPC",),
    "ULTRACEMCO": ("UltraTech Cement", "UltraTech"), "TITAN": ("Titan",), "POWERGRID": ("Power Grid",),
    "ASIANPAINT": ("Asian Paints",), "ONGC": ("ONGC",), "TATASTEEL": ("Tata Steel",), "HCLTECH": ("HCL Tech", "HCLTech"),
    "ADANIENT": ("Adani Enterprises",), "JSWSTEEL": ("JSW Steel",), "COALINDIA": ("Coal India",),
    "BAJAJFINSV": ("Bajaj Finserv",), "NESTLEIND": ("Nestle India", "Nestle"), "WIPRO": ("Wipro",),
    "TECHM": ("Tech Mahindra",), "GRASIM": ("Grasim",), "INDUSINDBK": ("IndusInd Bank", "IndusInd"), "CIPLA": ("Cipla",),
    "DRREDDY": ("Dr Reddy", "Dr. Reddy"), "HINDALCO": ("Hindalco",), "BRITANNIA": ("Britannia",),
    "EICHERMOT": ("Eicher Motors", "Royal Enfield"), "HEROMOTOCO": ("Hero MotoCorp",),
    "APOLLOHOSP": ("Apollo Hospitals",), "DIVISLAB": ("Divi's Lab", "Divis Lab"), "BPCL": ("BPCL", "Bharat Petroleum"),
    "SBILIFE": ("SBI Life",), "HDFCLIFE": ("HDFC Life",), "TATACONSUM": ("Tata Consumer",),
    "ADANIPORTS": ("Adani Ports",), "SHRIRAMFIN": ("Shriram Finance",), "TRENT": ("Trent",),
}
# a longer name wins over a shorter one inside it ("SBI Life" is not SBI, "HDFC Life" is not HDFC Bank)
_PATTERNS = sorted(((len(a), s, re.compile(r"(?<![A-Za-z])" + re.escape(a) + r"(?![A-Za-z])", 0 if a.isupper() else re.I))
                    for s, names in ALIASES.items() for a in names), key=lambda x: -x[0])


def stocks_in(title: str) -> list:
    found, taken = [], []
    for _, symbol, pattern in _PATTERNS:
        for m in pattern.finditer(title):
            if any(a <= m.start() < b or a < m.end() <= b for a, b in taken):
                continue
            taken.append((m.start(), m.end()))
            if symbol not in found:
                found.append(symbol)
    return found


def candidates(places, now: datetime) -> list:
    """STEP 1: stocks with clear news since the previous close."""
    since = news_check.previous_close(now)
    per = {}
    if news_check.store(places).exists():
        with open(news_check.store(places), newline="", encoding="utf-8") as h:
            for r in csv.DictReader(h):
                when = datetime.fromisoformat(r["published"] or r["first_seen"])
                if not (r["first_seen"] <= now.isoformat() and since <= when <= now):
                    continue
                for s in stocks_in(r["title"]):
                    per.setdefault(s, {}).setdefault(r["title"], float(r["score"]))      # one count per title
    out = []
    for s, titles in per.items():
        scores = list(titles.values())
        avg = sum(scores) / len(scores)
        if len(scores) >= MIN_HEADLINES and abs(avg) >= MIN_SCORE:
            best = max(titles, key=lambda t: abs(titles[t]))
            out.append({"symbol": s, "news_side": "bullish" if avg > 0 else "bearish", "headlines": len(scores),
                        "score": round(avg, 2), "example": best})
    bull = sorted((c for c in out if c["news_side"] == "bullish"), key=lambda c: (-c["score"], -c["headlines"]))
    bear = sorted((c for c in out if c["news_side"] == "bearish"), key=lambda c: (c["score"], -c["headlines"]))
    return bull[:MAX_EACH] + bear[:MAX_EACH]


def stock_situations() -> list:
    """STEP 3: usable (approved, unchanged) stock rule cards. None exists today."""
    from abhi_trader.strategies.strategy_registry import load_registry
    return [c for c in load_registry().usable if c.direction in ("buy", "short")]


def decide(places, now: datetime, day_call: str = None, prices: dict = None) -> list:
    """Runs STEP 1-3 and the decision for every candidate; records each one."""
    situations = stock_situations()
    today = now.date().isoformat()
    recorded = {(r["made_at"][:10], r["symbol"]) for r in live.read_rows(file(places))}
    rows = []
    for c in candidates(places, now):
        agrees = day_call in ("bullish", "bearish") and c["news_side"] == day_call
        fitting = [s.name for s in situations if (s.direction == "buy") == (c["news_side"] == "bullish")]
        decision = "TRADE" if agrees and fitting else "WATCH"
        row = {"made_at": now.isoformat(timespec="seconds"), **{k: c[k] for k in ("symbol", "news_side", "headlines", "score")},
               "day_call": day_call or "none yet", "agrees": "yes" if agrees else "no",
               "situation": ", ".join(fitting) or "none tested", "decision": decision,
               "price_found": (prices or {}).get(c["symbol"], ""), "price_close": "", "move_percent": "",
               "example": c["example"][:160]}
        if (today, c["symbol"]) not in recorded:                       # recorded once a day, when first found
            live.append_row(file(places), FIELDS, row)
        rows.append(row)
    return rows


def file(places) -> Path:
    return news_check.folder(places) / "news_candidates.csv"


def explain(rows: list) -> str:
    out = ["NEWS -> STOCK CHECK (news finds candidates; it is never the final condition)"]
    if not rows:
        return out[0] + "\n  No stock has clear news since the previous close (2+ headlines, average +-0.5)."
    for r in rows:
        out.append(f"  {r['symbol']:<11} news {r['news_side']} ({r['headlines']} headlines, {float(r['score']):+.2f}) | "
                   f"day: {r['day_call']} -> {'agrees' if r['agrees'] == 'yes' else 'does not agree'} | "
                   f"situation: {r['situation']} | {r['decision']}")
        out.append(f"             e.g. {r['example'][:110]}")
    out.append("  TRADE needs all three: clear news, the day agreeing, and a tested stock situation. "
               "No stock situation has passed a test yet, so every candidate is WATCH (recorded for evidence).")
    return "\n".join(out)


def record_close(places, day: str, prices: dict) -> int:
    """Fills the closing price and move for today's candidates. Returns how many were filled."""
    path = file(places)
    rows = live.read_rows(path)
    n = 0
    for r in rows:
        if r["made_at"][:10] == day and not r["price_close"] and r["price_found"] and r["symbol"] in prices:
            r["price_close"] = prices[r["symbol"]]
            r["move_percent"] = round((float(prices[r["symbol"]]) / float(r["price_found"]) - 1) * 100, 3)
            n += 1
    if n:
        with open(path, "w", newline="", encoding="utf-8") as h:
            w = csv.DictWriter(h, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)
    return n


def todays_call(places, today):
    import situation_check
    row = situation_check.todays_call(places, today)
    return row["result"] if row else None


if __name__ == "__main__":
    now = datetime.now(live.INDIA)
    print(explain(decide(live.Places(), now, todays_call(live.Places(), now.date()))))
