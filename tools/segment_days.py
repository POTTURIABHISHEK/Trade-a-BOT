"""
segment_days.py

WHAT IT DOES : Puts every 2017-2024 trading day into the segments that saved data can support, using only what was
               known before the trade day (or at 9:15 for the opening gap). Checks NIFTY's opening price against the
               NIFTYBEES fund. Writes docs/DAY_SEGMENTS.md and data/quality_results/day_segments_2017_2024.csv.
WHY NEEDED   : The owner wants one full picture of what is known about the nature of each past day.
CHANGE IT    : only after changing docs/FACTOR_TEST_PLAN.md, never because of a result.
BUILD STAGE  : 4 (Analysis)
STATUS       : BUILT. It describes days only. It reports no outcome and no profit, and proves no prediction.
RUN          : python -I tools/segment_days.py

2025 and 2026 are not listed.
"""
import csv
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import list_day_types as day_types                                        # noqa: E402

DAILY = ROOT / "data" / "daily_prices" / "nse_official_daily_files"
OPTIONS = ROOT / "data" / "options_end_of_day" / "index_options_daily.csv"
TABLE = ROOT / "data" / "quality_results" / "day_segments_2017_2024.csv"
PAGE = ROOT / "docs" / "DAY_SEGMENTS.md"
FIRST, LAST = date(2017, 1, 1), date(2024, 12, 31)
GAP_PERCENT, TOP_SHARES, FEWEST_SHARES, BROAD = 0.5, 500, 150, 0.65
NORMAL_DAYS, NARROW_OF, WIDE_TIMES, STRETCH = 20, 7, 1.5, 2.0
DIFFERENT_GAP, ALLOWED_DIFFERENT = 0.5, 0.03          # step 0 of the factor test plan
UNKNOWN = "unknown"
SEGMENTS = {"main_type": "Main day type", "closed": "Time closed", "opening_gap": "Opening gap (known 9:15)",
            "share_strength": "Share strength, previous session", "previous_range": "Previous session's range",
            "stretch": "Stretch from the 20-day average", "vix_state": "India VIX state"}


def closure(before: date, day: date) -> str:
    between = [before + timedelta(i) for i in range(1, (day - before).days)]
    if any(d.weekday() < 5 for d in between):
        return "weekday holiday"
    return "normal weekend" if between else "one night"


def gap_label(gap) -> str:
    if gap is None:
        return UNKNOWN
    return "gap up" if gap >= GAP_PERCENT else "gap down" if gap <= -GAP_PERCENT else "neither"


def share_strength(rows: list) -> str:
    """rows: one day's NSE file. The most traded EQ shares of THAT day, so later-removed shares are included."""
    shares = sorted((r for r in rows if r["series"] == "EQ" and float(r["prevclose"]) > 0),
                    key=lambda r: (-float(r["value"]), r["symbol"]))[:TOP_SHARES]
    if len(shares) < FEWEST_SHARES:
        return UNKNOWN
    up = sum(float(r["close"]) > float(r["prevclose"]) for r in shares) / len(shares)
    return "broad up" if up >= BROAD else "broad down" if up <= 1 - BROAD else "mixed"


def _range(bar) -> float:
    return (bar["high"] - bar["low"]) / bar["close"]


def range_state(bars: list) -> str:
    """bars: sessions up to and including the previous one. Its range is compared with the 20 BEFORE it."""
    if len(bars) < NORMAL_DAYS + 1:
        return UNKNOWN
    last = _range(bars[-1])
    normal = sum(_range(b) for b in bars[-NORMAL_DAYS - 1:-1]) / NORMAL_DAYS
    narrow = last < min(_range(b) for b in bars[-NARROW_OF:-1])
    wide = normal > 0 and last >= WIDE_TIMES * normal
    return "narrow" if narrow and not wide else "wide" if wide and not narrow else "neither"


def stretch_state(bars: list) -> str:
    """Previous close minus its 20-day average, counted in normal ranges of those 20 days."""
    if len(bars) < NORMAL_DAYS:
        return UNKNOWN
    recent = bars[-NORMAL_DAYS:]
    close = recent[-1]["close"]
    normal = sum(_range(b) for b in recent) / NORMAL_DAYS * close
    if normal <= 0:
        return UNKNOWN
    points = (close - sum(b["close"] for b in recent) / NORMAL_DAYS) / normal
    return "stretched up" if points >= STRETCH else "stretched down" if points <= -STRETCH else "neither"


def build_rows(labels: list, nifty: list, vix: dict, strength: dict, expiries: set) -> list:
    """labels: saved label rows. nifty: daily bars in date order, each with a "day". strength: {day: label}."""
    position = {b["day"]: i for i, b in enumerate(nifty)}
    out = []
    for index in range(1, len(labels)):
        before, today = labels[index - 1], labels[index]
        day, earlier = date.fromisoformat(today["day"]), date.fromisoformat(before["day"])
        if not FIRST <= day <= LAST:
            continue
        past = nifty[:position[earlier] + 1] if earlier in position else []        # nothing from the day itself
        opened = nifty[position[day]]["open"] if day in position else None
        gap = (opened / past[-1]["close"] - 1) * 100 if opened is not None and past else None
        jumpy = day_types.high_volatility({before["day"]: vix.get(before["day"]), labels[index - 2]["day"]:
                                           vix.get(labels[index - 2]["day"])}, before["day"],
                                          labels[index - 2]["day"]) if index >= 2 else None
        out.append({"day": today["day"],
                    "main_type": "high volatility" if jumpy else before["direction_gaps_not_checked"],
                    "closed": closure(earlier, day), "opening_gap": gap_label(gap),
                    "share_strength": strength.get(earlier, UNKNOWN), "previous_range": range_state(past),
                    "stretch": stretch_state(past), "vix_state": before["volatility_gaps_not_checked"],
                    "nifty_expiry_day": ("yes" if day in expiries else "no") if expiries and day >= min(expiries) else UNKNOWN,
                    "gap_percent": None if gap is None else round(gap, 2)})
    return out


def compare_open(nifty_gaps: dict, fund_gaps: dict) -> dict:
    """Step 0: days where the index gap and the fund's gap differ by more than 0.5 points."""
    shared = sorted(set(nifty_gaps) & set(fund_gaps))
    far = [d for d in shared if abs(nifty_gaps[d] - fund_gaps[d]) > DIFFERENT_GAP]
    same = sum(gap_label(nifty_gaps[d]) == gap_label(fund_gaps[d]) for d in shared)
    return {"shared": len(shared), "far": far, "share": len(far) / len(shared) if shared else 1.0,
            "same_label": same, "usable": bool(shared) and len(far) / len(shared) <= ALLOWED_DIFFERENT}


def build_page(rows: list, check: dict) -> str:
    years = sorted({r["day"][:4] for r in rows})
    out = ["# Past days by segment, 2017 to 2024", "",
           "Made by `tools/segment_days.py`. Definitions: `FACTOR_TEST_PLAN.md`. **No outcome is shown and no "
           "segment is proven to predict anything.** 2025 and 2026 are not listed. Every day is in "
           "`data/quality_results/day_segments_2017_2024.csv`.", "",
           f"Trading days: **{len(rows):,}** (weekend special sessions left out).", ""]
    for key, title in SEGMENTS.items():
        values = [v for v, _ in Counter(r[key] for r in rows).most_common()]
        out += [f"## {title}", "", "| Year | " + " | ".join(values) + " |", "|" + "---|" * (len(values) + 1)]
        for year in years + ["All"]:
            count = Counter(r[key] for r in rows if year == "All" or r["day"].startswith(year))
            out.append(f"| {year} | " + " | ".join(str(count[v]) for v in values) + " |")
        out.append("")
    complete = sum(all(r[k] != UNKNOWN for k in SEGMENTS) for r in rows)
    out += ["## How complete is each day?", "",
            f"**{complete:,} of {len(rows):,}** days have all seven segments known. A main type of \"unclear\" counts as "
            "known: the data was read, but the day fits no type. Expiry days are listed only from 2022.", "",
            "| Segment | Days unknown |", "|---|---|"]
    out += [f"| {title} | {sum(r[key] == UNKNOWN for r in rows)} |" for key, title in SEGMENTS.items()]
    out += ["", "## What happens when segments are joined", "",
            "\"Kinds\" are the different mixes that really occurred. A test needs about 100 days of a kind to find a "
            "pattern and 50 more to check it.", "",
            "| Segments joined | Kinds | Kinds with 100+ days | Days in those | Kinds with under 30 days |",
            "|---|---|---|---|---|"]
    keys = list(SEGMENTS)
    for number in range(1, len(keys) + 1):
        count = Counter(tuple(r[k] for k in keys[:number]) for r in rows)
        big = [n for n in count.values() if n >= 100]
        out.append(f"| {', '.join(SEGMENTS[k] for k in keys[:number])} | {len(count)} | {len(big)} | "
                   f"{sum(big):,} ({sum(big) / len(rows):.0%}) | {sum(n < 30 for n in count.values())} |")
    verdict = ("**within the limit**" if check["usable"] else "**over the limit: the opening gap is not yet confirmed** "
               "(see the step 0 result in `FACTOR_TEST_PLAN.md`, including which price looks wrong)")
    out += ["", "## Double check of NIFTY's opening price (factor test step 0)", "",
            f"Compared with the NIFTYBEES fund in NSE's own daily files on {check['shared']:,} days. The two gaps "
            f"differ by more than {DIFFERENT_GAP} points on **{len(check['far'])} days ({check['share']:.1%})**; the limit "
            f"is {ALLOWED_DIFFERENT:.0%}: {verdict}. Both give the same gap-up / gap-down / neither label on "
            f"{check['same_label']:,} days ({check['same_label'] / max(1, check['shared']):.0%}). This shows agreement with a "
            "fund that follows the index; it does not prove either price.",
            "", "Days that differ: " + (", ".join(d.isoformat() for d in check["far"][:40]) or "none")
            + (" ..." if len(check["far"]) > 40 else ""),
            "", "## Not in these segments", "",
            "No usable saved data: GIFT Nifty and global markets, pre-open order book, event and news history, intraday "
            "option prices, order-book depth and surveillance lists, bond yields, FII positions. Saved data could "
            "support more (sector leadership, mid-cap rotation, CPR, open interest from 2022) once each has a written "
            "definition. During-day facts (breadth, volume, VWAP, reversal) are not whole-day segments."]
    return "\n".join(out) + "\n"


def read(path: Path) -> list:
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def main() -> int:
    labels = read(day_types.LABELS)
    nifty = [{"day": date.fromisoformat(r["datetime"][:10]), **{k: float(r[k]) for k in ("open", "high", "low", "close")}}
             for r in read(day_types.NIFTY)]
    nifty = [b for b in nifty if b["day"].weekday() < 5]
    vix = {r["datetime"][:10]: float(r["close"]) for r in read(day_types.VIX)}
    strength, fund = {}, {}
    print("Reading NSE daily files ...")
    for path in sorted(DAILY.glob("*.csv")):
        if not (path.stem.isdigit() and "20161101" <= path.stem <= "20241231"):
            continue
        day = date(int(path.stem[:4]), int(path.stem[4:6]), int(path.stem[6:]))
        content = read(path)
        strength[day] = share_strength(content)
        for r in content:
            if r["symbol"] == "NIFTYBEES" and r["series"] == "EQ" and float(r["prevclose"]) > 0:
                fund[day] = (float(r["open"]) / float(r["prevclose"]) - 1) * 100
    expiries = set()
    if OPTIONS.exists():
        with open(OPTIONS, newline="", encoding="utf-8") as handle:
            expiries = {date.fromisoformat(r["expiry"]) for r in csv.DictReader(handle) if r["symbol"] == "NIFTY"}
    rows = build_rows(labels, nifty, vix, strength, expiries)
    index_gaps = {date.fromisoformat(r["day"]): r["gap_percent"] for r in rows if r["gap_percent"] is not None}
    check = compare_open(index_gaps, fund)
    with open(TABLE, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    PAGE.write_text(build_page(rows, check), encoding="utf-8", newline="\n")
    print(f"{len(rows)} days written to {PAGE} and {TABLE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
