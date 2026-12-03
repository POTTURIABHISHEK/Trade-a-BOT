"""
test_offer_documents.py

WHAT IT DOES : Checks that figures copied from an SME offer document become the right facts: crore from lakh, EBITDA
               margin from its parts or as printed, debt to equity, ROE, part year, fresh issue and issue size at the
               top of the price band, and the document named as the source. A broken file is skipped, not fatal.
WHY NEEDED   : A wrong unit or ratio would score an SME on figures it never reported (docs/IPO_ANALYSIS_PLAN.md s. 9).
CHANGE IT    : when offer_documents.py changes.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT. Made-up figures; nothing is downloaded.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ipo_analysis"))
import offer_documents as od                                                 # noqa: E402

DOC = {"document": "Red Herring Prospectus", "dated": "2026-11-25", "link": "https://example.com/rhp.pdf",
       "years": ["FY26", "FY25"], "revenue": {"FY26": 10000, "FY25": 8000}, "pat": {"FY26": 500, "FY25": 300},
       "pbt": {"FY26": 700, "FY25": 400}, "finance_cost": {"FY26": 100, "FY25": 100},
       "depreciation": {"FY26": 50, "FY25": 40}, "other_income": {"FY26": 50, "FY25": 40},
       "net_worth": 2500, "borrowings": 1000, "part": {"period": "June 30, 2026", "revenue": 3000, "pat": 120},
       "eps_latest": 7.5, "nav_latest": 25.0, "fresh_shares": 1_000_000, "ofs_shares": 250_000,
       "uses": [{"use": "Working capital requirement", "lakh": 600}], "risks": ["Top customers"]}


def test_figures_become_facts_in_crore_with_worked_out_ratios():
    f = od.facts_from(DOC, "Rs 85 - Rs 90")
    assert f["income_by_year"] == {"FY26": 100.0, "FY25": 80.0} and f["pat_by_year"]["FY26"] == 5.0
    assert f["ebitda_margin_by_year"] == {"FY26": 8.0, "FY25": 6.25}          # (700+100+50-50)/10000
    assert f["net_worth_crore"] == 25.0 and f["debt_equity"] == 0.4 and f["roe"] == 20.0
    assert f["part_year"] == {"period": "June 30, 2026", "income": 30.0, "pat": 1.2}
    assert f["fresh_issue_crore"] == 9.0 and f["issue_size_crore"] == 11.25
    assert f["uses"] == [{"use": "Working capital requirement", "what": "", "crore": 6.0}]
    assert f["document"] == "offer document" and f["document_label"] == "Red Herring Prospectus dated 2026-11-25"
    assert f["sebi_link"] == "https://example.com/rhp.pdf"


def test_printed_ebitda_wins_and_missing_parts_give_no_margin():
    doc = dict(DOC, ebitda={"FY26": 900})
    doc.pop("other_income")
    f = od.facts_from(doc)
    assert f["ebitda_margin_by_year"] == {"FY26": 9.0}                       # FY25 has no parts: not known
    assert "fresh_issue_crore" not in f                                      # no price band: not worked out


def test_read_all_skips_broken_files_and_other_ipos(tmp_path):
    (tmp_path / "good").mkdir()
    (tmp_path / "good" / od.FILE).write_text(json.dumps(DOC), encoding="utf-8")
    (tmp_path / "bad").mkdir()
    (tmp_path / "bad" / od.FILE).write_text("{not json", encoding="utf-8")
    said = []
    found = od.read_all({"good": {"price_band": "Rs 90"}, "bad": {}, "none": {}}, tmp_path, say=said.append)
    assert list(found) == ["good"] and said and "bad" in said[0]


def test_saved_sme_files_are_complete():
    """The four files copied on 3 Dec 2026 each give three years of income and profit, and a source link."""
    for folder in ("vishwas_refoils_consumer", "a_j_packaging", "shree_balajee_tapes_and_packaging", "shreyas_fabtech"):
        path = ROOT / "data" / "ipo" / folder / od.FILE
        if not path.is_file():                                               # data/ is not in git
            continue
        f = od.facts_from(json.loads(path.read_text(encoding="utf-8")), "Rs 100")
        assert len(f["income_by_year"]) == 3 and len(f["pat_by_year"]) == 3 and f["sebi_link"].startswith("https://")
