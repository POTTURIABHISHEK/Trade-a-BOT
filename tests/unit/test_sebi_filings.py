"""
test_sebi_filings.py

WHAT IT DOES : Checks the SEBI step with made-up pages and text: finding the IPO in SEBI's list, reading the official
               figures table in its different layouts, P/E, P/B and the OFS share, and that only SEBI links are opened.
WHY NEEDED   : A wrong figure read from a prospectus would give a wrong rating; a figure that cannot be read must stay
               not known (docs/IPO_ANALYSIS_PLAN.md section 9).
CHANGE IT    : when ipo_analysis/sebi_filings.py changes.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT. No website is contacted.
"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ipo_analysis"))
import sebi_filings as sf                                                     # noqa: E402

LISTING = """<tr role="row" class="odd">
 <td>Nov 30, 2026</td>
 <td><a href="https://www.sebi.gov.in/filings/public-issues/nov-2026/travelstack-tech-limited-rhp_103325.html"  target="_blank"
 title="Travelstack Tech Limited - RHP <br><a href= 'https://www.sebi.gov.in/sebi_data/commondocs/nov-2026/Travelstack%20Tech%20Limited-p_p.pdf' style=color:#000000>Travelstack Tech Limited - Abridged Prospectus</a>" class="points"> Travelstack</a></td></tr>
<tr><td>Nov 30, 2026</td>
 <td><a href="https://www.sebi.gov.in/filings/public-issues/nov-2026/tmc-transformers-india-limited-rhp_103902.html" target="_blank"
 title="TMC TRANSFORMERS (INDIA) LIMITED - RHP <br><a href= 'https://www.sebi.gov.in/sebi_data/commondocs/nov-2026/TMC%20TRANSFORMERS%20(INDIA)%20LIMITED-p_p.pdf' style=color:#000000>x</a>" class="points">TMC</a></td></tr>"""

MILLIONS = """Summary of Restated Financial Information
(in ₹ millions, except per share data)
Particulars As at and for the three months ended June 30, 2026 Fiscal 2026 Fiscal 2025 Fiscal 2024
Revenue from operations 2,333.48 9,681.22  7,163.48   5,477.69
Restated profit after tax                      29.70                        431.58

 (62.71) (1,140.74)
EBIDTA(1) 63.12  176.40  33.49 (1,098.72)
- Basic(in ₹)(2) 0.21 3.05  (1.02)   (28.18)
- Diluted(in ₹)(3) 0.20 2.86  (1.02)   (28.18)
Net Worth(4) 1,982.32 1,934.45         1,307.36            (5,728.08)
Net Asset Value Per Equity Share(5) 13.36 13.16 11.43   (51.11)
Total borrowings(6)  1,297.16 1,160.64 781.35 810.86
Notes:
"""

LAKHS_SERIALS = """Summary of Restated Consolidated Financial Information
(₹ in lakhs)
Particulars For the period ended on June 30, 2026 For the Fiscal Year ended on March 31, 2026 2025 2024
1 Net Worth 11,932.08 11,674.03 7,325.81 6,010.80
2 Revenue from Operations 14,231.73 56,188.89 47,503.19 38,985.95
3 Profit / (loss) for the period  302.12 2,590.33 1,821.26 1,482.63
4 Total Borrowings 9,211.72 8,733.90 8,477.43 8,016.33
"""

BROKEN = """Summary of Restated Financial Information
(in ₹ millions)
Particulars Fiscal 2026 Fiscal 2025 Fiscal 2024
Revenue from operations 9,681.22 7,163.48
Net Worth 1,934.45 1,307.36 2,000.00
"""


def test_listing_rows_and_name_matching():
    rows = sf.parse_listing(LISTING)
    assert [r["date"] for r in rows] == ["2026-11-30", "2026-11-30"]
    assert rows[0]["pdf"].endswith("Travelstack%20Tech%20Limited-p_p.pdf")
    assert sf.match("TMC Transformers (India)", rows)["title"].startswith("TMC TRANSFORMERS")
    assert sf.match("Travelstack Tech", rows) is rows[0]
    assert sf.match("Travelstack", rows) is None            # every word must agree
    assert sf.match("A J Packaging", rows) is None


def test_millions_table_with_wrapped_rows_and_footnotes():
    table = sf.summary_table(MILLIONS)
    assert table["periods"] == ["part June 30, 2026", "FY26", "FY25", "FY24"]
    rows = table["rows"]
    assert rows["revenue"] == [233.35, 968.12, 716.35, 547.77]          # millions -> crore
    assert rows["pat"] == [2.97, 43.16, -6.27, -114.07]                 # figures on the next lines, brackets negative
    assert rows["net_worth"][1] == 193.45 and rows["borrowings"][1] == 116.06
    assert rows["eps"] == [0.21, 3.05, -1.02, -28.18]                   # per share: not scaled, Diluted not mixed in
    assert rows["nav"][1] == 13.16


def test_lakhs_table_with_serial_numbers_and_bare_years():
    table = sf.summary_table(LAKHS_SERIALS)
    assert table["periods"] == ["part June 30, 2026", "FY26", "FY25", "FY24"]
    assert table["rows"]["revenue"][1] == 561.89                         # lakhs -> crore
    assert table["rows"]["pat"] == [3.02, 25.9, 18.21, 14.83]


def test_a_row_with_the_wrong_count_stays_not_known():
    rows = sf.summary_table(BROKEN)["rows"]
    assert "revenue" not in rows
    assert rows["net_worth"] == [193.45, 130.74, 200.0]


def test_valuation_only_from_known_inputs():
    assert sf.valuation({"price_band": "Rs 166 - Rs 175", "eps_latest": 3.05, "nav_latest": 13.16,
                         "fresh_issue_crore": 200, "issue_size_crore": 450}) == {"pe": 57.4, "pb": 13.3, "ofs_percent": 55.6}
    assert sf.valuation({"price_band": "Rs 175", "eps_latest": -1.0}) == {"pe": 0.0}
    assert sf.valuation({"price_band": "", "eps_latest": 3.0, "fresh_issue_crore": 900, "issue_size_crore": 450}) == {}


def test_only_https_sebi_links_are_opened():
    with pytest.raises(sf.SebiError):
        sf.safe_link("https://example.com/a.pdf")
    with pytest.raises(sf.SebiError):
        sf.safe_link("http://www.sebi.gov.in/a.pdf")
    assert sf.safe_link("https://www.sebi.gov.in/x/Integris Medtech Limited-p_p.PDF").endswith("Integris%20Medtech%20Limited-p_p.PDF")


def test_update_downloads_once_and_skips_sme(tmp_path, monkeypatch):
    asked = []
    monkeypatch.setattr(sf, "read_prospectus", lambda body: {"income_by_year": {"FY26": 1.0}})

    def get(link):
        asked.append(link)
        return LISTING.encode() if "HomeAction" in link else b"%PDF-1.4 made up"

    live = {"travelstack_tech": {"company": "Travelstack Tech", "board": "Mainboard"},
            "a_j_packaging": {"company": "A J Packaging", "board": "SME"}}
    found = sf.update(live, tmp_path, wait=lambda s: None, get=get, say=lambda s: None)
    assert set(found) == {"travelstack_tech"} and found["travelstack_tech"]["sebi_filed_on"] == "2026-11-30"
    record = json.loads((tmp_path / "travelstack_tech" / sf.SOURCE_NAME).read_text(encoding="utf-8"))
    assert record["link"].endswith(".pdf") and len(asked) == 2
    sf.update(live, tmp_path, wait=lambda s: None, get=get, say=lambda s: None)
    assert len(asked) == 2                                   # saved already: nothing fetched again


def test_a_saved_prospectus_is_matched_by_the_name_on_its_first_pages():
    live = {"a_j_packaging": {"company": "A J Packaging"},
            "shree_balajee_tapes_and_packaging": {"company": "Shree Balajee Tapes and Packaging"}}
    assert sf.which_ipo("RED HERRING PROSPECTUS\nA J PACKAGING LIMITED\nOur Company", live) == "a_j_packaging"
    assert sf.which_ipo("SHREE BALAJEE TAPES & PACKAGING LIMITED", live) == "shree_balajee_tapes_and_packaging"
    assert sf.which_ipo("SOME OTHER COMPANY LIMITED", live) is None


def test_saved_pdfs_are_read_once_and_unknown_ones_are_left_out(tmp_path, monkeypatch):
    inbox, base = tmp_path / "inbox", tmp_path / "data"
    inbox.mkdir()
    (inbox / "rhp (1).pdf").write_bytes(b"%PDF made up one")
    (inbox / "other.pdf").write_bytes(b"%PDF made up two")
    texts = {b"%PDF made up one": "A J PACKAGING LIMITED red herring prospectus", b"%PDF made up two": "ANOTHER LIMITED"}
    reads = []
    monkeypatch.setattr(sf, "pdf_text", lambda body: texts[body])
    monkeypatch.setattr(sf, "read_prospectus", lambda body: reads.append(body) or {"income_by_year": {"FY26": 5.0}})
    live = {"a_j_packaging": {"company": "A J Packaging"}}
    found = sf.from_saved_pdfs(inbox, live, base, say=lambda m: None)
    assert list(found) == ["a_j_packaging"] and found["a_j_packaging"]["document"] == "saved prospectus"
    assert sf.from_saved_pdfs(inbox, live, base, say=lambda m: None)["a_j_packaging"]["income_by_year"] == {"FY26": 5.0}
    assert len(reads) == 1                                    # the second refresh used the stored reading
