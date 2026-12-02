"""
check_index_prices.py

WHAT IT DOES : Checks the saved NIFTY daily prices: (1) no broken rows, (2) no missing NSE weekdays, (3) closes agree
               with two other readings from the saved options file. Writes docs/INDEX_PRICE_CHECK.md.
WHY NEEDED   : Every day label is worked out from these prices.
CHANGE IT    : the limits below were written before the first run; do not loosen them to make a check pass.
BUILD STAGE  : 3 (Data)
STATUS       : BUILT. Checks closes only. The open, high and low are NOT confirmed by this.
RUN          : python -I tools/check_index_prices.py

LIMITS, FIXED BEFORE THE FIRST RUN
  broken row     : any price 0 or less, high below open/close/low, or low above open/close.
  index value    : the options file's "underlying" column (2022-2024 days that have it): within 0.10% of the close.
  call/put value : nearest expiry; the strike where call and put closes are closest; strike + call - put. This is a
                   price for expiry day, so a small gap is normal: within 0.50% of the close.
  A reading passes when at least 99% of its compared days are within its limit.
"""
import csv
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NIFTY = ROOT / "data" / "daily_prices" / "index_sector_and_vix" / "NIFTY.csv"
OPTIONS = ROOT / "data" / "options_end_of_day" / "index_options_daily.csv"
DAILY = ROOT / "data" / "daily_prices" / "nse_official_daily_files"
PAGE = ROOT / "docs" / "INDEX_PRICE_CHECK.md"
VALUE_LIMIT, PARITY_LIMIT, NEEDED = 0.10, 0.50, 0.99


def broken(bar: dict) -> bool:
    o, h, l, c = (bar[k] for k in ("open", "high", "low", "close"))
    edge = 0.01                                               # saved prices carry tiny rounding differences
    return min(o, h, l, c) <= 0 or h + edge < max(o, c, l) or l - edge > min(o, c)


def parity(pairs: dict):
    """pairs: {strike: {"CE": price, "PE": price}}. The level the closest call/put pair points to, or None."""
    full = [(abs(v["CE"] - v["PE"]), k, v) for k, v in pairs.items() if "CE" in v and "PE" in v]
    if not full:
        return None
    _gap, strike, prices = min(full, key=lambda item: item[:2])
    return strike + prices["CE"] - prices["PE"]


def compare(closes: dict, readings: dict, limit: float) -> dict:
    shared = sorted(set(closes) & set(readings))
    gaps = {d: abs(closes[d] / readings[d] - 1) * 100 for d in shared}
    outside = sorted((d for d in shared if gaps[d] > limit), key=lambda d: -gaps[d])
    return {"days": len(shared), "outside": [(d, gaps[d]) for d in outside], "limit": limit,
            "middle": sorted(gaps.values())[len(gaps) // 2] if gaps else None,
            "passed": bool(shared) and 1 - len(outside) / len(shared) >= NEEDED}


def read_options(path: Path, first: str, last: str):
    values, nearest = {}, {}
    with open(path, newline="", encoding="utf-8") as handle:
        for r in csv.DictReader(handle):
            day = r["date"]
            if r["symbol"] != "NIFTY" or not first <= day <= last:
                continue
            if r["underlying"] and float(r["underlying"]) > 0:
                values[day] = float(r["underlying"])
            expiry = r["expiry"]
            if expiry < day or not r["close"] or float(r["close"]) <= 0 or float(r["volume"] or 0) <= 0:
                continue
            held = nearest.get(day)
            if held is None or expiry < held[0]:
                held = nearest[day] = (expiry, {})
            if expiry == held[0]:
                held[1].setdefault(float(r["strike"]), {})[r["type"]] = float(r["close"])
    implied = {d: parity(pairs) for d, (_e, pairs) in nearest.items()}
    return values, {d: v for d, v in implied.items() if v}


def build_page(total: int, bad: list, missing: list, results: dict) -> str:
    out = ["# NIFTY daily price check", "",
           "Made by `tools/check_index_prices.py`; limits are at the top of that file.", "",
           "| Check | Result |", "|---|---|",
           f"| Broken rows, 2017-2024 | {len(bad)} of {total:,}{' : ' + ', '.join(bad[:10]) if bad else ''} |",
           f"| NSE weekdays with a share file but no NIFTY row, 2017-2024 | {len(missing)}"
           f"{' : ' + ', '.join(missing[:10]) if missing else ''} |", "",
           "## Closing prices, 2022-2024", "",
           "| Reading | Days compared | Typical gap | Limit | Days outside | Passed |", "|---|---|---|---|---|---|"]
    for name, r in results.items():
        middle = "-" if r["middle"] is None else f"{r['middle']:.3f}%"
        out.append(f"| {name} | {r['days']} | {middle} | {r['limit']:.2f}% | {len(r['outside'])} | "
                   f"{'**yes**' if r['passed'] else '**no**'} |")
    for name, r in results.items():
        if r["outside"]:
            out += ["", f"Largest outside, {name}: " + ", ".join(f"{d} ({g:.2f}%)" for d, g in r["outside"][:10])]
    out += ["", "## What this does not show", "",
            "- **Open, high and low are not confirmed.** NSE's NIFTY 50 files for 2017-2024 are still needed for that.",
            "- Closes for 2017-2021 are not compared (no options file for those years).",
            "- The options file also comes from NSE, so this shows the two saved sets agree."]
    return "\n".join(out) + "\n"


def main() -> int:
    with open(NIFTY, newline="", encoding="utf-8") as handle:
        bars = {r["datetime"][:10]: {k: float(r[k]) for k in ("open", "high", "low", "close")}
                for r in csv.DictReader(handle) if "2017-01-01" <= r["datetime"][:10] <= "2024-12-31"}
    bars = {d: b for d, b in bars.items() if date.fromisoformat(d).weekday() < 5}
    nse = {f"{p.stem[:4]}-{p.stem[4:6]}-{p.stem[6:]}" for p in DAILY.glob("*.csv")
           if p.stem.isdigit() and "20170101" <= p.stem <= "20241231"}
    if len(nse) < 1500:                        # eight years: comparing against nothing must never look like a pass
        raise SystemExit(f"Stopped: only {len(nse)} NSE daily files found in {DAILY}")
    missing = sorted(d for d in nse - set(bars) if date.fromisoformat(d).weekday() < 5)
    print(f"Compared with {sum(date.fromisoformat(d).weekday() < 5 for d in nse)} NSE weekday files.")
    print("Reading the options file ...")
    values, implied = read_options(OPTIONS, "2022-01-01", "2024-12-31")
    closes = {d: b["close"] for d, b in bars.items()}
    results = {"Index value in the options file": compare(closes, values, VALUE_LIMIT),
               "Level from call and put prices": compare(closes, implied, PARITY_LIMIT)}
    PAGE.write_text(build_page(len(bars), sorted(d for d, b in bars.items() if broken(b)), missing, results),
                    encoding="utf-8", newline="\n")
    print(PAGE.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
