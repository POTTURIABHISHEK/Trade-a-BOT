"""Checks the IPO analysis with made-up files and figures. No website is contacted."""
import io
import sys
import tomllib
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ipo_analysis"))
import analyse_ipo                                                          # noqa: E402
import fetch_prospectus as fetch                                            # noqa: E402
import ipo_checks as checks                                                 # noqa: E402
import read_prospectus                                                      # noqa: E402

PDF = b"%PDF-1.4 made up"


@pytest.mark.parametrize("link", [
    "http://www.sebi.gov.in/a.pdf", "https://sebi.gov.in.bad.com/a.pdf", "https://badsebi.gov.in/a.pdf",
    "https://www.sebi.gov.in@bad.com/a.pdf", "https://www.sebi.gov.in:8443/a.pdf", "https://127.0.0.1/a.pdf",
    "file:///c:/a.pdf", "https://bad.com\\@www.nseindia.com/a.pdf"])
def test_only_plain_official_links_are_opened(link):
    with pytest.raises(fetch.ProspectusError):
        fetch.check_link(link)


def test_official_links_pass_and_a_redirect_elsewhere_is_refused():
    for link in ("https://www.sebi.gov.in/x.pdf", "https://nsearchives.nseindia.com/x.zip",
                 "https://www.bseindia.com/x.pdf"):
        assert fetch.check_link(link) == link
    with pytest.raises(fetch.ProspectusError):
        fetch._CheckedRedirects().redirect_request(None, None, 302, "", {}, "https://bad.com/x.pdf")


def zipped(*names):
    box = io.BytesIO()
    with zipfile.ZipFile(box, "w") as archive:
        for name in names:
            archive.writestr(name, PDF)
    return box.getvalue()


def test_only_a_real_pdf_is_saved_and_never_over_a_different_one(tmp_path):
    folder = tmp_path / "abc"
    fetch.from_link(folder, "https://www.sebi.gov.in/a.pdf", open_link=lambda link: io.BytesIO(PDF))
    assert (folder / "prospectus.pdf").read_bytes() == PDF and "sebi.gov.in" in (folder / "source.json").read_text()
    assert fetch.pdf_from(zipped("../../evil.pdf")) == PDF               # only the content is taken, not the name
    for bad in (b"<html>refused</html>", zipped("a.pdf", "b.pdf"), b"PK broken"):
        with pytest.raises(fetch.ProspectusError):
            fetch.pdf_from(bad)
    with pytest.raises(fetch.ProspectusError):
        fetch.save(folder, b"%PDF-other", "x")
    assert fetch.folder_name("../Evil Co. Ltd!") == "evil_co_ltd"


def test_pages_figures_and_warning_words_are_pointed_to(tmp_path):
    from reportlab.pdfgen.canvas import Canvas
    path = tmp_path / "made_up.pdf"
    pdf = Canvas(str(path))
    for lines in (["RISK FACTORS", "None of our Promoters is a wilful defaulter."],
                  ["Revenue from operations 181.20 150.00 120.50"], []):
        for number, line in enumerate(lines):
            pdf.drawString(60, 760 - 20 * number, line)
        pdf.showPage()
    pdf.save()
    found = read_prospectus.study(read_prospectus.pages_of(path))
    assert found["pages"] == 3 and found["unread"] == [3] and found["parts"]["Risk factors"] == [1]
    assert found["figures"]["revenue"] == [(2, "Revenue from operations 181.20 150.00 120.50")]
    assert found["warnings"]["Defaulter or barred"][0][0] == 1
    assert "pointers, not checked figures" in read_prospectus.leads_page("ABC", found)


GOOD_FIGURES = {
    "revenue": [100, 120, 150], "profit_after_tax": [10, 14, 20], "operating_cash_flow": [9, 12, 18],
    "borrowings": 20, "net_worth": 100, "return_on_net_worth_percent": 20, "price_to_earnings_at_top_price": 18,
    "similar_companies_average_price_to_earnings": 24, "offer_for_sale_percent_of_issue": 20,
    "promoter_holding_after_issue_percent": 60, "general_purposes_percent_of_new_money": 20,
    "top_ten_customers_percent_of_sales": 30, "legal_cases_amount": 5, "auditor_report": "clean",
    "criminal_cases_against_promoters_or_directors": "no", "wilful_defaulter_or_barred": "no"}


def entries(**changes):
    return {k: {"value": v, "page": 7} for k, v in {**GOOD_FIGURES, **changes}.items()}


def result(found, lender=False):
    return checks.result_of(checks.run_checks(found, lender), lender)[0]


def test_each_result_follows_the_written_order():
    assert result(entries()) == "Mostly positive"
    assert result(entries(offer_for_sale_percent_of_issue=80)) == "Mixed"
    assert result(entries(offer_for_sale_percent_of_issue=80, price_to_earnings_at_top_price=40,
                          top_ten_customers_percent_of_sales=75)) == "Mostly negative"
    assert result(entries(profit_after_tax=[10, 14, -2])) == "Serious concerns"
    assert result(entries(net_worth=-5)) == "Serious concerns"
    assert result(entries(auditor_report="going concern")) == "Serious concerns"
    assert result(entries(), lender=True) == "Mostly positive"


def test_a_figure_without_a_page_or_with_a_wrong_form_is_unknown():
    no_page = entries()
    no_page["auditor_report"]["page"] = 0
    assert result(no_page) == "Not enough information"
    for key, value in (("profit_after_tax", [1, 2]), ("profit_after_tax", "10, 14, 20"),
                       ("price_to_earnings_at_top_price", float("nan")), ("wilful_defaulter_or_barred", "maybe"),
                       ("price_to_earnings_at_top_price", True)):
        assert result(entries(**{key: value})) == "Not enough information", (key, value)
    assert result({}) == "Not enough information"
    # a known serious fault still shows when other figures are missing
    assert result({"wilful_defaulter_or_barred": {"value": "yes", "page": 3}}) == "Serious concerns"


def test_only_a_clearly_positive_result_is_apply():
    assert checks.decision_of("Mostly positive") == "APPLY"
    for other in ("Mixed", "Mostly negative", "Serious concerns", "Not enough information", "anything else"):
        assert checks.decision_of(other) == "DENY"
    missing = analyse_ipo.report_page("ABC", {}, {}, False)
    assert "Decision: **DENY**" in missing and "does not show the company is bad" in missing


def test_the_blank_figure_sheet_gives_all_unknown_and_the_report_warns_it_is_untested():
    sheet = tomllib.loads(analyse_ipo.figure_sheet("ABC"))
    assert {c.mark for c in checks.run_checks(sheet)} == {checks.UNKNOWN}
    page = analyse_ipo.report_page("ABC", {}, entries(), False)
    assert "Decision: **APPLY**" in page and "Mostly positive" in page
    assert "not been tested on past IPOs" in page and "[PDF page 7]" in page
