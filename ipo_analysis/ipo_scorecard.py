"""
ipo_scorecard.py

WHAT IT DOES : The 100-point IPO scorecard. Reads each IPO's scorecard.toml, adds up the 50 metric scores in 10
               groups, applies the red flags, and gives one of five ratings (Excellent, Very Good, Good, Average,
               Worst) with APPLY or AVOID, the pros and cons, and the best and worst case while scores are missing.
               Writes data/ipo/ratings.json, which the dashboard's New IPOs screen shows.
WHY NEEDED   : The owner wants every IPO judged on the same 100 points, and to see the rating on the IPO panel.
CHANGE IT    : only after changing section 6 of docs/IPO_ANALYSIS_PLAN.md and getting the owner's approval.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (2 Dec 2026), tested with made-up scores. The grade limits are proposals, NOT tested on past
               IPOs. The scores are judgements entered by hand; the tool does not check them against the prospectus.
RUN          : python -I ipo_analysis/ipo_scorecard.py      (rebuilds data/ipo/ratings.json)

Rule (section 6 of the plan): Excellent, Very Good and Good are APPLY. Average and Worst are AVOID.
"""
import json
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IPO_DATA = ROOT / "data" / "ipo"

# group -> [(key, label, most points)]. The ten groups add up to 100.
GROUPS = {
    "Business quality": [
        ("business_model_clarity", "Business model clarity", 3),
        ("customer_diversification", "Customer diversification", 3),
        ("repeat_business_order_visibility", "Repeat business and order visibility", 3),
        ("revenue_stability", "Revenue stability", 3),
        ("scalability", "Scalability", 3)],
    "Financial performance": [
        ("revenue_growth", "Revenue growth", 3),
        ("pat_growth", "PAT growth", 3),
        ("eps_growth", "EPS growth", 3),
        ("margin_stability", "Margin stability", 3),
        ("quarterly_performance", "Quarterly performance", 3)],
    "Profitability and cash flow": [
        ("roe", "ROE", 2),
        ("roce", "ROCE", 2),
        ("operating_cash_flow", "Operating cash flow", 3),
        ("cash_conversion", "Cash conversion", 2),
        ("free_cash_flow", "Free cash flow", 2),
        ("debt_interest_coverage", "Debt and interest coverage", 2),
        ("working_capital_quality", "Working capital quality", 2)],
    "Valuation": [
        ("pe_vs_peers", "P/E versus peers", 3),
        ("ev_ebitda_vs_peers", "EV/EBITDA versus peers", 3),
        ("pb_asset_quality", "P/B and asset quality", 2),
        ("peg", "PEG and earnings growth", 2),
        ("fair_value_upside", "Fair-value upside", 3),
        ("post_issue_dilution", "Post-issue dilution", 2)],
    "Industry and growth": [
        ("industry_growth", "Industry growth", 3),
        ("market_opportunity", "Market opportunity", 2),
        ("future_demand", "Future demand", 2),
        ("industry_risks", "Industry risks", 1),
        ("expansion_opportunity", "Expansion opportunity", 2)],
    "Management and governance": [
        ("promoter_track_record", "Promoter track record", 2),
        ("promoter_holding_pledging", "Promoter holding and pledging", 2),
        ("related_party_transactions", "Related-party transactions", 2),
        ("auditor_qualifications", "Auditor and qualifications", 2),
        ("litigation_compliance", "Litigation and compliance", 2)],
    "IPO structure": [
        ("fresh_vs_ofs", "Fresh issue versus OFS", 1),
        ("use_of_proceeds", "Use of proceeds", 2),
        ("issue_expenses_dilution", "Issue expenses and dilution", 1),
        ("post_ipo_capital_structure", "Post-IPO capital structure", 1)],
    "Competitive advantage": [
        ("brand_technology", "Brand or technology", 1),
        ("distribution_customer_relationships", "Distribution or customer relationships", 2),
        ("barriers_to_entry", "Barriers to entry", 2)],
    "Demand and GMP": [
        ("qib_demand", "QIB demand", 2),
        ("overall_subscription", "Overall subscription", 1),
        ("gmp_trend", "GMP trend (unofficial)", 1),
        ("anchor_quality", "Anchor investor quality", 1)],
    "Market and liquidity": [
        ("broad_market_trend", "Broad market trend", 1),
        ("sector_sentiment", "Sector sentiment", 1),
        ("ipo_market_conditions", "IPO market conditions", 1),
        ("free_float_liquidity", "Free float and liquidity", 2)],
}
METRICS = {key: (group, label, most) for group, rows in GROUPS.items() for key, label, most in rows}
assert sum(most for _g, _l, most in METRICS.values()) == 100

# Groups used for the two views of the owner's objective (shown for information; the decision uses all 100 points).
LONG_TERM_GROUPS = ("Business quality", "Financial performance", "Profitability and cash flow", "Valuation",
                    "Industry and growth", "Management and governance", "Competitive advantage")
LISTING_GROUPS = ("Valuation", "IPO structure", "Demand and GMP", "Market and liquidity")

# Red flags: not points. A critical flag makes the rating Worst. Each major flag lowers the rating one step.
RED_FLAGS = {
    "loss_latest_year": ("critical", "Loss in the latest full year"),
    "negative_net_worth": ("critical", "Net worth zero or negative"),
    "auditor_qualified": ("critical", "Auditor's qualified opinion, or doubt the business can continue"),
    "criminal_or_regulatory_action": ("critical", "Criminal case or SEBI action against promoters or directors"),
    "wilful_defaulter": ("critical", "Promoter or company is a wilful defaulter or fraudulent borrower"),
    "customer_concentration": ("major", "One customer above 30% of sales, or top 10 above 60%"),
    "negative_operating_cash_flow": ("major", "Operating cash flow negative in 2 of the last 3 years"),
    "promoter_pledge": ("major", "Promoter shares pledged (more than 10% of their holding)"),
    "heavy_ofs": ("major", "Offer for sale above 60% of the issue"),
    "pre_ipo_profit_jump": ("major", "Profit jumped more than 2 times just before the IPO"),
    "valuation_far_above_peers": ("major", "P/E more than 1.5 times the peers' median"),
    "large_related_party_dealings": ("major", "Related-party dealings above 10% of sales"),
    "pre_ipo_allotment_discount": ("major", "Shares given to insiders at a deep discount in the last 12 months"),
    "lead_manager_poor_record": ("major", "Lead manager's recent issues mostly listed or trade below issue price"),
    "anchor_linked_to_issue": ("major", "Anchor investors linked to the lead manager or the promoters"),
    "stretched_receivables": ("major", "Money owed by customers above 120 days of sales"),
}

RATINGS = ("Worst", "Average", "Good", "Very Good", "Excellent")    # lowest first
APPLY_RATINGS = ("Excellent", "Very Good", "Good")
NEEDED_COVERAGE = 85          # points that must be scored before the rating is final
QUICK_MINIMUM = 30            # below 85 scored points, a quick rating needs at least this many (section 8 of the plan)
PILLAR_GATE = 0.5             # Financial performance + Profitability below half caps the rating at Average


def rating_of_total(total: float) -> str:
    return ("Excellent" if total >= 80 else "Very Good" if total >= 70 else "Good" if total >= 60
            else "Average" if total >= 45 else "Worst")


def lowered(rating: str, steps: int) -> str:
    return RATINGS[max(0, RATINGS.index(rating) - steps)]


def _score(entry, most):
    """(score, note, source) when the entry is complete; score None when unassessed or invalid."""
    if not isinstance(entry, dict):
        return None, "", ""
    score, note, source = entry.get("score"), entry.get("note", ""), entry.get("source", "")
    note = note.strip() if isinstance(note, str) else ""
    source = source.strip() if isinstance(source, str) else ""
    valid = type(score) in (int, float) and score == score and 0 <= score <= most
    if not valid or not source:          # a score without a source counts as unassessed
        return None, note, source
    return score, note, source


def final_rating(total, flags, fundamentals_share):
    rating = rating_of_total(total)
    if fundamentals_share is not None and fundamentals_share < PILLAR_GATE and RATINGS.index(rating) > 1:
        rating = "Average"
    if any(RED_FLAGS[f][0] == "critical" for f in flags):
        return "Worst"
    return lowered(rating, sum(RED_FLAGS[f][0] == "major" for f in flags))


def rate(card: dict) -> dict:
    """The full rating of one scorecard. Unknown red-flag names are reported, never ignored silently."""
    scores = card.get("scores", {}) if isinstance(card.get("scores"), dict) else {}
    flags_given = card.get("red_flags", []) if isinstance(card.get("red_flags"), list) else []
    flags = [f for f in flags_given if f in RED_FLAGS]
    unknown_flags = [str(f) for f in flags_given if f not in RED_FLAGS]

    metrics, groups = [], {}
    for key, (group, label, most) in METRICS.items():
        score, note, source = _score(scores.get(key), most)
        metrics.append({"key": key, "group": group, "label": label, "most": most, "score": score,
                        "note": note, "source": source})
        g = groups.setdefault(group, {"group": group, "most": 0, "earned": 0, "assessed": 0})
        g["most"] += most
        if score is not None:
            g["earned"] += score
            g["assessed"] += most

    earned = sum(m["score"] for m in metrics if m["score"] is not None)
    assessed = sum(m["most"] for m in metrics if m["score"] is not None)
    missing = 100 - assessed
    fund = [groups["Financial performance"], groups["Profitability and cash flow"]]

    def share(gs, extra=0):
        most = sum(g["most"] for g in gs)
        return (sum(g["earned"] for g in gs) + extra) / most

    def share_scored(gs):
        scored = sum(g["assessed"] for g in gs)
        return sum(g["earned"] for g in gs) / scored if scored else None

    worst_total, best_total = earned, earned + missing
    best_fund = share(fund, sum(g["most"] - g["assessed"] for g in fund))
    worst_rating = final_rating(worst_total, flags, share(fund))
    best_rating = final_rating(best_total, flags, best_fund)

    if assessed >= NEEDED_COVERAGE:
        state, rating = "Final", worst_rating
        decision = "APPLY" if rating in APPLY_RATINGS else "AVOID"
    elif best_rating not in APPLY_RATINGS:
        state, rating, decision = "Provisional", worst_rating, "AVOID"   # even full marks on the gaps cannot lift it
    elif worst_rating in APPLY_RATINGS:
        state, rating, decision = "Provisional", worst_rating, "APPLY"   # even zero on the gaps keeps it at Good
    elif assessed >= QUICK_MINIMUM:
        # quick rating: the share of the scored points earned, as if out of 100, with the same flags and gate
        state = "Quick"
        rating = final_rating(100 * earned / assessed, flags, share_scored(fund))
        decision = "APPLY" if rating in APPLY_RATINGS else "AVOID"
    else:
        state, rating, decision = "Not rated", None, "AVOID"

    pros = [f"{m['label']} ({m['score']:g}/{m['most']}): {m['note']}" for m in metrics
            if m["score"] is not None and m["score"] / m["most"] >= 0.66]
    cons = [f"{m['label']} ({m['score']:g}/{m['most']}): {m['note']}" for m in metrics
            if m["score"] is not None and m["score"] / m["most"] < 0.34]
    cons = [f"RED FLAG ({RED_FLAGS[f][0]}): {RED_FLAGS[f][1]}" for f in flags] + cons

    def view(names):
        gs = [groups[n] for n in names]
        assessed_points = sum(g["assessed"] for g in gs)
        return None if not assessed_points else round(100 * sum(g["earned"] for g in gs) / assessed_points)

    reason = {
        "Final": f"{assessed} of 100 points scored",
        "Provisional": f"only {assessed} of 100 points scored, but the {missing} missing points cannot change the "
                       f"decision (range {worst_rating} to {best_rating})",
        "Quick": f"quick rating: {earned:g} of the {assessed} points that could be scored "
                 f"({100 * earned / max(assessed, 1):.0f}%); the other {missing} points need the prospectus",
        "Not rated": f"only {assessed} of 100 points scored; the missing {missing} points could make it anything "
                     f"from {worst_rating} to {best_rating}. Fill them before deciding",
    }[state]
    return {
        "company": str(card.get("company", "")), "board": str(card.get("board", "")),
        "status": str(card.get("status", "")), "priceBand": str(card.get("price_band", "")),
        "lot": card.get("lot") if type(card.get("lot")) is int else None,
        "openDate": str(card.get("open_date", "")), "closeDate": str(card.get("close_date", "")),
        "listingDate": str(card.get("listing_date", "")),
        "issueSizeCrore": card.get("issue_size_crore") if type(card.get("issue_size_crore")) in (int, float) else None,
        "objective": str(card.get("objective", "both")), "scoredOn": str(card.get("scored_on", "")),
        "summary": str(card.get("summary", "")), "sources": [str(s) for s in card.get("sources", [])
                                                              if isinstance(s, str)],
        "total": earned, "assessed": assessed, "bestTotal": best_total,
        "state": state, "rating": rating, "decision": decision, "reason": reason,
        "worstCaseRating": worst_rating, "bestCaseRating": best_rating,
        "longTermView": view(LONG_TERM_GROUPS), "listingView": view(LISTING_GROUPS),
        "groups": list(groups.values()), "metrics": metrics,
        "redFlags": [{"key": f, "level": RED_FLAGS[f][0], "text": RED_FLAGS[f][1]} for f in flags],
        "unknownRedFlags": unknown_flags, "pros": pros, "cons": cons,
        "pageStrengths": [str(x)[:300] for x in card.get("page_strengths", []) if isinstance(x, str)][:10],
        "pageRisks": [str(x)[:300] for x in card.get("page_risks", []) if isinstance(x, str)][:10],
        "cardSubscription": str(card.get("subscription", ""))[:300],
    }


def blank_card(company: str) -> str:
    """An empty scorecard for the owner to fill. Every score needs a source, or it counts as unassessed."""
    out = [f'company = "{company}"', 'board = "Mainboard"            # Mainboard or SME',
           'status = "Upcoming"            # Upcoming, Open, Closed or Listed',
           'price_band = ""', "lot = 0", 'open_date = ""', 'close_date = ""', 'listing_date = ""',
           "issue_size_crore = 0", 'objective = "both"              # listing gain, long term, or both',
           'scored_on = ""', 'summary = ""', "sources = []", "",
           "# Red flags (names from the list below). A critical one makes the rating Worst; a major one lowers it.",
           "red_flags = []", ""]
    out += [f"#   {key}: {level}, {text}" for key, (level, text) in RED_FLAGS.items()]
    out.append("")
    for group, rows in GROUPS.items():
        out.append(f"# ---- {group} ({sum(r[2] for r in rows)} points) ----")
        for key, label, most in rows:
            out += [f"# {label}: 0 to {most}", f"[scores.{key}]", 'score = ""', 'note = ""', 'source = ""', ""]
    return "\n".join(out)


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


LIVE_FIELDS = ("company", "board", "status", "open_date", "close_date", "listing_date", "price_band", "lot",
               "issue_size_crore")


def merge_auto(card: dict, auto: dict) -> tuple:
    """The owner's (or Gemini's) card keeps every score it has; code-rule scores fill only the gaps. Red flags
    found by the code are added. The page's strengths, risks and subscription are added for reading."""
    scores = dict(card.get("scores", {})) if isinstance(card.get("scores"), dict) else {}
    filled = 0
    for key, entry in (auto.get("scores") or {}).items():
        if key in METRICS and _score(scores.get(key), METRICS[key][2])[0] is None:
            scores[key] = {**entry, "note": "[from saved page] " + str(entry.get("note", ""))}
            filled += 1
    flags = list(dict.fromkeys(list(card.get("red_flags", []) or []) + list(auto.get("red_flags", []) or [])))
    extra = {k: auto[k] for k in ("page_strengths", "page_risks", "subscription") if auto.get(k)}
    return {**card, **extra, "scores": scores, "red_flags": flags}, filled


def _news(folder: Path) -> dict:
    """The IPO's saved news headlines (ipo_analysis/ipo_news.py), or an empty record."""
    data = _read_json(folder / "news.json")
    if not isinstance(data, dict):
        return {"readAt": "", "items": [], "says": {}}
    return {"readAt": str(data.get("readAt", "")), "items": list(data.get("items", []))[:8], "says": dict(data.get("says", {}))}


def _document_problem(folder: Path) -> str:
    """Why the SME offer document found for this IPO could not be read by code (sme_documents.py), or ''."""
    data = _read_json(folder / "offer_document_problem.json")
    figures = folder / "offer_document.json"
    return str(data.get("reason", "")) if isinstance(data, dict) and not figures.is_file() else ""


def _ai_extras(folder: Path) -> dict:
    """What Gemini added (ipo_ai_review.py): the plain-words verdict, the live check, and the document review's
    counts. Reading only; the scores Gemini gave are already in the card."""
    explain, live, review = (_read_json(folder / n) for n in ("ai_explain.json", "live_check.json", "ai_review.json"))
    explain, live, review = (x if isinstance(x, dict) else {} for x in (explain, live, review))
    return {"aiExplanation": str(explain.get("text", "")), "aiLive": {k: live[k] for k in
                                                                     ("checkedAt", "problem", "subscription", "anchors")
                                                                     if k in live},
            "aiReview": ({"document": review.get("document", ""), "reviewedAt": review.get("reviewedAt", ""),
                          "kept": len(review.get("scores", {})), "dropped": list(review.get("dropped", []))[:20],
                          "model": review.get("model", "")} if review else None)}


def _track_record(base: Path) -> dict:
    """data/ipo/track_record.json (ipo_track_record.py): past verdicts against their listing-day prices."""
    data = _read_json(base / "track_record.json")
    if not isinstance(data, dict) or not isinstance(data.get("ipos"), dict):
        return {"ipos": [], "summary": {}}
    rows = sorted(({"folder": k, **v} for k, v in data["ipos"].items() if isinstance(v, dict)),
                  key=lambda e: str(e.get("listingDate", "")), reverse=True)
    return {"ipos": rows, "summary": data.get("summary", {})}


def load_all(base: Path = IPO_DATA) -> dict:
    """Every IPO in the live list, plus every folder with a card. The owner's scorecard.toml wins over a Gemini
    draft (ai_scorecard.json); the live list's dates and status win over both, being the newest."""
    ratings, problems = [], []
    live = _read_json(base / "live_list.json") or {}
    live_ipos = {i["folder"]: i for i in live.get("ipos", []) if isinstance(i, dict) and i.get("folder")}
    folders = sorted({p.parent.name for p in base.glob("*/scorecard.toml")}
                     | {p.parent.name for p in base.glob("*/ai_scorecard.json")} | set(live_ipos))
    # a code-rule card alone is shown only while its IPO is in the live list (old IPOs drop off by themselves)
    for name in folders:
        card, scored_by = None, ""
        own = base / name / "scorecard.toml"
        if own.exists():
            try:
                card, scored_by = tomllib.loads(own.read_text(encoding="utf-8-sig")), "Owner (with Claude)"
            except (tomllib.TOMLDecodeError, OSError) as problem:
                problems.append(f"{name}: the scorecard could not be read ({problem})")
        if card is None:
            draft = _read_json(base / name / "ai_scorecard.json")
            if isinstance(draft, dict):
                card, scored_by = draft, str(draft.get("scored_by", "Gemini draft"))
        now_live = live_ipos.get(name)
        auto = _read_json(base / name / "auto_scorecard.json") if now_live else None
        if isinstance(auto, dict):
            if card is None:
                card, scored_by = auto, str(auto.get("scored_by", "Code rules"))
            else:
                card, filled = merge_auto(card, auto)
                if filled:
                    scored_by += f" + code rules for {filled} metric(s) from the saved page"
        if card is None:
            if own.exists() and not now_live:          # only a broken card: reported above, not shown
                continue
            card, scored_by = {}, "Not scored yet"
        if now_live:
            card = {**card, **{k: now_live[k] for k in LIVE_FIELDS if now_live.get(k)}}
        result = rate(card)
        result.update(folder=name, scoredBy=scored_by, inLiveList=bool(now_live),
                      subscription=str((now_live or {}).get("subscription", "")),
                      liveSources=[str(s) for s in (now_live or {}).get("sources", [])],
                      # False = only the list page is saved; the IPO's own page is needed for a real score
                      ownPageSaved=bool((now_live or {}).get("detailPage", own.exists())),
                      foundOnSebi=bool((now_live or {}).get("foundOnSebi")),
                      priceBandFrom=str((now_live or {}).get("priceBandFrom", "")),
                      news=_news(base / name), documentProblem=_document_problem(base / name),
                      **_ai_extras(base / name))
        ratings.append(result)
    order = {"Open": 0, "Upcoming": 1, "Closed": 2, "Listed": 3}
    ratings.sort(key=lambda r: (order.get(r["status"], 4), r["openDate"]))
    refresh = _read_json(base / "refresh_state.json")
    return {"builtAt": datetime.now(timezone.utc).isoformat(timespec="seconds"), "ipos": ratings,
            "problems": problems, "liveFetchedAt": str(live.get("fetchedAt", "")),
            "refresh": refresh if isinstance(refresh, dict) else None, "trackRecord": _track_record(base)}


def build(base: Path = IPO_DATA, say=print) -> Path:
    base.mkdir(parents=True, exist_ok=True)
    data = load_all(base)
    target = base / "ratings.json"
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=1), encoding="utf-8")
    temporary.replace(target)
    for r in data["ipos"]:
        say(f"{r['company']}: {r['rating'] or 'Not rated'} ({r['state']}), {r['decision']}, "
            f"{r['total']:g} of {r['assessed']} scored points")
    for p in data["problems"]:
        say("PROBLEM: " + p)
    say(f"Saved: {target}")
    return target


if __name__ == "__main__":
    build()
    sys.exit(0)
