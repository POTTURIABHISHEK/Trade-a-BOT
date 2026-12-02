"""
build_long_term_facts.py

WHAT IT DOES : Reads every saved NSE daily file and the company-action record, works out each share's long-term
               facts, and writes them for the Long term screen (data/long_term/) with a check report.
WHY NEEDED   : The screen must only show figures worked out the same way for every share, from saved files.
CHANGE IT    : only by changing docs/LONG_TERM_PLAN.md first.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT, tested with made-up files. Reads files only: no internet, no broker, no suggestion.
RUN          : python -I long_term/build_long_term_facts.py

Information only. It writes no score or rank, and nothing in its output says buy, sell or hold.
"""
import csv
import json
import re
import shutil
import sys
import time
from bisect import bisect_left
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research_short"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import call_factors                            # noqa: E402
import check_daily_data as files              # noqa: E402
import company_facts as facts                  # noqa: E402
import corporate_actions as corporate          # noqa: E402
import dividend_record                         # noqa: E402
import factor_card                             # noqa: E402
import fundamental_factors                     # noqa: E402
import load_daily_prices as prices             # noqa: E402
import news_factors                            # noqa: E402
import technical_factors                       # noqa: E402

DAILY = ROOT / "data" / "daily_prices" / "nse_official_daily_files"
ACTIONS = ROOT / "data" / "corporate_actions"
NIFTY = ROOT / "data" / "daily_prices" / "index_sector_and_vix" / "NIFTY.csv"
COMPANIES = ROOT / "data" / "reference_lists" / "nse_listed_companies.csv"
OUT = ROOT / "data" / "long_term"
REPORT = ROOT / "docs" / "LONG_TERM_DATA_CHECK.md"
FUNDAMENTALS = OUT / "fundamentals"            # owner-saved results files (LONG_TERM_FACTORS_PLAN.md section 3)
CALLS = OUT / "calls"                          # owner-saved call transcripts (section 4)
HEADLINES = ROOT / "data" / "news_live" / "headlines.csv"
FEWEST_ROWS = 20                               # a share with fewer saved days gets no page
FUND_ISIN = "INF"                              # index funds and ETFs: approved for later, not shown yet
NOT_RIGHTS = re.compile(r"demerger|de-merger|arrangement|spin.?off|capital reduction|amalgamation", re.I)
VERSION = "long-term-facts-2"


def file_name(symbol: str) -> str:
    """The prefix keeps Windows from refusing names such as CON or NUL."""
    return f"share_{symbol}.json"


def all_daily_files(folder: Path) -> list:
    """Every saved day, 2025 and 2026 included (LONG_TERM_PLAN.md section 4)."""
    return [p for p in sorted(folder.glob("*.csv")) if len(p.stem) == 8 and p.stem.isdigit()]


def read_nifty(path: Path) -> dict:
    closes = {}
    with open(path, newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            try:
                closes[date.fromisoformat(row["datetime"][:10])] = float(row["close"])
            except (KeyError, ValueError):
                continue
    return closes


def read_companies(path: Path) -> tuple:
    """({symbol: row}, {isin: row}) from NSE's listed-companies list."""
    by_symbol, by_isin = {}, {}
    if not path.is_file():
        return by_symbol, by_isin
    with open(path, newline="", encoding="utf-8-sig") as handle:
        for raw in csv.DictReader(handle):
            row = {k.strip().upper(): (v or "").strip() for k, v in raw.items() if k}
            listed = corporate.read_date(row.get("DATE OF LISTING", ""))
            info = {"name": row.get("NAME OF COMPANY") or None, "listed": listed.isoformat() if listed else None,
                    "faceValue": row.get("FACE VALUE") or None}
            by_symbol[row.get("SYMBOL", "").upper()] = info
            by_isin[row.get("ISIN NUMBER", "").upper()] = info
    return by_symbol, by_isin


def latest_identity(path: Path) -> dict:
    """{symbol: isin} in the newest daily file."""
    return {r[0]: r[2] for r in files.read_day(path)}


def history_of(share, sessions: list) -> facts.History:
    return facts.History([sessions[d] for d in share.days], list(share.open), list(share.high), list(share.low),
                         list(share.close), list(share.real_close), list(share.value), [bool(e) for e in share.eq])


def recorded_rows(share, break_texts: dict, sessions: list) -> dict:
    """{row: kind}. A day whose only recorded change is a rights issue is RECORDED_RIGHTS."""
    def kind_of(position):
        texts = break_texts.get((share.name, sessions[position])) if position < len(sessions) else None
        if texts and all("right" in t.lower() and not NOT_RIGHTS.search(t) for t in texts):
            return facts.RECORDED_RIGHTS
        return facts.RECORDED_BREAK
    out = {}
    for position, kind in [(p, kind_of(p)) for p in share.blocked] + \
                          [(p, facts.RECORD_DISAGREES) for p in share.unclear]:
        i = bisect_left(share.days, position)
        if 0 < i < len(share.days):
            out.setdefault(i, kind)
    return out


def company_page(symbol, share, h, breaks, nifty, paid, sessions, last_market_day, identity, actions) -> dict:
    start = facts.trusted_from(breaks)
    divs = facts.dividend_rows(h, paid)
    last = len(h.days) - 1
    return {
        "symbol": symbol, "firstSymbol": share.name, **identity,
        "firstDay": h.days[0].isoformat(), "lastDay": h.days[last].isoformat(),
        "stillTrading": h.days[last] == sessions[-1], "lastClose": h.real_close[last],
        "lastSeries": "EQ" if h.eq[last] else "not EQ",
        "trustedFrom": h.days[start].isoformat(),
        "windows": facts.windows(h, breaks, nifty),
        "years": facts.year_by_year(h, breaks, nifty, [(date.fromisoformat(d["day"]), d["rupees"], d["yield"])
                                                     for d in divs], last_market_day),
        "largestFall": facts.largest_fall(h, start),
        "priceSwing": facts.price_swing(h, start),
        "yearRange": facts.year_range(h, start, sessions),
        "trading": facts.trading(h, sessions),
        "dividends": divs,
        "splitsAndBonuses": actions,
        "breaks": [{"day": b.day.isoformat(), "ratio": round(b.ratio, 4), "kind": b.kind, "untrusted": b.untrusted}
                   for b in breaks],
        "chart": facts.chart(h, start, nifty),
    }


def summary_row(page: dict) -> dict:
    w = {x["years"]: x for x in page["windows"]}
    return {
        "symbol": page["symbol"], "name": page["name"], "lastDay": page["lastDay"], "lastClose": page["lastClose"],
        "stillTrading": page["stillTrading"], "firstDay": page["firstDay"],
        "change1": w[1]["change"], "perYear3": w[3]["perYear"], "perYear5": w[5]["perYear"],
        "perYear10": w[10]["perYear"], "largestFall": page["largestFall"]["fall"], "priceSwing": page["priceSwing"],
        "medianValue": page["trading"]["medianValue"], "daysOutsideEq": page["trading"]["daysOutsideEq"],
        "untrustedBreaks": sum(1 for b in page["breaks"] if b["untrusted"]),
    }


def load_market(paths: list, actions_folder: Path, say=print) -> tuple:
    """(sessions, shares, known_as, actions, unreadable, action_files, disagree, break_texts): adjusted prices."""
    sessions, shares, known_as = prices.build(paths, say=say)
    actions, unreadable, action_files = corporate.load(actions_folder)
    disagree = prices.adjust(sessions, shares, known_as, actions)
    break_texts = {}
    for a in actions:
        if a.symbol in known_as and a.kind == corporate.BREAK:
            position = bisect_left(sessions, a.day)                  # the ex-date, or the next market day
            if position < len(sessions):
                break_texts.setdefault((known_as[a.symbol], sessions[position]), []).append(a.text)
    return sessions, shares, known_as, actions, unreadable, action_files, disagree, break_texts


def factors_of(symbol: str, h, breaks, nifty, headlines: dict, fundamentals: Path, calls: Path) -> dict:
    """The factor readout as of the share's last saved day (LONG_TERM_FACTORS_PLAN.md)."""
    as_of = h.days[-1]
    split_days = [b.day for b in breaks]

    def price_on(day):
        i = bisect_left(h.days, day + timedelta(days=1)) - 1
        return h.real_close[i] if i >= 0 and (day - h.days[i]).days <= facts.NIFTY_ROOM_DAYS else None

    def split_between(a, b):
        return any(a < d <= b for d in split_days)
    found = technical_factors.all_factors(h, breaks, nifty) +         fundamental_factors.all_factors(fundamentals, symbol, as_of, price_on, h.real_close[-1], split_between) +         call_factors.all_factors(calls / symbol, as_of) +         news_factors.all_factors(headlines.get(symbol, []), as_of)
    return factor_card.card(as_of.isoformat(), found)


def build(daily: Path, actions_folder: Path, nifty_path: Path, companies_path: Path, out: Path, say=print,
          fundamentals: Path | None = None, calls: Path | None = None, headlines_path: Path | None = None) -> dict:
    paths = all_daily_files(daily)
    if not paths:
        raise SystemExit(f"No daily files in {daily}")
    began = time.monotonic()
    say(f"Reading {len(paths)} daily files (about 10 to 15 minutes) ...")
    sessions, shares, known_as, actions, unreadable, action_files, disagree, break_texts =         load_market(paths, actions_folder, say)
    headlines = news_factors.read_headlines(headlines_path or HEADLINES)
    fundamentals = fundamentals or out / "fundamentals"
    calls = calls or out / "calls"
    dividends, bad_dividends = dividend_record.load(actions_folder, corporate.read_date)
    nifty = facts.Nifty(read_nifty(nifty_path))
    by_symbol, by_isin = read_companies(companies_path)
    newest = latest_identity(paths[-1])
    current = {known_as[s]: s for s in newest if s in known_as}        # share name -> today's symbol
    symbols_of = {}
    for symbol, name in known_as.items():
        symbols_of.setdefault(name, set()).add(symbol)
    live_symbols = set(current.values())
    last_market_day = {}
    for day in sessions:
        last_market_day[day.year] = day
    paid_by_name, acts_by_name = {}, {}
    for d in dividends:
        if d.symbol in known_as:
            paid_by_name.setdefault(known_as[d.symbol], []).append(d)
    for a in actions:
        if a.symbol in known_as and a.kind == corporate.SPLIT:
            acts_by_name.setdefault(known_as[a.symbol], []).append(
                {"day": a.day.isoformat(), "factor": round(a.factor, 6), "text": a.text})

    if out.exists():
        shutil.rmtree(out / "companies", ignore_errors=True)
    (out / "companies").mkdir(parents=True, exist_ok=True)
    say(f"Files read in {time.monotonic() - began:.0f} s. Working out the facts ...")
    rows, counts = [], {"shares": 0, "skipped_short": 0, "skipped_funds": 0, "with_untrusted": 0, "large_moves": 0, "untrusted": 0,
                        "untrusted_after_2024": 0}
    for name, share in sorted(shares.items()):
        if len(share.days) < FEWEST_ROWS:
            counts["skipped_short"] += 1
            continue
        if share.isin.upper().startswith(FUND_ISIN):
            counts["skipped_funds"] += 1
            continue
        symbol = current.get(name) or name
        if name not in current and name in live_symbols:          # a symbol now used by another, trading share
            symbol = f"{name}-{sessions[share.days[-1]].year}"
        isin = newest.get(symbol) or share.isin or None
        info = by_symbol.get(symbol) or (by_isin.get(isin) if isin else None) or \
            next((by_symbol[s] for s in symbols_of.get(name, ()) if s in by_symbol), None) or {}
        identity = {"name": info.get("name"), "isin": isin, "listed": info.get("listed"),
                    "faceValue": info.get("faceValue"), "otherSymbols": sorted(symbols_of.get(name, set()) - {symbol})}
        h = history_of(share, sessions)
        breaks = facts.find_breaks(h, recorded_rows(share, break_texts, sessions), files.nearest_ratio)
        paid = sorted(paid_by_name.get(name, []), key=lambda d: d.day)
        page = company_page(symbol, share, h, breaks, nifty, paid, sessions, last_market_day, identity,
                            sorted(acts_by_name.get(name, []), key=lambda a: a["day"]))
        page["factors"] = factors_of(symbol, h, breaks, nifty, headlines, fundamentals, calls)
        (out / "companies" / file_name(symbol)).write_text(json.dumps(page, separators=(",", ":")), encoding="utf-8")
        rows.append(summary_row(page))
        untrusted = [b for b in breaks if b.untrusted]
        counts["shares"] += 1
        counts["with_untrusted"] += bool(untrusted)
        counts["untrusted"] += len(untrusted)
        counts["untrusted_after_2024"] += sum(1 for b in untrusted if b.day > corporate.LAST_ALLOWED)
        counts["large_moves"] += sum(1 for b in breaks if not b.untrusted)
    action_years = sorted(corporate.years_covered(actions))
    summary = {
        "version": VERSION, "builtAt": datetime.now().astimezone().isoformat(timespec="seconds"),
        "firstDay": sessions[0].isoformat(), "lastDay": sessions[-1].isoformat(), "marketDays": len(sessions),
        "actionsCover": f"{action_years[0]}-{action_years[-1]}" if action_years else None,
        "niftyFrom": nifty.days[0].isoformat() if nifty.days else None,
        "niftyTo": nifty.days[-1].isoformat() if nifty.days else None,
        "counts": counts, "companies": rows,
    }
    (out / "summary.json").write_text(json.dumps(summary, separators=(",", ":")), encoding="utf-8")
    return {"summary": summary, "unreadable": unreadable, "bad_dividends": bad_dividends, "disagree": disagree,
            "action_files": action_files, "dividends": len(dividends), "files": len(paths)}


def report(result: dict) -> str:
    s, c = result["summary"], result["summary"]["counts"]
    return "\n".join([
        "# Long term facts: data check", "",
        f"Made by `long_term/build_long_term_facts.py` ({s['version']}) on {s['builtAt'][:16].replace('T', ' ')}. "
        "Rules: `LONG_TERM_PLAN.md`. Information only.", "",
        "| Item | Value |", "|---|---|",
        f"| Daily files read | {result['files']:,} ({s['firstDay']} to {s['lastDay']}) |",
        f"| Shares with a page | {c['shares']:,} (skipped: under {FEWEST_ROWS} saved days {c['skipped_short']:,}; "
        f"index funds and ETFs, for later, {c['skipped_funds']:,}) |",
        f"| Still trading on {s['lastDay']} | {sum(1 for r in s['companies'] if r['stillTrading']):,} |",
        f"| Company-action files | {len(result['action_files'])} (years {s['actionsCover']}) |",
        f"| Split or bonus lines that could not be read | {len(result['unreadable'])} |",
        f"| Dividends read | {result['dividends']:,} (unreadable dividend lines: {len(result['bad_dividends'])}) |",
        f"| Splits whose record disagrees with the price | {len(result['disagree'])} |",
        f"| Untrusted price breaks | {c['untrusted']:,} in {c['with_untrusted']:,} shares; "
        f"{c['untrusted_after_2024']:,} after 2024 (no action record yet) |",
        f"| Other large overnight moves (shown, not blocking) | {c['large_moves']:,} |",
        f"| NIFTY closes | {s['niftyFrom']} to {s['niftyTo']} |", "",
        "## What this means", "",
        "- A figure spanning an untrusted break is shown as **not known**. Most breaks after 2024 should go once NSE's "
        "2025-2026 company-action file is saved.",
        "- Returns are price only. Dividends are listed per year (2016-2024) beside them.",
        "- No company results, profit, debt or ownership are saved: those parts of the screen say not known.", "",
        "## Dividend lines not read (first 20)", "",
        *([f"- {f} {sym} {d}: {p}" for f, sym, d, p in result["bad_dividends"][:20]] or ["- none"]), "",
    ])


def main() -> int:
    result = build(DAILY, ACTIONS, NIFTY, COMPANIES, OUT, fundamentals=FUNDAMENTALS, calls=CALLS, headlines_path=HEADLINES)
    REPORT.write_text(report(result), encoding="utf-8", newline="\n")
    c = result["summary"]["counts"]
    print(f"\nDone: {c['shares']:,} share pages in {OUT}\nReport: {REPORT}")
    print("Open the dashboard (Open Dashboard.bat) and choose Long term.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
