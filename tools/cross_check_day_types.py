"""
cross_check_day_types.py

WHAT IT DOES : Cross-checks the day types for 2017-2024: (1) works out the labels again, separately, from raw prices;
               (2) compares each label with how the day ended; (3) looks for facts that are more common on reversed
               days than on days that held. Writes docs/DAY_TYPE_CROSS_CHECK.md and a day-by-day file.
WHY NEEDED   : The owner wants to know whether each day type behaved as decided, and why when it did not.
CHANGE IT    : never change a definition below after seeing the result; add a new version and say so.
BUILD STAGE  : 4 (Analysis)
STATUS       : BUILT. A study of past days. It proves no cause, and reports no profit.
RUN          : python -I tools/cross_check_day_types.py     (after tools/segment_days.py)

DEFINITIONS, FIXED BEFORE THIS RESULT (open-to-close counts by type for 2017-2024 were partly seen before)
  Day end        : close against the previous close. up: +0.25% or more. down: -0.25% or less. flat: between.
  Held / reversed: bullish holds if up, reverses if down. bearish holds if down, reverses if up. Flat is neither.
                   sideways holds if flat. high volatility holds if the day's high-low (as a share of the previous
                   close) is above the middle value of all days. unclear expects nothing.
  Possible reason: a fact that is 10 points or more commoner on reversed than on held days, in the same direction in
                   2017-2021 AND 2022-2024, with 30 or more days in each of the two groups in each period, and beating
                   990 of 1,000 random re-sortings of reversed/held. Otherwise it is not accepted.
"""
import csv
import random
import statistics
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import list_day_types as day_types                                        # noqa: E402
import segment_days as segments                                           # noqa: E402

PAGE = ROOT / "docs" / "DAY_TYPE_CROSS_CHECK.md"
TABLE = ROOT / "data" / "quality_results" / "day_type_cross_check_2017_2024.csv"
BAND, REVERSAL_PERCENT = 0.25, 0.75
DIFFERENCE, FEWEST, SHUFFLES, MUST_BEAT = 0.10, 30, 1000, 990
PERIODS = (("2017-2021", "2017", "2021"), ("2022-2024", "2022", "2024"))
EARLY, OPEN = "before the open", "at 9:15"


def direction_again(closes: list, needed: int = 60) -> str:
    """A second, separate working of the direction rules in config/market_conditions.toml. closes: up to the
    previous day, oldest first."""
    if len(closes) < needed:
        return "unclear"
    fast, slow = sum(closes[-20:]) / 20, sum(closes[-50:]) / 50
    fast_before = sum(closes[-25:-5]) / 20
    steps = [b - a for a, b in zip(closes[-21:-1], closes[-20:])]
    net, travelled = closes[-1] - closes[-21], sum(abs(s) for s in steps)
    straight = abs(net) / travelled if travelled else 0.0
    if straight >= 0.30:
        if net and max(s / net for s in steps) > 0.50:
            return "unclear"
        if closes[-1] > fast > slow and fast > fast_before:
            return "bullish"
        if closes[-1] < fast < slow and fast < fast_before:
            return "bearish"
    if straight <= 0.20 and abs(fast / slow - 1) * 100 <= 2.0:
        return "sideways"
    return "unclear"


def ending(change: float) -> str:
    return "up" if change >= BAND else "down" if change <= -BAND else "flat"


def verdict(kind: str, end: str, swing: float, middle_swing: float) -> str:
    if kind in ("bullish", "bearish"):
        good = "up" if kind == "bullish" else "down"
        return "held" if end == good else "flat" if end == "flat" else "reversed"
    if kind == "sideways":
        return "held" if end == "flat" else "did not hold"
    if kind == "high volatility":
        return "held" if swing > middle_swing else "did not hold"
    return "no expectation"


def facts(kind: str, row: dict, past: list, vix: list, gap, open_up) -> dict:
    """{(moment, wording): True/False/None}. "Against" means against the day's label. past: bars before the day."""
    side = 1 if kind == "bullish" else -1
    last, before = past[-1], past[-2]
    move = (last["close"] / before["close"] - 1) * 100
    place = (last["close"] - last["low"]) / (last["high"] - last["low"]) if last["high"] > last["low"] else None
    against_strength = "broad down" if side > 0 else "broad up"
    stretched = "stretched up" if side > 0 else "stretched down"
    return {
        (EARLY, "Came after a weekend or holiday"): row["closed"] != "one night",
        (EARLY, "Most shares moved against the label the previous day"):
            None if row["share_strength"] == "unknown" else row["share_strength"] == against_strength,
        (EARLY, "Price already stretched far in the label's direction"):
            None if row["stretch"] == "unknown" else row["stretch"] == stretched,
        (EARLY, "Previous day had a wide range"):
            None if row["previous_range"] == "unknown" else row["previous_range"] == "wide",
        (EARLY, "NIFTY moved against the label the previous day (0.25%+)"): side * move <= -BAND,
        (EARLY, "NIFTY made a big move WITH the label the previous day (1%+)"): side * move >= 1.0,
        (EARLY, "Previous close was in the weak third of its range (for the label)"):
            None if place is None else (place if side > 0 else 1 - place) <= 1 / 3,
        (EARLY, "India VIX was high or extreme"):
            None if row["vix_state"] == "unknown" else row["vix_state"] in ("high", "extreme"),
        (EARLY, "India VIX rose 5% or more the previous day"):
            None if len(vix) < 2 or None in vix else (vix[-1] / vix[-2] - 1) * 100 >= 5.0,
        (OPEN, "Opened against the label (gap 0.5%+)"): None if gap is None else side * gap <= -0.5,
        (OPEN, "Opened far WITH the label (gap 0.5%+)"): None if gap is None else side * gap >= 0.5,
        (OPEN, "At the open, most large shares went against the label (65%+)"):
            None if open_up is None else (1 - open_up if side > 0 else open_up) >= 0.65,
    }


def compare(rows: list, name, shuffles: int = SHUFFLES, seed: int = 1) -> dict:
    """rows: [(year, reversed True/False, {fact: value})] for one label. Applies the written rule to one fact."""
    usable = [(y, r, f[name]) for y, r, f in rows if f.get(name) is not None]
    result = {"periods": [], "accepted": False}
    share = lambda values: sum(values) / len(values) if values else None
    for label, first, last in PERIODS:
        inside = [(r, v) for y, r, v in usable if first <= y <= last]
        turned, kept = [v for r, v in inside if r], [v for r, v in inside if not r]
        with_fact, without = [r for r, v in inside if v], [r for r, v in inside if not v]
        result["periods"].append({"name": label, "reversed": len(turned), "held": len(kept), "on_reversed": share(turned),
                                  "on_held": share(kept), "with_fact": len(with_fact), "rate_with": share(with_fact),
                                  "rate_without": share(without)})
    gaps = [None if p["on_reversed"] is None or p["on_held"] is None else p["on_reversed"] - p["on_held"]
            for p in result["periods"]]
    enough = all(min(p["reversed"], p["held"]) >= FEWEST for p in result["periods"])
    result["gaps"], result["enough"] = gaps, enough
    if not enough or not all(g is not None and abs(g) >= DIFFERENCE - 1e-9 for g in gaps) or gaps[0] * gaps[1] < 0:
        return result
    turned_flags, values = [r for _y, r, _v in usable], [v for _y, _r, v in usable]

    def size(flags):
        return abs(share([v for r, v in zip(flags, values) if r]) - share([v for r, v in zip(flags, values) if not r]))

    real, pick, mixed, beaten = size(turned_flags), random.Random(seed), list(turned_flags), 0
    for _ in range(shuffles):
        pick.shuffle(mixed)
        beaten += real > size(mixed)
    result["beaten"] = beaten
    result["accepted"] = beaten >= MUST_BEAT * shuffles / SHUFFLES
    return result


def percent(value) -> str:
    return "-" if value is None else f"{value:.0%}"


def after_open(days: list) -> list:
    """Follow-up added AFTER the first result. The two 9:15 facts are part of the day's change from the previous
    close, so this asks what happened from the open onwards. Bullish days only."""
    bullish = [d for d in days if d["type"] == "bullish"]
    groups = (("All bullish days", bullish),
              ("Opened 0.5% or more down", [d for d in bullish if d["warn_gap"]]),
              ("65% or more of large shares opened down", [d for d in bullish if d["warn_shares"]]),
              ("Neither warning", [d for d in bullish if not d["warn_gap"] and not d["warn_shares"]]))
    out = ["", "## 7. Follow-up, added after seeing the result: what happened AFTER the open?", "",
           "The two accepted facts are already inside the day's change from the previous close. A warning helps at "
           "9:15 only if the price then goes on falling more often than usual. Bullish days:", "",
           "| Group | Years | Days | Ended down from previous close | From the open: up / flat / down | Average open to close |",
           "|---|---|---|---|---|---|"]
    for title, chosen in groups:
        for label, first, last in PERIODS:
            group = [d for d in chosen if first <= d["day"][:4] <= last]
            n = len(group) or 1
            rest = Counter(d["open_end"] for d in group)
            out.append(f"| {title} | {label} | {len(group)} | {sum(d['end'] == 'down' for d in group) / n:.0%} | "
                       f"{rest['up'] / n:.0%} / {rest['flat'] / n:.0%} / {rest['down'] / n:.0%} | "
                       f"{sum(d['open_to_close_percent'] for d in group) / n:+.2f}% |")
    return out


def build_page(days: list, mismatches: list, checked: int, tests: dict) -> str:
    kinds = ("bullish", "bearish", "sideways", "high volatility", "unclear")
    out = ["# Day types: cross-check, 2017 to 2024", "",
           "Made by `tools/cross_check_day_types.py`; definitions are written at the top of that file. A study of past "
           "days: **it proves no cause and reports no profit.** 2025 and 2026 are not used.", "",
           "## 1. Were the labels worked out correctly?", "",
           f"The labels were worked out a second time, by separate code, from the raw NIFTY and VIX closes: "
           f"**{checked - len(mismatches):,} of {checked:,} agree** ({len(mismatches)} differ)."]
    if mismatches:
        out.append("Differences (day, saved, second working): "
                   + "; ".join(f"{d} {a} / {b}" for d, a, b in mismatches[:20]))
    out += ["", "## 2. How each type ended (close against previous close)", "",
            "| Type | Days | Ended up | Flat | Ended down | Open-to-close up / flat / down |", "|---|---|---|---|---|---|"]
    for kind in kinds + ("ALL DAYS",):
        group = [d for d in days if kind == "ALL DAYS" or d["type"] == kind]
        n = len(group) or 1
        full, intra = Counter(d["end"] for d in group), Counter(d["open_end"] for d in group)
        out.append(f"| {kind} | {len(group):,} | {full['up'] / n:.0%} | {full['flat'] / n:.0%} | {full['down'] / n:.0%} | "
                   f"{intra['up'] / n:.0%} / {intra['flat'] / n:.0%} / {intra['down'] / n:.0%} |")
    out += ["", "## 3. Did the type hold? By year", "", "| Year | " + " | ".join(
        ["bullish: held / flat / reversed", "bearish: held / flat / reversed", "sideways: stayed flat",
         "high volatility: big swing"]) + " |", "|---|---|---|---|---|"]
    for year in sorted({d["day"][:4] for d in days}) + ["All"]:
        cells = []
        for kind in kinds[:4]:
            group = [d for d in days if d["type"] == kind and (year == "All" or d["day"].startswith(year))]
            count = Counter(d["verdict"] for d in group)
            if not group:
                cells.append("no days")
            elif kind in ("bullish", "bearish"):
                cells.append(f"{count['held']} / {count['flat']} / {count['reversed']} of {len(group)}")
            else:
                cells.append(f"{count['held']} of {len(group)} ({count['held'] / len(group):.0%})")
        out.append(f"| {year} | " + " | ".join(cells) + " |")
    flat_all = sum(d["end"] == "flat" for d in days) / len(days)
    out += ["", f"For comparison, among all days {flat_all:.0%} ended flat and 50% had a swing above the middle value.",
            "", "## 4. The reversal type (during the day)", "",
            f"NIFTY went {REVERSAL_PERCENT}% or more against the label, measured from the open, at some time:", "",
            "| Type | Days | Had that move against it | ...of those, still ended with the label | ...ended against it |",
            "|---|---|---|---|---|"]
    for kind in ("bullish", "bearish"):
        group = [d for d in days if d["type"] == kind]
        hit = [d for d in group if d["during_reversal"]]
        count = Counter(d["verdict"] for d in hit)
        out.append(f"| {kind} | {len(group)} | {len(hit)} ({len(hit) / max(1, len(group)):.0%}) | {count['held']} | "
                   f"{count['reversed']} |")
    out += ["", "## 5. Why did days reverse? Testing each possible reason", "",
            "For each fact: how often it appeared on **reversed** days and on days that **held**. A reason that appears "
            "just as often on both explains nothing."]
    accepted = []
    for kind, found in tests.items():
        out += ["", f"### {kind} days", "",
                "| Known | Fact | " + " | ".join(f"{p}: on reversed / on held" for p, _a, _b in PERIODS)
                + " | " + " | ".join(f"{p}: chance of reversal with / without the fact" for p, _a, _b in PERIODS)
                + " | Accepted |", "|---|---|---|---|---|---|---|"]
        for (moment, wording), r in found.items():
            a, b = r["periods"]
            note = "**yes**" if r["accepted"] else "no" if r["enough"] else "too few days"
            out.append(f"| {moment} | {wording} | {percent(a['on_reversed'])} / {percent(a['on_held'])} | "
                       f"{percent(b['on_reversed'])} / {percent(b['on_held'])} | {percent(a['rate_with'])} / "
                       f"{percent(a['rate_without'])} ({a['with_fact']} days with) | {percent(b['rate_with'])} / "
                       f"{percent(b['rate_without'])} ({b['with_fact']} days with) | {note} |")
            if r["accepted"]:
                accepted.append(f"{kind}: {wording} ({moment})")
        sizes = found[next(iter(found))]["periods"]
        out.append("")
        out.append("Days compared: " + "; ".join(f"{p['name']}: {p['reversed']} reversed, {p['held']} held" for p in sizes))
    out += ["", "## 6. Result", "",
            f"**{len(accepted)} of {sum(len(f) for f in tests.values())} facts met the rule.**"
            + (" " + "; ".join(accepted) if accepted else "")]
    out += after_open(days)
    out += ["", "## Limits", "",
            "- A fact that passes goes together with reversals. It does not show it caused them.",
            "- News, global markets, FII flows and events are not in the saved project data, so a news reason cannot be "
            "seen here.",
            "- The 9:15 facts use the saved NIFTY open, which has not been confirmed against NSE's index files.",
            "- Several facts are tried; one can pass by luck."]
    return "\n".join(out) + "\n"


def main() -> int:
    table = segments.read(segments.TABLE)
    bars = [{"day": r["datetime"][:10], **{k: float(r[k]) for k in ("open", "high", "low", "close")}}
            for r in segments.read(day_types.NIFTY)]
    bars = [b for b in bars if date.fromisoformat(b["day"]).weekday() < 5]
    position = {b["day"]: i for i, b in enumerate(bars)}
    vix = {r["datetime"][:10]: float(r["close"]) for r in segments.read(day_types.VIX)}
    print("Reading NSE daily files for the opening of large shares ...")
    open_up, previous_top = {}, []
    for path in sorted(segments.DAILY.glob("*.csv")):
        if not (path.stem.isdigit() and "20161201" <= path.stem <= "20241231"):
            continue
        day = f"{path.stem[:4]}-{path.stem[4:6]}-{path.stem[6:]}"
        if date.fromisoformat(day).weekday() >= 5:
            continue
        rows = {r["symbol"]: r for r in segments.read(path) if r["series"] == "EQ" and float(r["prevclose"]) > 0}
        seen = [rows[s] for s in previous_top if s in rows]          # chosen from the PREVIOUS day's trading
        if len(seen) >= 70:
            open_up[day] = sum(float(r["open"]) > float(r["prevclose"]) for r in seen) / len(seen)
        previous_top = sorted(rows, key=lambda s: (-float(rows[s]["value"]), s))[:100]

    swings = {r["day"]: (bars[position[r["day"]]]["high"] - bars[position[r["day"]]]["low"])
              / bars[position[r["day"]] - 1]["close"] * 100 for r in table if r["day"] in position}
    middle = statistics.median(swings.values())
    days, mismatches, checked, groups = [], [], 0, {"bullish": [], "bearish": []}
    for row in table:
        if row["day"] not in position:
            continue
        i = position[row["day"]]
        today, past = bars[i], bars[:i]
        earlier_vix = [vix.get(past[-2]["day"]), vix.get(past[-1]["day"])]
        jumpy = (earlier_vix[1] is not None and earlier_vix[1] >= 25.0) or (
            None not in earlier_vix and (earlier_vix[1] / earlier_vix[0] - 1) * 100 >= 10.0)
        again = "high volatility" if jumpy else direction_again([b["close"] for b in past[-70:]])
        checked += 1
        if again != row["main_type"]:
            mismatches.append((row["day"], row["main_type"], again))
        kind = row["main_type"]
        change = (today["close"] / past[-1]["close"] - 1) * 100
        from_open = (today["close"] / today["open"] - 1) * 100
        against = ((today["low"] / today["open"] - 1) * 100 <= -REVERSAL_PERCENT if kind == "bullish" else
                   (today["high"] / today["open"] - 1) * 100 >= REVERSAL_PERCENT if kind == "bearish" else False)
        result = verdict(kind, ending(change), swings[row["day"]], middle)
        days.append({"day": row["day"], "type": kind, "second_working": again, "end": ending(change),
                     "change_percent": round(change, 2), "open_end": ending(from_open),
                     "open_to_close_percent": round(from_open, 2), "swing_percent": round(swings[row["day"]], 2),
                     "verdict": result, "during_reversal": against,
                     "warn_gap": bool(row["gap_percent"]) and float(row["gap_percent"]) <= -0.5,
                     "warn_shares": row["day"] in open_up and 1 - open_up[row["day"]] >= 0.65})
        if kind in groups and result in ("held", "reversed"):
            gap = float(row["gap_percent"]) if row["gap_percent"] else None
            found = facts(kind, row, past, earlier_vix, gap, open_up.get(row["day"]))
            groups[kind].append((row["day"][:4], result == "reversed", found))
    tests = {kind: {name: compare(rows, name) for name in rows[0][2]} for kind, rows in groups.items() if rows}
    with open(TABLE, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(days[0]))
        writer.writeheader()
        writer.writerows(days)
    PAGE.write_text(build_page(days, mismatches, checked, tests), encoding="utf-8", newline="\n")
    print(f"{len(days)} days checked; written to {PAGE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
