"""
strategy_search.py

WHAT IT DOES : Backtests the fixed list of concentrated long-term share strategies (momentum, risk-adjusted momentum,
               near the 52-week high, trend filter, low volatility, draft rule) month by month from Dec 2017 on all
               saved prices, then a walk-forward choice between them, against NIFTY. Writes docs/LONG_TERM_STRATEGIES.md.
WHY NEEDED   : The owner wants a long-term method that beats NIFTY; the first portfolios held ~250 shares and did not.
CHANGE IT    : only by changing docs/LONG_TERM_FACTORS_PLAN.md section 10 first.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT. Research only: reads files, no internet, no broker, no suggestion, no current picks.
RUN          : python -I long_term/strategy_search.py   (first run about 15 minutes; then reads its saved cache)
"""
import math
import warnings
import sys
from datetime import date, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_long_term_facts as b              # noqa: E402  (also sets the research_short path)
import check_daily_data as files               # noqa: E402
import company_facts as facts                  # noqa: E402

CACHE = b.OUT / "cache" / "market_matrix.npz"
REPORT = b.ROOT / "docs" / "LONG_TERM_STRATEGIES.md"
FIRST = date(2017, 12, 1)
COST, CASH_YEAR = 0.003, 0.05
UNIVERSE, LOOK = 300, 260
SPANS = (("2018-2020", 2018, 2020), ("2021-2024", 2021, 2024), ("2025-2026", 2025, 2026))
WF_FROM = 2020


# ---------- prices as one matrix (days x shares) ----------

def make_cache(say=print) -> None:
    paths = b.all_daily_files(b.DAILY)
    sessions, shares, known_as, *_, break_texts = b.load_market(paths, b.ACTIONS, say)
    index = {d: i for i, d in enumerate(sessions)}
    names = [n for n, s in sorted(shares.items()) if len(s.days) >= LOOK and not s.isin.upper().startswith(b.FUND_ISIN)]
    n_days, n = len(sessions), len(names)
    close = np.full((n_days, n), np.nan)
    value = np.zeros((n_days, n))
    eq = np.zeros((n_days, n), dtype=np.int8)          # 1 EQ, 2 other series, 0 not traded
    seg = np.zeros((n_days, n), dtype=np.int16)        # goes up by one at each untrusted break
    for j, name in enumerate(names):
        share = shares[name]
        h = b.history_of(share, sessions)
        breaks = facts.find_breaks(h, b.recorded_rows(share, break_texts, sessions), files.nearest_ratio)
        rows = np.array([index[d] for d in h.days])
        close[rows, j] = h.close
        value[rows, j] = h.value
        eq[rows, j] = np.where(np.array(h.eq), 1, 2)
        for brk in (x for x in breaks if x.untrusted):
            seg[index[brk.day]:, j] += 1
    nifty = facts.Nifty(b.read_nifty(b.NIFTY))
    nifty_close = np.array([nifty.at(d) or np.nan for d in sessions], dtype=float)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(CACHE, days=np.array([d.toordinal() for d in sessions]), names=np.array(names),
                        close=close, value=value, eq=eq, seg=seg, nifty=nifty_close)


def load_cache() -> dict:
    with np.load(CACHE, allow_pickle=False) as z:
        data = {k: z[k] for k in z.files}
    data["dates"] = [date.fromordinal(int(x)) for x in data["days"]]
    return data


# ---------- features at one month-end ----------

def features(m: dict, t: int) -> dict:
    c, v, e, s = m["close"], m["value"], m["eq"], m["seg"]
    ok = np.isfinite(c[t]) & (e[t] == 1) & np.isfinite(c[t - 252]) & (s[t] == s[t - LOOK])
    ok &= (e[t - 249:t + 1] == 2).sum(axis=0) == 0
    ok &= np.isfinite(c[t - 249:t + 1]).sum(axis=0) >= 240
    med = np.median(v[t - 119:t + 1], axis=0)
    ranked = np.argsort(-np.where(ok, med, -1))
    universe = np.zeros_like(ok)
    universe[ranked[:UNIVERSE]] = True
    universe &= ok & (med >= 1e7)
    with np.errstate(invalid="ignore", divide="ignore"):
        logs = np.diff(np.log(c[t - 250:t + 1]), axis=0)
        vol = np.nanstd(logs, axis=0) * math.sqrt(250)
        mom12 = c[t - 21] / c[t - 252] - 1
        mom6 = c[t - 21] / c[t - 126] - 1
        ramom = (mom6 / vol + mom12 / vol) / 2
        high = c[t] / np.nanmax(c[t - 249:t + 1], axis=0)
        avg200 = np.nanmean(c[t - 199:t + 1], axis=0)
        trend = c[t] / avg200 - 1
        n = m["nifty"]
        n12 = n[t - 21] / n[t - 252] - 1
        # draft technical rule (section 2 limits, counted on market days)
        sides_for = [trend >= 0.02, mom12 - n12 >= 0.05, high >= 0.85, vol <= 0.30]
        sides_against = [trend <= -0.02, mom12 - n12 <= -0.05, high <= 0.60, vol >= 0.50]
        t3 = max(0, t - 750)
        win = c[t3:t + 1]
        peak = np.fmax.accumulate(np.where(np.isfinite(win), win, -np.inf), axis=0)
        fall = np.nanmin(win / peak, axis=0) - 1
        clean3 = (s[t] == s[t3]) & np.isfinite(c[t3])
        sides_for.append(clean3 & (fall > -0.35))
        sides_against.append(clean3 & (fall <= -0.60))
        n3 = n[t] / n[t3] - 1 if np.isfinite(n[t3]) else np.nan
        own3 = c[t] / c[t3] - 1
        yrs = (m["dates"][t] - m["dates"][t3]).days / 365.25
        diff3 = (1 + own3) ** (1 / yrs) - (1 + n3) ** (1 / yrs)
        sides_for.append(clean3 & (diff3 >= 0.03))
        sides_against.append(clean3 & (diff3 <= -0.03))
    supports = np.sum(sides_for, axis=0) + 2              # traded value and no restrictions hold in the universe
    against = np.sum(sides_against, axis=0)
    draft = (supports >= 5) & (against <= 1)
    return {"universe": universe & np.isfinite(ramom) & np.isfinite(mom12), "mom12": mom12, "ramom": ramom,
            "high": high, "trend": trend, "vol": vol, "draft": draft,
            "nifty_up": bool(n[t] > np.nanmean(n[t - 199:t + 1]))}


def top(score, mask, k: int) -> list:
    idx = np.where(mask & np.isfinite(score))[0]
    return list(idx[np.argsort(-score[idx])][:k])


STRATEGIES = {
    "MOM12-30": lambda f: top(f["mom12"], f["universe"], 30),
    "RAMOM-30": lambda f: top(f["ramom"], f["universe"], 30),
    "RAMOM-15": lambda f: top(f["ramom"], f["universe"], 15),
    "RAMOM-50": lambda f: top(f["ramom"], f["universe"], 50),
    "RAMOM-30-Q": lambda f: top(f["ramom"], f["universe"], 30),
    "RAMOM-30-TF": lambda f: top(f["ramom"], f["universe"], 30) if f["nifty_up"] else [],
    "HIGH-30": lambda f: top(f["high"], f["universe"] & (f["trend"] > 0), 30),
    "LOWVOL-30": lambda f: top(-f["vol"], f["universe"], 30),
    "DRAFT-30": lambda f: top(f["ramom"], f["universe"] & f["draft"], 30),
}
QUARTERLY = {"RAMOM-30-Q"}


# ---------- simulation ----------

def month_ends(dates: list) -> list:
    return [i for i in range(len(dates) - 1) if dates[i + 1].month != dates[i].month and dates[i] >= FIRST]


def hold_return(m: dict, j: int, t: int, t2: int) -> float:
    """Sold at the last clean close before an untrusted break or the last day traded; then idle to t2."""
    c, s = m["close"][t + 1:t2 + 1, j], m["seg"][t + 1:t2 + 1, j]
    good = np.isfinite(c) & (s == m["seg"][t, j])
    if not good.any():
        return 0.0
    broken = np.where(s != m["seg"][t, j])[0]
    last = np.where(good[:broken[0]] if len(broken) else good)[0]
    return float(c[last[-1]] / m["close"][t, j] - 1) if len(last) else 0.0


def simulate(m: dict, ends: list, picks: dict, name: str) -> list:
    """[(end date, return after costs, shares held)] one row a month."""
    rows, held = [], []
    for k in range(len(ends) - 1):
        t, t2 = ends[k], ends[k + 1]
        days = (m["dates"][t2] - m["dates"][t]).days
        keep = name in QUARTERLY and m["dates"][t].month % 3 != 0 and k != 0
        chosen = held if keep else picks[name][k]
        new, old = set(chosen), set(held)
        cost = (COST * len(new - old) / len(new) if new else 0.0) + (COST * len(old - new) / len(old) if old else 0.0)
        if not chosen:
            r = (1 + CASH_YEAR) ** (days / 365.25) - 1
        else:
            r = sum(hold_return(m, j, t, t2) for j in chosen) / len(chosen)
        rows.append((m["dates"][t2], r - cost, len(chosen)))
        held = list(chosen)
    return rows


def nifty_rows(m: dict, ends: list) -> list:
    n = m["nifty"]
    return [(m["dates"][ends[k + 1]], float(n[ends[k + 1]] / n[ends[k]] - 1), 0) for k in range(len(ends) - 1)]


def stats(rows: list, nifty: list, a: int, z: int) -> dict | None:
    mine = [(r, n) for r, n in zip(rows, nifty) if a <= r[0].year <= z]
    if not mine:
        return None
    value, top_, worst = 1.0, 1.0, 0.0
    for r, _ in mine:
        value *= 1 + r[1]
        top_ = max(top_, value)
        worst = min(worst, value / top_ - 1)
    years = len(mine) / 12
    return {"growth": value, "perYear": value ** (1 / years) - 1, "worst": worst, "months": len(mine),
            "ahead": sum(1 for r, n in mine if r[1] > n[1]), "up": sum(1 for r, _ in mine if r[1] > 0),
            "held": sum(r[2] for r, _ in mine) / len(mine)}


def walk_forward(runs: dict, nifty: list, last_year: int) -> tuple:
    rows, chosen = [], {}
    for year in range(WF_FROM, last_year + 1):
        def score(name):
            s = stats(runs[name], nifty, 2018, year - 1)
            return s["perYear"] / max(-s["worst"], 0.05)
        best = max(runs, key=score)
        chosen[year] = best
        rows += [r for r in runs[best] if r[0].year == year]
    return rows, chosen


def pc(x) -> str:
    return "-" if x is None else f"{x * 100:+.1f}%"


def table(runs: dict, nifty: list, a: int, z: int) -> list:
    out = ["| Strategy | Rs 100 became | Per year | Worst fall | Months up | Months ahead of NIFTY | Shares held |",
           "|---|---|---|---|---|---|---|"]
    for name, rows in runs.items():
        s = stats(rows, nifty, a, z)
        if s:
            ahead = "-" if name == "NIFTY 50" else f"{s['ahead']} of {s['months']} ({s['ahead'] / s['months']:.0%})"
            held = "-" if name == "NIFTY 50" else f"{s['held']:.0f}"
            out.append(f"| {name} | Rs {s['growth'] * 100:,.0f} | {pc(s['perYear'])} | {pc(s['worst'])} | "
                       f"{s['up']} of {s['months']} ({s['up'] / s['months']:.0%}) | {ahead} | "
                       f"{held} |")
    return out


def report(m: dict) -> str:
    ends = month_ends(m["dates"]) + [len(m["dates"]) - 1]
    picks = {name: [] for name in STRATEGIES}
    for k in range(len(ends) - 1):
        f = features(m, ends[k])
        for name, rule in STRATEGIES.items():
            picks[name].append(rule(f))
    runs = {name: simulate(m, ends, picks, name) for name in STRATEGIES}
    nifty = nifty_rows(m, ends)
    last = m["dates"][-1]
    wf, chosen = walk_forward(runs, nifty, last.year)
    wf_runs = {"Walk-forward choice": wf, "NIFTY 50": [r for r in nifty if r[0].year >= WF_FROM]}
    nifty_wf = [r for r in nifty if r[0].year >= WF_FROM]
    all_runs = dict(runs)
    all_runs["NIFTY 50"] = nifty
    s1, n1 = stats(wf, nifty_wf, WF_FROM, 2024), stats(nifty_wf, nifty_wf, WF_FROM, 2024)
    s2, n2 = stats(wf, nifty_wf, 2025, 2026), stats(nifty_wf, nifty_wf, 2025, 2026)
    sa, na = stats(wf, nifty_wf, WF_FROM, 2026), stats(nifty_wf, nifty_wf, WF_FROM, 2026)
    beat = s1["perYear"] > n1["perYear"] and s2["perYear"] > n2["perYear"] and sa["worst"] >= na["worst"] - 0.10
    lines = [
        "# Long term strategies against NIFTY", "",
        f"Made by `long_term/strategy_search.py` on {datetime.now():%Y-%m-%d %H:%M}. Rules fixed beforehand in "
        "`LONG_TERM_FACTORS_PLAN.md` section 10. **Research only: every day here has been seen, so nothing below is a "
        "passed rule or advice.**", "",
        f"Monthly from {m['dates'][ends[0]]} to {last}; top 300 shares by traded value; equal amounts; cost "
        f"{COST * 100:.1f}% a side; cash {CASH_YEAR * 100:.0f}% a year. Prices only: no dividends (NIFTY is a price "
        "index too, so both miss about 1-1.5% a year).", "",
        f"## Walk-forward (the fair figure): {'AHEAD OF NIFTY by the section 10 bar' if beat else 'NOT ahead of NIFTY by the section 10 bar'}",
        "", "Each year uses the strategy that had the best yearly rate per unit of worst fall up to the year before: " +
        ", ".join(f"{y} {n}" for y, n in chosen.items()) + ".", ""]
    for label, a, z in ((f"{WF_FROM}-2024", WF_FROM, 2024), ("2025-2026", 2025, 2026), (f"{WF_FROM}-{last.year}", WF_FROM, 2026)):
        lines += [f"### {label}", ""] + table(wf_runs, nifty_wf, a, z) + [""]
    for label, a, z in ((f"Whole period ({m['dates'][ends[0]].year + 1}-{last.year})", 2018, 2026),) + SPANS:
        lines += [f"## {label}", ""] + table(all_runs, nifty, a, z) + [""]
    yearly = {}
    for name, rows in list(all_runs.items()) + [("Walk-forward", wf)]:
        for d, r, _ in rows:
            yearly.setdefault(name, {}).setdefault(d.year, 1.0)
            yearly[name][d.year] *= 1 + r
    names = list(yearly)
    years = sorted({d.year for d, _, _ in nifty})
    lines += ["## Each calendar year", "", "| Year | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for y in years:
        lines.append(f"| {y} | " + " | ".join(pc(yearly[n][y] - 1) if y in yearly[n] else "-" for n in names) + " |")
    lines += ["", "Strategy names: see `LONG_TERM_FACTORS_PLAN.md` section 10.", ""]
    return "\n".join(lines)


def main() -> int:
    warnings.filterwarnings("ignore", category=RuntimeWarning)       # windows where a share has no prices
    if not CACHE.is_file():
        make_cache()
    REPORT.write_text(report(load_cache()), encoding="utf-8", newline="\n")
    print(f"Report: {REPORT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
