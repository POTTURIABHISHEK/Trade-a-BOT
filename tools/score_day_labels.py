"""
score_day_labels.py

WHAT IT DOES : Scores the day labels given before each day against what the day actually did, 2017-2024: how often
               right, which real days were missed, what gets confused, and why days are "unclear". Writes
               docs/DAY_LABEL_SCORECARD.md.
WHY NEEDED   : The owner wants to know how much of the day labelling is guessing, what it misses and what is mixed up.
CHANGE IT    : never change a definition below after seeing the result; add a new version and say so.
BUILD STAGE  : 4 (Analysis)
STATUS       : BUILT. A study of past days. No profit figure.
RUN          : python -I tools/score_day_labels.py     (after tools/cross_check_day_types.py)

DEFINITIONS, FIXED BEFORE THIS SCORECARD (the up/flat/down shares by label were already seen in the cross-check)
  What the day really was is judged on THREE separate questions, because one day can answer all three:
  direction : close against previous close. bullish +0.25% or more; bearish -0.25% or less; sideways between.
  size      : "big swing" when (high - low) / previous close is in the top quarter of all days. This is stricter
              than the "above the middle value" used in the cross-check.
  path      : "reversal" when price went 0.75% or more to one side of the open and closed on the other side of it.
  Guessing  : the score expected if the same number of each label were handed out to random days.
"""
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import cross_check_day_types as cross                                     # noqa: E402
import list_day_types as day_types                                        # noqa: E402
import segment_days as segments                                           # noqa: E402

PAGE = ROOT / "docs" / "DAY_LABEL_SCORECARD.md"
CALLS = ("bullish", "bearish", "sideways")
LABELS = CALLS + ("high volatility", "unclear")
BAND, REVERSAL_PERCENT, BIG_SHARE = 0.25, 0.75, 0.25


def real_direction(change: float) -> str:
    return "bullish" if change >= BAND else "bearish" if change <= -BAND else "sideways"


def real_reversal(bar: dict) -> bool:
    fell = (bar["low"] / bar["open"] - 1) * 100 <= -REVERSAL_PERCENT
    rose = (bar["high"] / bar["open"] - 1) * 100 >= REVERSAL_PERCENT
    return (fell and bar["close"] > bar["open"]) or (rose and bar["close"] < bar["open"])


def why_unclear(closes: list, needed: int = 60) -> str:
    """The reason the direction rules gave no type. closes: up to the previous day."""
    if len(closes) < needed:
        return "not enough price history yet"
    fast, slow = sum(closes[-20:]) / 20, sum(closes[-50:]) / 50
    steps = [b - a for a, b in zip(closes[-21:-1], closes[-20:])]
    net, travelled = closes[-1] - closes[-21], sum(abs(s) for s in steps)
    straight = abs(net) / travelled if travelled else 0.0
    if straight >= 0.30:
        if net and max(s / net for s in steps) > 0.50:
            return "one single day made most of the move"
        return "a fairly straight move, but price and the two averages disagree"
    if straight > 0.20:
        return "in between: too uneven for a trend, too directed for sideways"
    if abs(fast / slow - 1) * 100 > 2.0:
        return "going nowhere now, but the two averages are still far apart"
    return "other"


def score(days: list) -> dict:
    """days: [{label, real, big, reversal}]. Scores the three direction labels."""
    called = [d for d in days if d["label"] in CALLS]
    total, n = len(days), len(called)
    right = sum(d["label"] == d["real"] for d in called)
    mix = Counter(d["label"] for d in called)
    real_in_called = Counter(d["real"] for d in called)
    guess = sum(mix[k] * real_in_called[k] for k in CALLS) / (n * n) if n else 0.0
    best_fixed = max((real_in_called[k] / n for k in CALLS), default=0.0) if n else 0.0
    per = {}
    for kind in CALLS:
        labelled = [d for d in days if d["label"] == kind]
        really = [d for d in days if d["real"] == kind]
        found = sum(d["label"] == kind for d in really)
        per[kind] = {"labelled": len(labelled),
                     "right": sum(d["real"] == kind for d in labelled),
                     "really": len(really), "found": found,
                     "went_to": Counter(d["label"] for d in really),
                     "base": len(really) / total if total else 0.0}
    return {"days": total, "called": n, "right": right, "guess": guess, "best_fixed": best_fixed, "per": per}


def pct(a, b) -> str:
    return "-" if not b else f"{a / b:.0%}"


def build_page(days: list) -> str:
    s = score(days)
    out = ["# Day labels: scorecard, 2017 to 2024", "",
           "Made by `tools/score_day_labels.py`; definitions are at the top of that file. Labels were given **before** "
           "each day; the real nature is read **after** it. No profit figure. 2025 and 2026 are not used.", "",
           "## 1. How often was a direction call right?", "",
           f"- A direction call (bullish, bearish or sideways) was made on **{s['called']:,} of {s['days']:,} days "
           f"({pct(s['called'], s['days'])})**. On the rest the label was unclear or high volatility.",
           f"- **Right: {s['right']:,} of {s['called']:,} ({pct(s['right'], s['called'])}).**",
           f"- Random guessing with the same number of each label: **{s['guess']:.0%}**.",
           f"- Always naming the single most common real type on those days: **{s['best_fixed']:.0%}** "
           "(this one uses hindsight to pick which type).", "",
           "| Year | Calls | Right | Random guessing |", "|---|---|---|---|"]
    for year in sorted({d["day"][:4] for d in days}):
        y = score([d for d in days if d["day"].startswith(year)])
        out.append(f"| {year} | {y['called']} | {pct(y['right'], y['called'])} | {y['guess']:.0%} |")
    out += ["", "## 2. When we said it, was it so?", "",
            "| We said | Days | It really was that | Share of ALL days that really were that |", "|---|---|---|---|"]
    for kind in CALLS:
        p = s["per"][kind]
        out.append(f"| {kind} | {p['labelled']} | {p['right']} ({pct(p['right'], p['labelled'])}) | {p['base']:.0%} |")
    out += ["", "## 3. What did we miss? Real days, and what we had called them", "",
            "| The day really was | Real days | We had said it | " + " | ".join(f"We said {k}" for k in LABELS) + " |",
            "|" + "---|" * (len(LABELS) + 3)]
    for kind in CALLS:
        p = s["per"][kind]
        out.append(f"| {kind} | {p['really']} | **{pct(p['found'], p['really'])}** | "
                   + " | ".join(f"{p['went_to'][k]} ({pct(p['went_to'][k], p['really'])})" for k in LABELS) + " |")
    big = [d for d in days if d["big"]]
    flagged = [d for d in days if d["label"] == "high volatility"]
    both = sum(d["big"] for d in flagged)
    out += ["", "## 4. Big-swing days (a separate question: how much it moved)", "",
            f"- We flagged **high volatility** on {len(flagged)} days; **{both} ({pct(both, len(flagged))})** were really "
            f"in the top quarter for swing. By chance it would be about {pct(len(big), len(days))}.",
            f"- There were **{len(big)}** real big-swing days. We flagged **{both} ({pct(both, len(big))})** and missed "
            f"**{len(big) - both}**.",
            "- Missed big-swing days had been called: "
            + ", ".join(f"{k} {n}" for k, n in Counter(d["label"] for d in big if d["label"] != "high volatility").most_common()),
            "- Real big-swing days by direction: "
            + ", ".join(f"{k} {n}" for k, n in Counter(d["real"] for d in big).most_common()),
            "", "## 5. Reversal days (a third question: the path)", "",
            f"**{sum(d['reversal'] for d in days)}** days went 0.75% or more to one side of the open and closed on the "
            "other side. No label given before the day can name them. How often each label's days turned out so:", "",
            "| Label given before | Days | Were reversal days |", "|---|---|---|"]
    for kind in LABELS:
        group = [d for d in days if d["label"] == kind]
        out.append(f"| {kind} | {len(group)} | {sum(d['reversal'] for d in group)} "
                   f"({pct(sum(d['reversal'] for d in group), len(group))}) |")
    unclear = [d for d in days if d["label"] == "unclear"]
    out += ["", "## 6. Why were days \"unclear\"?", "", "| Reason | Days | Share of unclear days |", "|---|---|---|"]
    for reason, n in Counter(d["why"] for d in unclear).most_common():
        out.append(f"| {reason} | {n} | {pct(n, len(unclear))} |")
    out += ["", "## 7. How many real days answer more than one question", "",
            "| The day really was | All | ...also a big swing | ...also a reversal |", "|---|---|---|---|"]
    for kind in CALLS:
        group = [d for d in days if d["real"] == kind]
        out.append(f"| {kind} | {len(group)} | {sum(d['big'] for d in group)} ({pct(sum(d['big'] for d in group), len(group))})"
                   f" | {sum(d['reversal'] for d in group)} ({pct(sum(d['reversal'] for d in group), len(group))}) |")
    out += ["", "## Limits", "",
            "- The 0.25% and 0.75% limits and the top-quarter rule are choices. Other limits would change the figures.",
            "- The reversal path is read from daily open, high, low and close; the time of the turn is unknown.",
            "- The saved NIFTY open and high/low were not checked against NSE's index files."]
    return "\n".join(out) + "\n"


def main() -> int:
    rows = segments.read(cross.TABLE)
    bars = [{"day": r["datetime"][:10], **{k: float(r[k]) for k in ("open", "high", "low", "close")}}
            for r in segments.read(day_types.NIFTY)]
    bars = [b for b in bars if date.fromisoformat(b["day"]).weekday() < 5]
    position = {b["day"]: i for i, b in enumerate(bars)}
    swing = {r["day"]: (bars[position[r["day"]]]["high"] - bars[position[r["day"]]]["low"])
             / bars[position[r["day"]] - 1]["close"] for r in rows}
    biggest = set(sorted(swing, key=lambda d: (-swing[d], d))[:round(len(swing) * BIG_SHARE)])
    days = []
    for r in rows:
        i = position[r["day"]]
        change = (bars[i]["close"] / bars[i - 1]["close"] - 1) * 100
        days.append({"day": r["day"], "label": r["type"], "real": real_direction(change), "big": r["day"] in biggest,
                     "reversal": real_reversal(bars[i]),
                     "why": why_unclear([b["close"] for b in bars[:i][-70:]]) if r["type"] == "unclear" else ""})
    PAGE.write_text(build_page(days), encoding="utf-8", newline="\n")
    print(PAGE.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
