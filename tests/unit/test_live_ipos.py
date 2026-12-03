"""Checks the live IPO refresh with a pretend Gemini. Google is never contacted."""
import io
import json
import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ipo_analysis"))
import ipo_scorecard as sc                                                  # noqa: E402
import live_ipos as live                                                    # noqa: E402

NOW = datetime(2026, 12, 2, 10, 0, tzinfo=live.INDIA)
CFG = {"model": "test-model", "include_sme": True, "days_ahead": 14, "refresh_hours": 6, "rescore_open_hours": 12,
       "most_scored_per_refresh": 8, "stop_at_requests_per_day": 40}

LIST = {"ipos": [
    {"company": "Alpha Tech Ltd", "board": "Mainboard", "status": "Open", "open_date": "2026-12-01",
     "close_date": "2026-12-03", "price_band": "Rs 100 to 105", "lot": 140, "issue_size_crore": 500,
     "subscription": "3.1x overall", "sources": ["https://www.bseindia.com/x"]},
    {"company": "Beta Foods (India) Limited", "board": "SME", "status": "upcoming", "open_date": "2026-12-08"},
    {"company": "", "status": "Open"},                                   # no name: dropped
    {"company": "Gamma", "status": "Withdrawn"},                         # unknown status: dropped
    "not a dict"]}


def strong_card(flags=()):
    return {"summary": "Good company.", "red_flags": list(flags),
            "scores": {k: {"score": most, "note": "n", "source": "https://www.sebi.gov.in/rhp.pdf p.9"} for k, (_g, _l, most) in sc.METRICS.items()}}


class Pretend:
    def __init__(self, card=None, list_reply=None):
        self.prompts, self.card, self.list_reply = [], card or strong_card(), list_reply or LIST

    def __call__(self, prompt):
        self.prompts.append(prompt)
        if "List every Indian IPO" in prompt:
            return "Here you go:\n" + json.dumps(self.list_reply)
        return json.dumps(self.card)


def test_folder_names_match_hand_made_folders():
    assert live.key_of("Monomark Engineering (India) Ltd") == "monomark_engineering"
    assert live.key_of("Beta Foods (India) Limited") == "beta_foods"
    assert live.key_of("../../evil!") == "evil"


def test_refresh_lists_scores_and_rates(tmp_path):
    ask = Pretend()
    assert live.refresh(tmp_path, ask, CFG, NOW, say=lambda *_: None) == 0
    data = json.loads((tmp_path / "ratings.json").read_text(encoding="utf-8"))
    by = {r["folder"]: r for r in data["ipos"]}
    assert set(by) == {"alpha_tech", "beta_foods"}
    alpha = by["alpha_tech"]
    assert (alpha["status"], alpha["rating"], alpha["decision"]) == ("Open", "Excellent", "APPLY")
    assert alpha["scoredBy"].startswith("Gemini draft") and alpha["subscription"] == "3.1x overall"
    assert by["beta_foods"]["status"] == "Upcoming" and data["ipos"][0]["folder"] == "alpha_tech"
    assert data["refresh"]["state"] == "done" and len(ask.prompts) == 3


def test_bad_scores_from_gemini_count_as_not_scored(tmp_path):
    card = strong_card(flags=["auditor_qualified", "invented_flag"])
    card["scores"]["roe"] = {"score": 99, "note": "x", "source": "y"}          # above the most
    card["scores"]["roce"] = {"score": 2, "note": "x", "source": ""}          # no source
    live.refresh(tmp_path, Pretend(card), CFG, NOW, say=lambda *_: None)
    alpha = sc.load_all(tmp_path)["ipos"][0]
    assert alpha["assessed"] == 96 and alpha["rating"] == "Worst" and alpha["unknownRedFlags"] == ["invented_flag"]


def test_owners_card_wins_and_costs_nothing(tmp_path):
    (tmp_path / "alpha_tech").mkdir()
    (tmp_path / "alpha_tech" / "scorecard.toml").write_text('company = "Alpha Tech Ltd"\nstatus = "Open"',
                                                            encoding="utf-8")
    ask = Pretend()
    live.refresh(tmp_path, ask, CFG, NOW, say=lambda *_: None)
    assert len(ask.prompts) == 2                                     # list + Beta only
    alpha = [r for r in sc.load_all(tmp_path)["ipos"] if r["folder"] == "alpha_tech"][0]
    assert alpha["scoredBy"] == "Owner (with Claude)" and alpha["state"] == "Not rated"


def test_a_recent_draft_is_not_redone_but_a_stale_open_one_is(tmp_path):
    live.refresh(tmp_path, Pretend(), CFG, NOW, say=lambda *_: None)
    again = Pretend()
    live.refresh(tmp_path, again, CFG, NOW.replace(hour=12), say=lambda *_: None)
    assert len(again.prompts) == 1
    later = Pretend()
    live.refresh(tmp_path, later, CFG, NOW.replace(hour=23), say=lambda *_: None)
    assert len(later.prompts) == 2                                   # only the open IPO is redone


def test_daily_request_limit_stops_the_refresh(tmp_path):
    cfg = {**CFG, "stop_at_requests_per_day": 2}
    assert live.refresh(tmp_path, Pretend(), cfg, NOW, say=lambda *_: None) == 1
    state = json.loads((tmp_path / "refresh_state.json").read_text(encoding="utf-8"))
    assert state["state"] == "failed" and "requests already made today" in state["message"]


def test_a_reply_not_in_the_format_fails_safely(tmp_path):
    assert live.refresh(tmp_path, lambda prompt: "Sorry, I cannot help.", CFG, NOW, say=lambda *_: None) == 1
    assert json.loads((tmp_path / "ratings.json").read_text(encoding="utf-8"))["refresh"]["state"] == "failed"


def test_unauthorised_or_unsearched_sources_do_not_score(tmp_path):
    card = strong_card()
    card["scores"]["roe"] = {"score": 5, "note": "x", "source": "https://randomblog.example.com/gmp"}
    card["scores"]["roce"] = {"score": 2, "note": "x", "source": "https://www.chittorgarh.com/ipo/x"}
    live.refresh(tmp_path, Pretend(card), CFG, NOW, say=lambda *_: None)
    saved = json.loads((tmp_path / "alpha_tech" / "ai_scorecard.json").read_text(encoding="utf-8"))
    assert saved["scores"]["roe"]["source"] == "" and "not an authorised site" in saved["scores"]["roe"]["note"]
    other_metric = next(k for k in sc.METRICS if k not in ("roe", "roce"))
    assert saved["scores"]["roce"]["source"] == "" and saved["scores"][other_metric]["source"].startswith("https://")
    searched = Pretend(card)
    searched.searched = ["bseindia.com"]                    # Google read only BSE: a SEBI address was not read
    other = tmp_path / "second"
    live.refresh(other, searched, CFG, NOW, say=lambda *_: None)
    again = json.loads((other / "alpha_tech" / "ai_scorecard.json").read_text(encoding="utf-8"))
    assert all(v["source"] == "" for v in again["scores"].values())


def test_settings_refuse_a_key(tmp_path):
    path = tmp_path / "ipo_live.toml"
    path.write_text('model = "x"\napi_key = "sk"', encoding="utf-8")
    with pytest.raises(live.LiveError):
        live.settings(path)
    assert live.settings(live.SETTINGS)["model"]


def test_missing_key_says_what_to_do(tmp_path, monkeypatch):
    monkeypatch.setattr(live, "read_key", lambda *a: None)
    assert live.refresh(tmp_path, None, CFG, NOW, say=lambda *_: None) == 1
    assert "GEMINI_API_KEY" in json.loads((tmp_path / "refresh_state.json").read_text(encoding="utf-8"))["message"]
