"""
offer_documents.py

WHAT IT DOES : Reads data/ipo/<folder>/offer_document.json: figures copied exactly as printed (Rs lakh) from an IPO's
               own offer document (Red Herring Prospectus, Prospectus or Draft Prospectus) with the page they are on and
               the document's link, and turns them into the facts auto_score.py reads: income and profit by year,
               EBITDA margin, net worth, debt to equity, return on equity, the part year, EPS and NAV per share, the
               fresh issue, the uses of the money and the main risks.
WHY NEEDED   : SME IPOs are filed with NSE Emerge or BSE SME, not SEBI, so sebi_filings.py cannot fetch them, and their
               tables are laid out too differently to read safely by code. Owner (3 Dec 2026): fill the SME data from
               the PDF or other authentic sources. docs/IPO_ANALYSIS_PLAN.md section 9.
CHANGE IT    : when a new figure is needed from the document. Never type a figure that is not printed in it.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (3 Dec 2026). Each file says who copied it and when; the owner can check every figure against
               the page given. Ratios are worked out here, never copied, so they are the same for every IPO.
"""
import json
from pathlib import Path

FILE = "offer_document.json"
YEAR_ROWS = ("revenue", "pat")
EBITDA_PARTS = ("pbt", "finance_cost", "depreciation", "other_income")


def _crore(lakh: float) -> float:
    return round(lakh / 100, 2)


def ebitda(doc: dict, year: str) -> float | None:
    """EBITDA as printed, else profit before tax + finance cost + depreciation - other income (lakh)."""
    if year in doc.get("ebitda", {}):
        return float(doc["ebitda"][year])
    parts = [doc.get(p, {}).get(year) for p in EBITDA_PARTS]
    if any(x is None for x in parts):
        return None
    pbt, fin, dep, other = (float(x) for x in parts)
    return pbt + fin + dep - other


def top_price(band: str) -> float | None:
    import re
    prices = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", band or "")]
    return max(prices) if prices else None


def facts_from(doc: dict, price_band: str = "") -> dict:
    """The facts auto_score.py reads. Only what the document gives; nothing guessed."""
    years = list(doc["years"])                       # newest first, e.g. ["FY26", "FY25", "FY24"]
    latest = years[0]
    out: dict = {
        "income_by_year": {y: _crore(doc["revenue"][y]) for y in years if y in doc.get("revenue", {})},
        "pat_by_year": {y: _crore(doc["pat"][y]) for y in years if y in doc.get("pat", {})},
    }
    margins = {}
    for y in years:
        e, r = ebitda(doc, y), doc.get("revenue", {}).get(y)
        if e is not None and r:
            margins[y] = round(e / r * 100, 2)
    if margins:
        out["ebitda_margin_by_year"] = margins
    worth = doc.get("net_worth")
    if worth:
        out["net_worth_crore"] = _crore(worth)
        if doc.get("borrowings") is not None:
            out["debt_equity"] = round(float(doc["borrowings"]) / worth, 2)
        if latest in doc.get("pat", {}):
            out["roe"] = round(doc["pat"][latest] / worth * 100, 1)
    if doc.get("part"):
        p = doc["part"]
        out["part_year"] = {"period": p["period"], "income": _crore(p["revenue"]), "pat": _crore(p["pat"])}
    for key in ("eps_latest", "nav_latest"):
        if doc.get(key) is not None:
            out[key] = float(doc[key])
    top = top_price(price_band)
    if top and doc.get("fresh_shares") is not None:
        out["fresh_issue_crore"] = round(doc["fresh_shares"] * top / 1e7, 2)
        out["issue_size_crore"] = round((doc["fresh_shares"] + doc.get("ofs_shares", 0)) * top / 1e7, 2)
    if doc.get("uses"):
        out["uses"] = [{"use": u["use"], "what": u.get("what", ""), "crore": _crore(u["lakh"])} for u in doc["uses"]]
    if doc.get("risks"):
        out["risks"] = list(doc["risks"])
    if doc.get("lead_manager"):
        out["lead_manager"] = doc["lead_manager"]
    out["sebi_link"] = doc["link"]
    out["sebi_filed_on"] = doc["dated"]
    out["document"] = "offer document"
    out["document_label"] = f"{doc['document']} dated {doc['dated']}"
    return out


def read_all(live: dict[str, dict], base: Path, say=print) -> dict[str, dict]:
    """{folder: facts} for each open or coming IPO that has an offer_document.json. A broken file is reported and
    skipped; it never stops the rest."""
    found = {}
    for folder, facts in live.items():
        path = base / folder / FILE
        if not path.is_file():
            continue
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
            found[folder] = facts_from(doc, str(facts.get("price_band", "")))
        except (ValueError, KeyError, TypeError, ZeroDivisionError) as problem:
            say(f"  {folder}/{FILE}: could not be used ({problem})")
    return found
