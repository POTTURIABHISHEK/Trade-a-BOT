"""Checks the 100-point IPO scorecard with made-up scores. No website is contacted."""
import json
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ipo_analysis"))
import ipo_scorecard as sc                                                  # noqa: E402


def card(fraction=1.0, skip=(), flags=(), source="RHP p.1"):
    """Every metric scored at the same share of its most points, except the skipped ones."""
    return {"company": "Made Up Ltd", "red_flags": list(flags),
            "scores": {k: {"score": round(most * fraction), "note": "x", "source": source}
                       for k, (_g, _l, most) in sc.METRICS.items() if k not in skip}}


def test_the_framework_adds_up_to_100_in_ten_groups():
    assert len(sc.GROUPS) == 10 and sum(m for _g, _l, m in sc.METRICS.values()) == 100


def test_rating_limits_and_decision():
    assert [sc.rating_of_total(t) for t in (100, 80, 79, 70, 60, 59, 45, 44, 0)] == [
        "Excellent", "Excellent", "Very Good", "Very Good", "Good", "Average", "Average", "Worst", "Worst"]
    full = sc.rate(card())
    assert (full["total"], full["state"], full["rating"], full["decision"]) == (100, "Final", "Excellent", "APPLY")
    assert sc.rate(card(0))["decision"] == "AVOID"


def test_red_flags():
    assert sc.rate(card(flags=["auditor_qualified"]))["rating"] == "Worst"
    two_major = sc.rate(card(flags=["customer_concentration", "heavy_ofs"]))
    assert two_major["rating"] == "Good" and two_major["decision"] == "APPLY"
    three = sc.rate(card(flags=["customer_concentration", "heavy_ofs", "promoter_pledge"]))
    assert three["rating"] == "Average" and three["decision"] == "AVOID"
    odd = sc.rate(card(flags=["made_up_flag"]))
    assert odd["unknownRedFlags"] == ["made_up_flag"] and odd["rating"] == "Excellent"
    assert any("RED FLAG" in c for c in two_major["cons"])


def test_weak_fundamentals_cap_the_rating_at_average():
    c = card()
    for key, (group, _l, _m) in sc.METRICS.items():
        if group in ("Financial performance", "Profitability and cash flow"):
            c["scores"][key]["score"] = 0
    result = sc.rate(c)
    assert result["total"] == 70 and result["rating"] == "Average" and result["decision"] == "AVOID"


def test_a_score_without_source_or_out_of_range_is_unassessed():
    c = card()
    c["scores"]["roe"]["source"] = " "
    c["scores"]["roce"]["score"] = 5                  # most is 2
    c["scores"]["pat_growth"]["score"] = True         # not a number
    result = sc.rate(c)
    assert result["assessed"] == 100 - 2 - 2 - 3


def test_missing_points_give_a_range_and_never_a_guess():
    gaps = [k for k, (g, _l, _m) in sc.METRICS.items() if g in ("Valuation", "Management and governance")]
    unsure = sc.rate(card(0.67, skip=gaps))           # scored part is middling; 25 points missing
    pct = 100 * unsure["total"] / unsure["assessed"]  # undecided by the range, so a quick rating on the scored share
    assert unsure["state"] == "Quick" and unsure["rating"] == sc.rating_of_total(pct)
    assert unsure["decision"] == ("APPLY" if unsure["rating"] in sc.APPLY_RATINGS else "AVOID")
    few = [k for k in sc.METRICS if k not in ("roe", "roce", "revenue_growth")]
    assert sc.rate(card(0.67, skip=few))["state"] == "Not rated"       # under 30 points: no quick rating
    hopeless = sc.rate(card(0, skip=gaps))
    assert (hopeless["state"], hopeless["decision"], hopeless["bestCaseRating"]) == ("Provisional", "AVOID", "Worst")
    strong = sc.rate(card(1, skip=gaps))
    assert (strong["state"], strong["decision"], strong["worstCaseRating"]) == ("Provisional", "APPLY", "Very Good")


def test_blank_card_reads_back_as_all_unassessed():
    blank = tomllib.loads(sc.blank_card("Made Up Ltd"))
    result = sc.rate(blank)
    assert result["assessed"] == 0 and result["state"] == "Not rated"
    assert set(blank["scores"]) == set(sc.METRICS)


def test_build_writes_every_card_and_reports_a_broken_one(tmp_path):
    (tmp_path / "good").mkdir()
    (tmp_path / "good" / "scorecard.toml").write_text(sc.blank_card("Good Ltd"), encoding="utf-8")
    (tmp_path / "broken").mkdir()
    (tmp_path / "broken" / "scorecard.toml").write_text("score = = 3", encoding="utf-8")
    target = sc.build(tmp_path, say=lambda *_: None)
    data = json.loads(target.read_text(encoding="utf-8"))
    assert [r["folder"] for r in data["ipos"]] == ["good"] and "broken" in data["problems"][0]
