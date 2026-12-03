"""
auto_score.py

WHAT IT DOES : Turns the facts read from an IPO's saved pages into scores on the 100-point scorecard, by fixed code
               rules (no AI). About 40 of the 100 points can be scored this way; the rest (management, related
               parties, peers, moat, anchors, market mood) need the prospectus or the owner's judgement.
WHY NEEDED   : The New IPOs panel shows every live IPO with a score, APPLY or AVOID, and reasons, without an AI key.
CHANGE IT    : only after changing section 8 of docs/IPO_ANALYSIS_PLAN.md and getting the owner's approval.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (2 Dec 2026). The limits below are proposals, NOT tested on past IPOs. The site's figures are
               not checked against the prospectus.
"""
import re
from datetime import date

GROWTH_WORDS = ("capex", "capital expenditure", "expansion", "plant", "machinery", "equipment", "facility",
                "debt", "repay", "borrowing", "subsidiar", "acquisition", "technology", "capacity", "store",
                "research", "investment in")
WORKING_WORDS = ("working capital",)
NEGATIVE_OPERATING = re.compile(r"negative (?:net )?(?:cash flows?|cash) (?:from|in|used in) operating"
                                r"|negative operating cash|operating (?:activities|cash flows?)[^.]{0,40}? negative")


def _by_year(values: dict) -> list:
    """[(year number, value)] oldest first, from {'FY24': 392.1, ...}."""
    rows = []
    for label, value in (values or {}).items():
        found = re.fullmatch(r"FY(\d{2})", str(label))
        if found and type(value) in (int, float):
            rows.append((2000 + int(found.group(1)), float(value)))
    return sorted(rows)


def _growth(values: dict):
    rows = _by_year(values)
    if len(rows) < 2 or rows[0][1] <= 0 or rows[-1][1] <= 0 or rows[-1][0] == rows[0][0]:
        return None, rows
    return (rows[-1][1] / rows[0][1]) ** (1 / (rows[-1][0] - rows[0][0])) - 1, rows


def _span(rows) -> str:
    return f"FY{rows[0][0] % 100}-FY{rows[-1][0] % 100}"


def _steps(value, limits, points):
    """First limit the value reaches gives its points; below all of them gives 0."""
    for limit, score in zip(limits, points):
        if value >= limit:
            return score
    return 0


def subscription_is_final(facts: dict, today: date) -> bool:
    """QIBs bid mostly on the last day, so subscription counts only from the closing day on."""
    if facts.get("status") in ("Closed", "Listed"):
        return True
    return bool(facts.get("close_date")) and facts["close_date"] <= today.isoformat()


def score(facts: dict, today: date) -> tuple:
    """(scores, red_flags). A score is left out when its fact was not found."""
    s, flags = {}, []
    source = facts.get("source", "ipoindex page")

    def put(key, points, note):
        s[key] = {"score": points, "note": note, "source": source}

    growth, rows = _growth(facts.get("income_by_year"))
    if growth is not None:
        put("revenue_growth", _steps(growth, (0.20, 0.12, 0.05), (3, 2, 1)),
            f"Total income Rs {rows[0][1]:g} -> {rows[-1][1]:g} cr ({_span(rows)}), {growth:+.0%} a year")
        yearly = [b[1] >= a[1] for a, b in zip(rows, rows[1:])]
        put("revenue_stability", 2 if all(yearly) else 0,
            "income rose every year" if all(yearly) else "income fell in at least one year")

    pat_rows = _by_year(facts.get("pat_by_year"))
    pat_growth, _ = _growth(facts.get("pat_by_year"))
    if pat_rows:
        latest = pat_rows[-1][1]
        if latest <= 0:
            flags.append("loss_latest_year")
            put("pat_growth", 0, f"loss of Rs {latest:g} cr in FY{pat_rows[-1][0] % 100}")
        elif pat_growth is not None:
            put("pat_growth", _steps(pat_growth, (0.25, 0.15, 0.05), (3, 2, 1)),
                f"PAT Rs {pat_rows[0][1]:g} -> {latest:g} cr ({_span(pat_rows)}), {pat_growth:+.0%} a year")
        if len(pat_rows) >= 2 and pat_rows[-2][1] > 0 and latest > 2 * pat_rows[-2][1]:
            flags.append("pre_ipo_profit_jump")

    margins = _by_year(facts.get("ebitda_margin_by_year"))
    if len(margins) >= 2:
        values = [m for _y, m in margins]
        spread, change = max(values) - min(values), values[-1] - values[0]
        points = 3 if spread <= 1.5 and change >= -0.5 else 2 if spread <= 3 else 1 if spread <= 6 else 0
        put("margin_stability", points, f"EBITDA margin {values[0]:.1f}% -> {values[-1]:.1f}% ({_span(margins)})")

    part, income_rows = facts.get("part_year"), _by_year(facts.get("income_by_year"))
    if part and part.get("income", 0) > 0 and pat_rows and income_rows and pat_rows[-1][1] > 0:
        q_margin = part["pat"] / part["income"]
        fy_margin = pat_rows[-1][1] / income_rows[-1][1]
        ratio = q_margin / fy_margin if fy_margin > 0 else 0
        put("quarterly_performance", 0 if part["pat"] <= 0 else _steps(ratio, (0.9, 0.7, 0.5), (3, 2, 1)),
            f"{part['period']} profit margin {q_margin:.1%} against {fy_margin:.1%} in the last full year")

    for key in ("roe", "roce"):
        value = facts.get(key)
        if type(value) in (int, float) and value:
            put(key, _steps(value, (20, 12), (2, 1)), f"{key.upper()} {value:g}% (latest year)")

    debt = facts.get("debt_equity")
    if type(debt) in (int, float):
        put("debt_interest_coverage", _steps(-debt, (-0.5, -1), (2, 1)), f"debt is {debt:g} times equity")
        put("post_ipo_capital_structure", 1 if debt <= 1 else 0, f"debt to equity {debt:g} before new money")
    worth = facts.get("net_worth_crore")
    if type(worth) in (int, float) and worth < 0:
        flags.append("negative_net_worth")

    pe, pb, roe = facts.get("pe"), facts.get("pb"), facts.get("roe") or 0
    if type(pe) in (int, float) and pe > 0:
        put("fair_value_upside", _steps(-pe, (-15, -25, -40), (3, 2, 1)),
            f"P/E {pe:g} at the top of the band (no peer data used)")
        if pat_growth and pat_growth > 0:
            peg = pe / (pat_growth * 100)
            put("peg", _steps(-peg, (-1, -1.5), (2, 1)), f"PEG {peg:.2f} (P/E {pe:g} / PAT growth {pat_growth:.0%})")
    elif type(pe) in (int, float):
        put("fair_value_upside", 0, "no earnings to value")
    if type(pb) in (int, float) and pb > 0:
        points = (2 if roe >= 15 else 1) if pb <= 3 else 1 if pb <= 6 else 0
        put("pb_asset_quality", points, f"P/B {pb:g} with ROE {roe:g}%")

    ofs = facts.get("ofs_percent")
    if type(ofs) in (int, float):
        put("fresh_vs_ofs", 1 if ofs <= 25 else 0, f"{ofs:g}% of the issue is existing owners selling")
        if ofs > 60:
            flags.append("heavy_ofs")

    uses = facts.get("uses") or []
    if uses and ofs is not None and ofs < 100:
        named = [(u.get("use", "") + " " + u.get("what", "")).lower() for u in uses]
        growth_use = [u for u, words in zip(uses, named) if any(w in words for w in GROWTH_WORDS)]
        work_use = [u for u, words in zip(uses, named) if any(w in words for w in WORKING_WORDS)]
        amount = lambda us: sum(u.get("crore") or 0 for u in us)
        total = amount(uses)
        if growth_use and total and amount(growth_use) >= 0.5 * total:
            put("use_of_proceeds", 2, "most new money goes to growth or paying debt: "
                + ", ".join(u["use"] for u in growth_use))
        elif growth_use or work_use:
            put("use_of_proceeds", 1, "new money mainly for " + ", ".join(u["use"] for u in growth_use + work_use))
        else:
            put("use_of_proceeds", 0, "no named use beyond general purposes")
    elif ofs == 100:
        put("use_of_proceeds", 0, "no new money: all shares are sold by existing owners")

    top10, largest = facts.get("top10_percent"), facts.get("largest_customer_percent")
    if type(top10) in (int, float):
        put("customer_diversification", _steps(-top10, (-40, -60, -80), (3, 2, 1)),
            f"top 10 customers {top10:g}% of sales" + (f"; largest {largest:g}%" if largest else ""))
    elif type(largest) in (int, float):
        put("customer_diversification", _steps(-largest, (-10, -20, -30), (3, 2, 1)),
            f"largest customer {largest:g}% of sales")
    if (type(largest) in (int, float) and largest > 30) or (type(top10) in (int, float) and top10 > 60):
        flags.append("customer_concentration")

    # what the page's own risk list admits (the figures behind it are not on the page)
    risks = " ".join(facts.get("risks") or []).lower()
    # only OPERATING cash flow counts: negative investing or financing cash flow is normal for a growing company
    # (Matangi Rubber, 3 Dec 2026: "negative cash flows from investing activities as well as financing activities")
    if NEGATIVE_OPERATING.search(risks):
        flags.append("negative_operating_cash_flow")
        put("cash_conversion", 0, "the risk list says cash flow from operating activities was negative")
    if "working capital" in risks:
        put("working_capital_quality", 0, "the page lists high working-capital needs as a risk")

    if subscription_is_final(facts, today):
        qib, overall = facts.get("qib_times"), facts.get("subscription_times")
        when = facts.get("subscription_as_of", "")
        if type(qib) in (int, float):
            put("qib_demand", _steps(qib, (10, 2), (2, 1)), f"QIB {qib:g} times subscribed {when}".strip())
        if type(overall) in (int, float):
            put("overall_subscription", 1 if overall >= 10 else 0, f"{overall:g} times subscribed {when}".strip())

    gmp, high = facts.get("gmp_percent"), facts.get("gmp_high_percent")
    if type(gmp) in (int, float):
        holding = not high or gmp >= 0.6 * high
        put("gmp_trend", 1 if gmp >= 10 and holding else 0,
            f"unofficial GMP {gmp:.0f}%" + (f" (high {high:.0f}%)" if high else ""))

    size = facts.get("issue_size_crore")
    if type(size) in (int, float) and size > 0:
        points = 0 if facts.get("board") == "SME" else _steps(size, (500, 150), (2, 1))
        put("free_float_liquidity", points, f"issue Rs {size:g} cr on {facts.get('board', 'the')} board")
    return s, sorted(set(flags))


def card(facts: dict, today: date, saved_on: str) -> dict:
    """A scorecard in the same form as scorecard.toml, marked as made by code rules."""
    scores, flags = score(facts, today)
    sub = facts.get("subscription_times")
    sub_text = "" if sub is None else (
        f"{sub:g}x overall" + "".join(f", {name} {facts[key]:g}x" for name, key in
                                     (("QIB", "qib_times"), ("NII", "nii_times"), ("Retail", "retail_times"))
                                     if facts.get(key) is not None)
        + (f" (as of {facts['subscription_as_of']}; " if facts.get("subscription_as_of") else " (")
        + f"from the ipoindex page saved {saved_on})")
    summary = facts.get("about", "")
    if facts.get("lead_manager"):
        summary += f" Lead manager: {facts['lead_manager']}."
    return {"company": facts.get("company", ""), "board": facts.get("board", ""), "status": facts.get("status", ""),
            "price_band": facts.get("price_band", ""), "lot": facts.get("lot") or 0,
            "open_date": facts.get("open_date", ""), "close_date": facts.get("close_date", ""),
            "listing_date": facts.get("listing_date", ""), "issue_size_crore": facts.get("issue_size_crore") or 0,
            "objective": "both", "scored_on": today.isoformat(), "summary": summary.strip(),
            "red_flags": flags, "scores": scores,
            "sources": [x for x in (facts.get("sebi_link", ""), facts.get("link", "")) if x],
            "scored_by": (("Code rules (prospectus PDF you saved" if facts.get("document") == "saved prospectus"
                           else f"Code rules ({facts['document_label']}" if facts.get("document") == "offer document"
                           else "Code rules (SEBI abridged prospectus filed " + facts["sebi_filed_on"])
                          + "; ipoindex page saved " + saved_on + ")") if facts.get("sebi_filed_on")
                         else f"Code rules (ipoindex page saved {saved_on})",
            "subscription": sub_text,
            "page_strengths": facts.get("strengths", []), "page_risks": facts.get("risks", []),
            "has_detail_page": bool(facts.get("detail_page") or facts.get("sebi_link"))}
