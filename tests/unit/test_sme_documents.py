"""
test_sme_documents.py

WHAT IT DOES : Checks the automatic SME offer-document route (docs/IPO_ANALYSIS_PLAN.md section 9): the code reader
               (split numbers, dashes, stub period, restated tables only, the EPS / NAV share-count check), finding the
               company's document on lead managers' pages (link words, the heading above, a company page), the
               safety rules (no exchange sites, robots.txt, never over a hand copy) and, when the four real documents
               of 3 Dec 2026 are on this PC, that the code reads the same figures as the hand copy.
WHY NEEDED   : A misread SME figure would score an IPO on numbers it never reported.
CHANGE IT    : when sme_reader.py or sme_documents.py change.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT. Made-up pages; nothing is downloaded.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ipo_analysis"))
import sme_documents as sd                                                   # noqa: E402
import sme_reader as r                                                       # noqa: E402

COVER = """RED HERRING PROSPECTUS Dated: November 25, 2026
MADE UP FOODS LIMITED
DETAILS OF THE ISSUE Fresh Issue Up to 10,00,000* Equity Shares aggregating to [●] NA Up to 10,00,000* Equity Shares"""
PL = """SUMMARY OF RESTATED FINANCIAL INFORMATION
RESTATED SUMMARY OF PROFIT AND LOSS STATEMENT
(₹ in Lakhs)
Particulars For the period ended June 30, 2026 March 31,
2026
March 31,
2025
March 31,
2024
I Revenue from operations (Net) 1,000.00 4,0 00.00 3,000.00 2,000.00
II Other income 1.00 2.00 1.50 -
VII Profit Before Tax (V-VI) 60.00 300.00 200.0 0 100.00
Finance Costs 5.00 20.00 15.00 10.00
Depreciation and amortisation Expense 4.00 15.00 12.00 8.00
IX Profit After Tax (VII-VIII) 45.00 225.00 150.00 75.00
Earnings per equity share
a) Basic EPS 0.45 2.25 1.50 0.75"""
SHEET = """RESTATED SUMMARY OF STATEMENT OF ASSETS AND LIABILITIES
(₹ in Lakhs)
Particulars As at June 30, 2026 As at March 31, 2026 As at March 31, 2025 As at March 31, 2024
Share Capital 1,000.00 1,000.00 500.00 500.00
Reserves and Surplus 600.00 500.00 300.00 200.00
Total Equity 1,600.00 1,500.00 800.00 700.00
Long-Term Borrowings 100.00 120.00 50.00 -
Short-term borrowings 400.00 380.00 300.00 200.00
TOTAL EQUITY AND LIABILITIES 3,000.00 2,900.00 2,000.00 1,500.00"""
BASIS = """BASIS FOR ISSUE PRICE
1. Basic and Diluted Earnings per Share
March 31, 2026 2.25 3
March 31, 2025 1.50 2
4. Net Asset Value per Equity Share
As on March 31, 2026 15.00
After the Issue [●]"""
OBJECTS = """OBJECTS OF THE ISSUE
Schedule of Implementation, Requirement of Funds and Utilization of Net Proceeds
Sr.
No. Particulars Estimated Amount
1 To fund capital expenditure for
a new plant
500.00 [●]
2 General corporate purposes * [●]"""
RISKS = """SECTION II – RISK FACTORS
INTERNAL RISK FACTORS
1. Our revenues come mostly from one state, which exposes us to regional risk.
2. A large part of revenue comes from our top ten customers today."""


def document(**swap) -> list[str]:
    pages = {"cover": COVER, "risks": RISKS, "pl": PL, "sheet": SHEET, "basis": BASIS, "objects": OBJECTS}
    pages.update(swap)
    return [pages["cover"], "TABLE OF CONTENTS\nRISK FACTORS ........ 20", pages["risks"], pages["sheet"], pages["pl"],
            pages["objects"], pages["basis"]]


def test_figures_join_split_numbers_and_read_dashes_and_brackets():
    assert r.figures("2,541.7 9 1,0 70.91 (208.10) - 5.00") == [2541.79, 1070.91, -208.10, None, 5.0]


def test_reads_a_whole_document():
    got = r.read(document(), "https://lead-manager.example/rhp.pdf", "2026-12-03")
    assert got["document"] == "Red Herring Prospectus" and got["dated"] == "2026-11-25"
    assert got["years"] == ["FY26", "FY25", "FY24"]
    assert got["revenue"] == {"FY26": 4000.0, "FY25": 3000.0, "FY24": 2000.0}
    assert got["pat"]["FY26"] == 225.0 and got["pbt"]["FY25"] == 200.0 and got["other_income"]["FY24"] == 0.0
    assert got["net_worth"] == 1500.0 and got["borrowings"] == 500.0
    assert got["eps_latest"] == 2.25 and got["nav_latest"] == 15.0
    assert got["fresh_shares"] == 1_000_000 and got["ofs_shares"] == 0
    assert got["part"] == {"period": "June 30, 2026", "revenue": 1000.0, "pat": 45.0}
    assert got["uses"] == [{"use": "To fund capital expenditure for a new plant", "lakh": 500.0}]
    assert got["risks"][0].startswith("Our revenues come mostly from one state")
    assert got["pages"]["profit and loss"] == 5 and got["copied"].startswith("Read by code")


def test_refuses_when_eps_and_nav_disagree():
    with pytest.raises(r.NotRead, match="check failed"):
        r.read(document(basis=BASIS.replace("15.00", "30.00")), "", "2026-12-03")


def test_refuses_when_a_row_has_the_wrong_number_of_figures():
    with pytest.raises(r.NotRead):
        r.read(document(pl=PL.replace("225.00 150.00", "225.00")), "", "2026-12-03")


def test_uses_need_the_general_corporate_row_to_be_complete():
    assert r.uses_of_money(["OBJECTS OF THE ISSUE\nUtilization of Net Proceeds\n1 New plant 500.00"]) == []


def test_company_key_ignores_spaces_and_limited():
    assert sd.key("A J Packaging Limited") == sd.key("AJ Packaging Ltd.") == "ajpackaging"
    assert sd.key("Vishwas Refoils & Consumer Limited") == sd.key("Vishwas Refoils and Consumer Ltd")


def test_kind_of_a_link():
    assert sd.kind_of("RHP - Made Up Foods") == "Red Herring Prospectus"
    assert sd.kind_of("DRHP---Made-Up-Foods.pdf") == "Draft Red Herring Prospectus"
    assert sd.kind_of("Prospectus") == "Prospectus"
    for other in ("Abridged Prospectus", "Abriged-Prospectus.pdf", "Addendum to DRHP", "Pre-Issue Advt", "General Information Document"):
        assert sd.kind_of(other) is None


PAGE = """<html><body>
<h3>Other Company Limited</h3><a href="/files/Red-Herring-Prospectus-1.pdf">Red Herring Prospectus</a>
<h3>Made Up Foods Limited</h3>
<a href="/files/Abridged.pdf">Abridged Prospectus</a>
<a href="/files/Draft-Red-Herring-Prospectus.pdf">Draft Red Herring Prospectus</a>
<a href="/files/Red-Herring-Prospectus.pdf">Red Herring Prospectus</a>
<a href='https://lm.example/Admin/x.pdf' aria-label='View DRHP - Made Up Foods Limited- August 21, 2026 PDF'></a>
<a href="https://lm.example/offer-documents/ipo/made-up-foods-limited">Made Up Foods Limited</a>
</body></html>"""


def test_finds_the_companys_documents_best_first_and_its_own_page():
    docs, follow = sd.candidates(PAGE, "https://lm.example/offer-documents/", "Made Up Foods Limited")
    assert [d["kind"] for d in docs] == ["Red Herring Prospectus", "Draft Red Herring Prospectus",
                                         "Draft Red Herring Prospectus"]
    assert docs[0]["url"] == "https://lm.example/files/Red-Herring-Prospectus.pdf"
    assert all("Red-Herring-Prospectus-1" not in d["url"] for d in docs)          # the other company's
    assert follow == ["https://lm.example/offer-documents/ipo/made-up-foods-limited"]


def test_fetcher_refuses_exchanges_plain_http_and_robots_disallow():
    class Reply:
        def __init__(self, body):
            self.body = body

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self, n):
            return self.body

    asked = []

    def opener(request, timeout):
        asked.append(request.full_url)
        return Reply(b"User-agent: *\nDisallow: /private/\n")

    f = sd.Fetcher(0, opener=opener, wait=lambda s: None)
    assert not f.allowed("https://www.nseindia.com/emerge/x.pdf") and not f.allowed("https://bseindia.com/x.pdf")
    assert not f.allowed("http://lm.example/x.pdf")
    assert not f.allowed("https://lm.example/private/x.pdf") and f.allowed("https://lm.example/docs/x.pdf")
    assert asked == ["https://lm.example/robots.txt"]                              # robots.txt read once


def test_read_new_never_overwrites_a_hand_copy_and_records_a_refusal(tmp_path, monkeypatch):
    for folder in ("hand", "code"):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "offer_document.pdf").write_bytes(b"%PDF made up")
    (tmp_path / "hand" / "offer_document.json").write_text(json.dumps({"copied": "Copied by Claude"}), encoding="utf-8")
    monkeypatch.setattr(r, "pdf_pages", lambda path: document(basis=BASIS.replace("15.00", "30.00")))
    said = sd.read_new({"hand": {"company": "Made Up"}, "code": {"company": "Made Up"}}, tmp_path, "2026-12-03",
                       say=lambda *_: None)
    assert "hand" not in said and "check failed" in said["code"]
    assert json.loads((tmp_path / "hand" / "offer_document.json").read_text(encoding="utf-8")) == {"copied": "Copied by Claude"}
    assert "check failed" in (tmp_path / "code" / "offer_document_problem.json").read_text(encoding="utf-8")
    monkeypatch.setattr(r, "pdf_pages", lambda path: document())
    assert sd.read_new({"code": {"company": "Made Up"}}, tmp_path, "2026-12-03", say=lambda *_: None) == {"code": "read"}
    assert not (tmp_path / "code" / "offer_document_problem.json").exists()


def test_fetch_new_takes_the_best_document_that_names_the_company(tmp_path, monkeypatch):
    class FakeFetch:
        def page(self, url):
            return PAGE

        def pdf(self, url):
            return b"%PDF " + url.encode()

    monkeypatch.setattr(sd, "_first_pages", lambda path: ([COVER], 300))
    cfg = {"sme_auto_fetch": True, "sme_lead_manager_pages": ["https://lm.example/offer-documents/"]}
    changed = sd.fetch_new({"made": {"company": "Made Up Foods Limited"}}, tmp_path, cfg, tmp_path / "inbox",
                           fetch=FakeFetch(), say=lambda *_: None)
    source = json.loads((tmp_path / "made" / "offer_document_source.json").read_text(encoding="utf-8"))
    assert changed == ["made"] and source["kind"] == "Red Herring Prospectus"
    assert source["url"] == "https://lm.example/files/Red-Herring-Prospectus.pdf"
    # a second run does not fetch again: the RHP is kept until a final Prospectus appears
    assert sd.fetch_new({"made": {"company": "Made Up Foods Limited"}}, tmp_path, cfg, tmp_path / "inbox",
                        fetch=FakeFetch(), say=lambda *_: None) == []


def test_fetch_new_with_fetching_off_contacts_nothing(tmp_path):
    class NoNet:
        def page(self, url):
            raise AssertionError("must not fetch")

    assert sd.fetch_new({"made": {"company": "Made Up Foods Limited"}}, tmp_path, {"sme_auto_fetch": False,
                        "sme_lead_manager_pages": ["https://lm.example/"]}, tmp_path, fetch=NoNet(),
                        say=lambda *_: None) == []


REAL = ("vishwas_refoils_consumer", "a_j_packaging", "shree_balajee_tapes_and_packaging", "shreyas_fabtech")


@pytest.mark.parametrize("folder", REAL)
def test_code_reads_the_same_figures_as_the_hand_copy(folder):
    """The four documents of 3 Dec 2026 (data/ is not in git: skipped where they are not saved)."""
    here = ROOT / "data" / "ipo" / folder
    if not (here / "offer_document.pages.json").is_file() or not (here / "offer_document.json").is_file():
        pytest.skip("the real document is not saved on this PC")
    hand = json.loads((here / "offer_document.json").read_text(encoding="utf-8"))
    if str(hand.get("copied", "")).startswith("Read by code"):
        pytest.skip("no hand copy to compare with")
    got = r.read(json.loads((here / "offer_document.pages.json").read_text(encoding="utf-8")), "", "2026-12-03")
    for k in ("document", "dated", "years", "revenue", "pat", "eps_latest", "nav_latest", "fresh_shares",
              "ofs_shares", "borrowings"):
        assert got[k] == hand[k], k
    assert abs(got["net_worth"] - hand["net_worth"]) <= 0.02                    # a printed total may round


def test_check_refuses_a_short_abridged_document_and_another_company(tmp_path, monkeypatch):
    monkeypatch.setattr(sd, "_first_pages", lambda path: (["ABRIDGED PROSPECTUS Dated: November 25, 2026 MADE UP FOODS LIMITED"], 12))
    with pytest.raises(ValueError, match="only 12 pages"):
        sd.check(tmp_path / "x.pdf", "Made Up Foods Limited")
    monkeypatch.setattr(sd, "_first_pages", lambda path: ([COVER], 300))
    with pytest.raises(ValueError, match="does not name"):
        sd.check(tmp_path / "x.pdf", "Other Company Limited")
    assert sd.check(tmp_path / "x.pdf", "Made Up Foods Limited") == "Red Herring Prospectus"
