"""Checks reading saved IPO pages, the code-rule scores and the refresh, with made-up pages. No website is contacted."""
import json
import os
import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ipo_analysis"))
import auto_score                                                           # noqa: E402
import ipo_scorecard as sc                                                  # noqa: E402
import ipoindex_pages as pages                                              # noqa: E402
import refresh_ipos                                                         # noqa: E402

TODAY = date(2026, 12, 2)


def list_card(name, slug, kind="mainboard", status="open", sub="5.2x", period="1 Dec - 3 Dec", issue="₹600 Cr"):
    return (f'<article class="hmcardsep-card x" data-ipo-item data-company="{name.lower()}" data-type="{kind}" '
            f'data-status="{status}" data-gmp="10" data-gmp-percent="12.5"><div class="hmcardsep-identity"><h3>'
            f'<a href="https://ipoindex.in/ipo/{slug}/">{name}</a></h3><div class="hmcardsep-sector">Metal</div></div>'
            f'<div class="hmcardsep-hero-value hmcardsep-price-band">₹100 - ₹105</div>'
            f'<div class="hmcardsep-data-value hmcardsep-issue">{issue}</div>'
            f'<div class="hmcardsep-data-value hmcardsep-lot">140</div>'
            f'<span class="hmcardsep-sub-value">{sub}</span>'
            f'<div class="hmcardsep-timeline-value">{period}</div><div class="hmcardsep-timeline-value">8 Dec</div>'
            f'</article>')


IPO_PAGE = """<html><head><link rel="canonical" href="https://ipoindex.in/ipo/alpha-steel-ipo/"></head><body>
<h1><span>Alpha Steel IPO</span></h1><div>Mainboard</div><div>Book Build</div><div>Closed</div><div>Metal</div>
<div>BSE, NSE</div><div>Price Band</div><div>₹100 - ₹105</div><div>Issue Size</div><div>₹600 Cr</div>
<div>Lot Size</div><div>140</div><div>OPEN</div><div>November 26, 2026</div><div>CLOSE</div><div>November 28, 2026</div>
<div>LISTING</div><div>December 3, 2026</div>
<div>Total Issue</div><div>₹600 Cr</div><div>Fresh Issue</div><div>₹450 Cr</div><div>Offer for Sale</div><div>₹150 Cr</div>
<div>Today’s GMP</div><div>₹15</div><div>+14.29%</div><div>Highest GMP</div><div>₹18</div><div>+17.14%</div>
<div>Day-wise bidding status (BSE, NSE)</div><div>28 Nov 2026, 5:00 PM</div>
<div>Subscription Breakdown</div><div>Overall 42.10x</div><div>QIB</div><div>95.5x</div><div>NII</div><div>40x</div>
<div>Retail (RII)</div><div>9.8x</div>
<div>IPOIndex Financial View</div><p>Total income grew from <b>₹400 crore</b> in FY24 to <b>₹480 crore</b> in FY25 and
reached <b>₹600 crore</b> in FY26. Profit after tax rose from <b>₹40 crore</b> in FY24 to <b>₹52 crore</b> in FY25 and
climbed to <b>₹66 crore</b> in FY26. EBITDA margin improved steadily to <b>18.5%</b> in FY26. For Q1 FY27, total income
was <b>₹160 crore</b> with a net profit of <b>₹18 crore</b>.</p><div>Total Income (FY25)</div>
<div data-financials="[{&quot;year&quot;:&quot;FY25&quot;,&quot;totalIncome&quot;:480,&quot;pat&quot;:52,&quot;ebitdaMargin&quot;:18.0,&quot;debtEquity&quot;:0.3,&quot;netWorth&quot;:300,&quot;roe&quot;:20}]"></div>
<p>Alpha Steel Limited is promoted by A Person. Beta Capital Private Limited is the sole book-running lead manager.
At the upper price band of ₹105, the IPO is priced at a P/E of 18.5x on FY26 diluted EPS and a P/B multiple of 2.8x.</p>
<div>Strengths</div><div>Healthy return ratios with FY26 ROE at 22% and ROCE at 25%</div>
<div>Weaknesses / Risks</div><div>Top ten customers generated 45% of FY26 revenue</div>
<div>Alpha Steel Ltd. Company Details</div><div>Makes steel tubes.</div>
<div>Where Will the IPO Money Go?</div><div>Utilisation of net proceeds</div><div>Capex</div><div>₹300.00</div><div>Cr</div>
<div>Capital expenditure for a new plant</div><div>Other</div><div>₹100</div><div>Cr</div><div>General corporate purposes</div>
<div>Total Fund Requirement</div><div>₹400 Cr</div>
<script>var x = "Overall 1.0x";</script></body></html>"""


def test_list_page_cards_are_read():
    page = "<html>" + list_card("Alpha Steel", "alpha-steel-ipo") + list_card(
        "Beta Foods", "beta-foods-sme-ipo", kind="sme", status="upcoming", sub="-", period="7 Dec - 9 Dec") + "</html>"
    rows = pages.parse_list_page(page, TODAY)
    assert pages.kind_of(page) == "list" and [r["status"] for r in rows] == ["Open", "Upcoming"]
    assert rows[0]["issue_size_crore"] == 600 and rows[0]["lot"] == 140 and rows[0]["subscription_times"] == 5.2
    assert rows[1]["board"] == "SME" and rows[1]["subscription_times"] is None and rows[1]["open_date"] == "2026-12-07"


def test_dates_cross_the_year_end():
    assert pages.day_of("3 Jan", date(2026, 12, 28)) == "2027-01-03"
    assert pages.day_of("28 Dec", date(2027, 1, 2)) == "2026-12-28"
    assert pages.day_of("December 3, 2026", TODAY) == "2026-12-03" and pages.day_of("soon", TODAY) == ""


def test_ipo_page_facts_are_read():
    facts = pages.parse_ipo_page(IPO_PAGE, TODAY)
    assert pages.kind_of(IPO_PAGE) == "ipo" and facts["company"] == "Alpha Steel" and facts["status"] == "Closed"
    assert facts["income_by_year"] == {"FY24": 400, "FY25": 480, "FY26": 600}
    assert facts["pat_by_year"] == {"FY24": 40, "FY25": 52, "FY26": 66}
    assert facts["ebitda_margin_by_year"]["FY26"] == 18.5 and facts["part_year"]["pat"] == 18
    assert facts["ofs_percent"] == 25.0 and facts["qib_times"] == 95.5 and facts["subscription_times"] == 42.1
    assert (facts["pe"], facts["pb"], facts["roe"], facts["roce"]) == (18.5, 2.8, 22, 25)
    assert facts["top10_percent"] == 45 and facts["lead_manager"] == "Beta Capital Private Limited"
    assert facts["uses"][0] == {"use": "Capex", "crore": 300.0, "what": "Capital expenditure for a new plant"}


def test_code_rules_score_a_strong_page_well():
    facts = {**pages.parse_ipo_page(IPO_PAGE, TODAY), "source": "test"}
    made = auto_score.card(facts, TODAY, "today")
    result = sc.rate(made)
    assert made["scores"]["use_of_proceeds"]["score"] == 2 and made["scores"]["qib_demand"]["score"] == 2
    assert made["red_flags"] == [] and result["state"] == "Quick" and result["decision"] == "APPLY"
    assert result["assessed"] >= sc.QUICK_MINIMUM


def test_risk_list_and_loss_raise_flags():
    facts = {"risks": ["History of negative cash flows from operating activities and high working capital needs"],
             "pat_by_year": {"FY25": 5, "FY26": -2}, "top10_percent": 70, "status": "Open", "close_date": "2026-12-09",
             "qib_times": 50, "source": "t"}
    scores, flags = auto_score.score(facts, TODAY)
    assert flags == ["customer_concentration", "loss_latest_year", "negative_operating_cash_flow"]
    assert scores["working_capital_quality"]["score"] == 0 and "qib_demand" not in scores   # bidding not over


def test_quick_rating_needs_enough_points():
    few = {"scores": {"roe": {"score": 2, "note": "x", "source": "s"}}}
    assert sc.rate(few)["state"] == "Not rated"


def write_page(folder, name, text, age_days=0):
    path = folder / name
    path.write_text(text, encoding="utf-8")
    then = time.time() - age_days * 86400
    os.utime(path, (then, then))


def test_refresh_reads_the_inbox_and_fills_an_owners_card(tmp_path):
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    write_page(inbox, "home.html", "<html>" + list_card("Alpha Steel", "alpha-steel-ipo", status="closed")
               + list_card("Old Co", "old-co-ipo", status="listed") + "</html>")
    write_page(inbox, "alpha.html", IPO_PAGE)
    write_page(inbox, "stale.html", "<html>" + list_card("Ancient", "ancient-ipo") + "</html>", age_days=30)
    write_page(inbox, "other.html", "<html>nothing here</html>")
    (tmp_path / "alpha_steel").mkdir()
    (tmp_path / "alpha_steel" / "scorecard.toml").write_text(
        'company = "Alpha Steel"\n[scores.roe]\nscore = 0\nnote = "mine"\nsource = "RHP p.1"\n', encoding="utf-8")
    cfg = {"keep_pages_days": 10, "ipoindex_auto_fetch": False}
    assert refresh_ipos.refresh(tmp_path, cfg, TODAY, say=lambda *_: None) == 0
    data = json.loads((tmp_path / "ratings.json").read_text(encoding="utf-8"))
    assert [r["folder"] for r in data["ipos"]] == ["alpha_steel"]           # listed and stale ones left out
    alpha = data["ipos"][0]
    roe = [m for m in alpha["metrics"] if m["key"] == "roe"][0]
    assert roe["score"] == 0 and roe["note"] == "mine"                       # the owner's score is kept
    assert "code rules for" in alpha["scoredBy"] and alpha["assessed"] > 2 and alpha["pageRisks"]
    assert data["refresh"]["state"] == "done"


def test_empty_inbox_says_what_to_do(tmp_path):
    assert refresh_ipos.refresh(tmp_path, {"keep_pages_days": 10}, TODAY, say=lambda *_: None) == 1
    state = json.loads((tmp_path / "refresh_state.json").read_text(encoding="utf-8"))
    assert state["state"] == "failed" and "Ctrl+S" in state["message"]


def test_nothing_is_fetched_without_recorded_permission(tmp_path):
    called = []
    fetcher = lambda *a, **k: called.append(1)
    for cfg in ({"ipoindex_auto_fetch": False, "ipoindex_permission": "email"},
                {"ipoindex_auto_fetch": True, "ipoindex_permission": " "},
                {"ipoindex_auto_fetch": "yes", "ipoindex_permission": "email"}):
        refresh_ipos.refresh(tmp_path, {**cfg, "keep_pages_days": 10}, TODAY, fetcher=fetcher, say=lambda *_: None)
    assert called == [] and refresh_ipos.fetch_pages(tmp_path, {"ipoindex_auto_fetch": False}) == 0
    assert refresh_ipos.settings()["ipoindex_auto_fetch"] is False


def test_fetching_stays_on_ipoindex(tmp_path):
    home = "<html>" + list_card("Alpha Steel", "alpha-steel-ipo") + "</html>"
    home = home.replace("https://ipoindex.in/ipo/alpha-steel-ipo/", "https://evil.example/ipo/alpha-steel-ipo/")
    asked = []

    class Reply:
        def __init__(self, body):
            self.body = body

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self, most):
            return self.body.encode()

    def opener(request, timeout):
        asked.append(request.full_url)
        return Reply(home)

    cfg = {"ipoindex_auto_fetch": True, "ipoindex_permission": "email of 5 Dec", "seconds_between_pages": 0}
    saved = refresh_ipos.fetch_pages(tmp_path, cfg, opener=opener, wait=lambda s: None, say=lambda *_: None)
    assert asked == ["https://ipoindex.in/"] and saved == 1                 # the outside link was not followed
