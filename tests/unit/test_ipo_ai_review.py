"""
test_ipo_ai_review.py

WHAT IT DOES : Checks the Gemini part of the IPO panel with a pretend Gemini (no network): a score counts only when
               its quote is really in the document, code-rule scores win, the owner's card is left alone, a refused
               Google Search is reported plainly, and the listing-day record reads NSE's daily file correctly.
WHY NEEDED   : An AI answer is untrusted; these rules are what make its scores safe to show (plan section 11).
CHANGE IT    : when ipo_analysis/ipo_ai_review.py or ipo_track_record.py change their rules.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (3 Dec 2026).
"""
import csv
import io
import json
import sys
import zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ipo_analysis"))
sys.path.insert(0, str(ROOT / "src"))

import ipo_ai_review as ai                                                   # noqa: E402
import ipo_scorecard as sc                                                   # noqa: E402
import ipo_track_record as track                                             # noqa: E402
from abhi_trader.ai import gemini_gateway as gemini                          # noqa: E402

INDIA = timezone(timedelta(hours=5, minutes=30))
NOW = datetime(2026, 12, 3, 12, 0, tzinfo=INDIA)
DOCUMENT = ("Our promoters have over 25 years of experience in the rubber industry. " * 3
            + "There are no outstanding criminal proceedings against our Company or our Promoters. "
            + "Our net cash flow from operating activities was negative in Fiscal 2025 and Fiscal 2024. " + "x " * 1200)


class PretendGemini:
    def __init__(self, answers):
        self.answers, self.prompts, self.searched = list(answers), [], None

    def __call__(self, prompt, urls=()):
        self.prompts.append(prompt)
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer if isinstance(answer, str) else json.dumps(answer)


def folder_with_document(base: Path, name="matangi_rubber") -> Path:
    folder = base / name
    folder.mkdir(parents=True)
    (folder / "sebi_abridged_prospectus.pdf").write_bytes(b"%PDF pretend")
    (folder / "sebi_source.json").write_text(json.dumps({"pdf": "https://www.sebi.gov.in/x.pdf"}), encoding="utf-8")
    return folder


REVIEW = {"summary": "Makes rubber parts.",
          "scores": {"promoter_track_record": {"score": 2, "note": "25 years in rubber",
                                               "quote": "Our promoters have over 25 years of experience in the rubber industry"},
                     "litigation_compliance": {"score": 2, "note": "none",
                                               "quote": "There are no outstanding criminal proceedings against our Company"},
                     "related_party_transactions": {"score": 2, "note": "invented",
                                                    "quote": "related party dealings are tiny and fully at arm's length"},
                     "revenue_growth": {"score": 3, "note": "grew", "quote": "Our promoters have over 25 years of experience"},
                     "roe": {"score": 9, "note": "too big", "quote": "Our promoters have over 25 years of experience"},
                     "qib_demand": {"score": 2, "note": "not from a document", "quote": "Our promoters have over 25 years"}},
          "red_flags": [{"flag": "negative_operating_cash_flow",
                         "quote": "Our net cash flow from operating activities was negative in Fiscal 2025"},
                        {"flag": "wilful_defaulter", "quote": "the promoter is a wilful defaulter"}]}


def test_only_scores_whose_quote_is_in_the_document_are_kept():
    kept = ai.clean_review(REVIEW, ai.plain(DOCUMENT))
    assert set(kept["scores"]) == {"promoter_track_record", "litigation_compliance", "revenue_growth"}
    assert [f["flag"] for f in kept["red_flags"]] == ["negative_operating_cash_flow"]
    assert any("related_party_transactions" in d for d in kept["dropped"])
    assert any("roe" in d and "outside" in d for d in kept["dropped"])
    assert any("wilful_defaulter" in d for d in kept["dropped"])


def test_quotes_survive_pdf_line_breaks_but_short_quotes_prove_nothing():
    text = ai.plain("Our promoters have over\n25 years of experience")
    assert ai.quote_found("our promoters have over 25 years of experience", text)
    assert not ai.quote_found("our promoters", text)
    assert not ai.quote_found(None, text)


def run(base, gemini_answers, monkeypatch, cfg=None, auto=None):
    monkeypatch.setattr(ai, "pdf_text", lambda body: DOCUMENT)
    pretend = PretendGemini(gemini_answers)
    askers = lambda cfg, today, base: (pretend, pretend, "pretend-model")
    if auto is not None:
        (base / "matangi_rubber" / "auto_scorecard.json").write_text(json.dumps(auto), encoding="utf-8")
    live = {"matangi_rubber": {"company": "Matangi Rubber", "board": "Mainboard", "status": "Open",
                               "price_band": "Rs 163 - Rs 172"}}
    report = ai.run_cards(live, base, cfg or {}, now=NOW, askers=askers, say=lambda *_: None)
    return pretend, report


def test_code_rule_scores_win_and_the_card_is_rated(tmp_path, monkeypatch):
    folder = folder_with_document(tmp_path)
    auto = {"scores": {"revenue_growth": {"score": 1, "note": "code", "source": "SEBI"}}}
    _, report = run(tmp_path, [REVIEW, gemini.AiError("Gemini refused the request (429) quota")], monkeypatch,
                    auto=auto)
    card = json.loads((folder / "ai_scorecard.json").read_text(encoding="utf-8"))
    assert "revenue_growth" not in card["scores"]                    # the code scored it from the figures
    assert card["scores"]["promoter_track_record"]["source"].startswith("SEBI abridged prospectus")
    assert card["red_flags"] == ["negative_operating_cash_flow"]
    assert "Google Search is not switched on" in report
    rated = sc.rate(card)
    assert rated["metrics"][[m["key"] for m in rated["metrics"]].index("promoter_track_record")]["score"] == 2


def test_a_document_is_read_once_and_the_owner_card_is_never_touched(tmp_path, monkeypatch):
    folder = folder_with_document(tmp_path)
    pretend, _ = run(tmp_path, [REVIEW, gemini.AiError("Gemini refused the request (429)")], monkeypatch)
    pretend2, _ = run(tmp_path, [], monkeypatch, cfg={"ai_live_check": False})
    assert len(pretend.prompts) == 2 and pretend2.prompts == []
    (folder / "scorecard.toml").write_text("company = 'Matangi Rubber'\n", encoding="utf-8")
    (folder / "ai_scorecard.json").unlink()
    pretend3, _ = run(tmp_path, [], monkeypatch)
    assert pretend3.prompts == [] and not (folder / "ai_scorecard.json").exists()


def test_live_check_keeps_only_authorised_sources_google_read():
    pretend = PretendGemini([{"overall": 47.1, "qib": 80.2, "nii": 60, "retail": 20, "as_of": "3 Dec 5 PM",
                              "subscription_source": "https://www.nseindia.com/ipo/x",
                              "anchors": "SBI MF, HDFC MF", "anchor_quality": 1,
                              "anchor_source": "https://someblog.example/anchors"}])
    pretend.searched = ["nseindia.com", "someblog.example"]
    out = ai.live_check("Matangi Rubber", "Mainboard", "2026-12-03", pretend, "now")
    assert out["subscription"]["qib"] == 80.2 and out["subscription"]["source"].startswith("https://www.nseindia.com")
    assert "anchors" not in out                                      # a blog is not an authorised source


def test_an_explanation_that_contradicts_the_decision_is_refused():
    rating = {"company": "X", "rating": "Average", "decision": "AVOID", "state": "Quick", "total": 19,
              "assessed": 31, "redFlags": []}
    try:
        ai.explain(rating, PretendGemini(["The verdict is APPLY because it is great."]), "now")
        assert False, "should refuse"
    except ai.ReviewError:
        pass
    made = ai.explain(rating, PretendGemini(["AVOID: few points are known and cash flow is weak."]), "now")
    assert made["key"] == ai.explain_key(rating)


def bhav_zip(path: Path, rows):
    out = io.StringIO()
    names = ["TckrSymb", "SctySrs", "FinInstrmNm", "OpnPric", "ClsPric", "HghPric", "LwPric"]
    w = csv.DictWriter(out, fieldnames=names)
    w.writeheader()
    for r in rows:
        w.writerow(dict(zip(names, r)))
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(path.name.replace(".zip", ""), out.getvalue())


def test_track_record_freezes_the_verdict_and_reads_the_listing_day(tmp_path):
    raw = tmp_path / "nse"
    raw.mkdir()
    bhav_zip(raw / "20261208_bhav.csv.zip", [("MATANGI", "EQ", "MATANGI RUBBER LIMITED", 200, 189.2, 210, 180),
                                            ("OTHER", "EQ", "OTHER RUBBER LIMITED", 10, 11, 12, 9)])
    closed = {"folder": "matangi_rubber", "company": "Matangi Rubber", "board": "Mainboard", "status": "Closed",
              "inLiveList": True, "priceBand": "Rs 163 - Rs 172", "listingDate": "2026-12-08", "rating": "Average",
              "decision": "AVOID", "state": "Quick", "total": 19, "assessed": 31, "scoredBy": "Code rules"}
    first = track.update([closed], tmp_path, date(2026, 12, 4), raw)
    assert "listing" not in first["ipos"]["matangi_rubber"]          # before the listing day: nothing yet
    assert first["ipos"]["matangi_rubber"]["issuePrice"] == 172
    done = track.update([], tmp_path, date(2026, 12, 8), raw)["ipos"]["matangi_rubber"]
    assert done["listing"]["open"] == 200 and done["listing"]["closeGainPercent"] == 10.0
    assert done["decision"] == "AVOID"
    later = track.update([{**closed, "decision": "APPLY"}], tmp_path, date(2026, 12, 9), raw)
    assert later["ipos"]["matangi_rubber"]["decision"] == "AVOID"     # frozen once listed
    assert later["summary"]["AVOID"]["count"] == 1
    assert sc.load_all(tmp_path)["trackRecord"]["ipos"][0]["listing"]["symbol"] == "MATANGI"


def test_issue_price_is_the_top_of_the_band():
    assert track.issue_price("Rs 163 - Rs 172") == 172
    assert track.issue_price("Rs 1,050") == 1050
    assert track.issue_price("") is None


def test_a_red_flag_quote_must_say_the_flag():
    doc = ai.plain("In the past our Company had negative cash flows from investing activities as well as financing "
                   "activities; further, we may experience negative cash flows in the future.")
    raw = {"red_flags": [{"flag": "negative_operating_cash_flow",
                          "quote": "In the past our Company had negative cash flows from investing activities"}]}
    kept = ai.clean_review(raw, doc)
    assert kept["red_flags"] == [] and "does not say 'operating'" in kept["dropped"][0]


def test_code_rule_flags_only_negative_operating_cash_flow():
    import auto_score
    investing = {"risks": ["Negative cash flows : In the past our Company had negative cash flows from investing "
                           "activities as well as financing activities"]}
    operating = {"risks": ["We had negative cash flows from operating activities in Fiscal 2025."]}
    assert "negative_operating_cash_flow" not in auto_score.score(investing, date(2026, 12, 3))[1]
    assert "negative_operating_cash_flow" in auto_score.score(operating, date(2026, 12, 3))[1]


def test_a_document_gemini_keeps_failing_on_is_tried_twice_a_day_only(tmp_path, monkeypatch):
    folder_with_document(tmp_path)
    busy = lambda: gemini.AiError("Gemini refused the request (503) busy")
    cfg = {"ai_live_check": False}
    first, _ = run(tmp_path, [busy()], monkeypatch, cfg=cfg)
    second, _ = run(tmp_path, [busy()], monkeypatch, cfg=cfg)
    third, report = run(tmp_path, [], monkeypatch, cfg=cfg)
    assert len(first.prompts) == len(second.prompts) == 1 and third.prompts == []
    assert "next try tomorrow" in report


def test_only_one_refresh_runs_at_a_time(tmp_path):
    import os
    import time
    import refresh_ipos
    assert refresh_ipos.take_lock(tmp_path)
    assert not refresh_ipos.take_lock(tmp_path)                  # a second refresh is skipped
    refresh_ipos.drop_lock(tmp_path)
    assert refresh_ipos.take_lock(tmp_path)
    old = time.time() - 3600                                     # a lock left by a refresh that died is taken over
    os.utime(tmp_path / refresh_ipos.LOCK_NAME, (old, old))
    assert refresh_ipos.take_lock(tmp_path)
    said = []
    assert refresh_ipos.refresh(tmp_path, cfg={}, say=said.append) == 0 and "already running" in said[0]
