"""Checks the owner's money plan: it must add up, warn about risks, keep a log, move money safely and say no when unclear.
Uses made-up figures and a temporary folder."""
import json
from copy import deepcopy
from decimal import Decimal

import pytest

from abhi_trader.risk.capital_plan import CapitalError, CapitalPlans, check, empty_plan, load_settings, resolve


def rupees(n):
    return {"mode": "rupees", "value": n}


def plan(total=300000, reserve=rupees(30000), **amounts):
    p = empty_plan()
    p["total"], p["reserve"] = total, reserve
    for bucket in p["buckets"]:
        if bucket["id"] in amounts:
            bucket["on"], bucket["amount"] = True, amounts[bucket["id"]]
    return p


def keep(p, *codes):
    p["acknowledged"] = {code: "owner chose this" for code in codes}
    return p


@pytest.fixture
def plans(tmp_path):
    return CapitalPlans(tmp_path / "capital")


def test_a_first_plan_proposes_nothing():
    p = empty_plan()
    assert p["total"] == 0 and [b["on"] for b in p["buckets"]] == [False] * 5
    assert [b["id"] for b in p["buckets"]] == ["longterm", "fno", "intraday", "shortterm", "ipo"]
    report = check(p)
    assert report["blocks"] == [] and report["warnings"] == []


def test_percent_and_rupees_both_work_and_add_up():
    p = plan(total=200000, reserve={"mode": "percent", "value": 10}, longterm=rupees(100000), fno={"mode": "percent", "value": 30})
    figures = resolve(p)
    assert figures["reserve"] == Decimal("20000.00") and figures["allocated"] == Decimal("160000.00")
    assert figures["unallocated"] == Decimal("20000.00")


def test_more_than_the_total_is_blocked_with_the_exact_amount():
    report = check(plan(total=100000, reserve=rupees(10000), longterm=rupees(95000)))
    assert len(report["blocks"]) == 1 and "5,000.00 more than the total" in report["blocks"][0]


@pytest.mark.parametrize("bad", [-1, "abc", "", None, True, "1e400", 10 ** 12])
def test_a_bad_amount_is_blocked(bad):
    assert check(plan(longterm=rupees(bad)))["blocks"]


def test_a_percentage_over_100_is_blocked():
    assert "over 100" in check(plan(longterm={"mode": "percent", "value": 120}))["blocks"][0]


def test_off_buckets_are_not_counted():
    p = plan(longterm=rupees(1000))
    p["buckets"][1]["amount"] = rupees(9999999)          # F&O is off
    assert check(p)["blocks"] == []


def test_real_mode_cannot_be_chosen_while_no_orders_exist():
    p = plan(longterm=rupees(100000))
    p["buckets"][0]["mode"] = "REAL"
    assert "REAL cannot be chosen" in check(p)["blocks"][0]
    assert check(p, real_allowed=("longterm",))["blocks"] == []


def test_duplicate_ids_names_and_profit_targets_are_blocked():
    p = plan(longterm=rupees(1000))
    p["buckets"][1]["id"] = "longterm"
    assert check(p)["blocks"]
    p = plan(longterm=rupees(1000))
    p["buckets"][0]["profit"] = "bucket:nowhere"
    assert "does not exist" in check(p)["blocks"][0]
    p["buckets"][0]["profit"] = "bucket:longterm"
    assert check(p)["blocks"]
    p = plan(longterm=rupees(1000))
    p["buckets"][0]["name"] = ""
    assert check(p)["blocks"]


def test_warnings_name_each_risk():
    p = plan(total=300000, longterm=rupees(100000), fno=rupees(100000), intraday=rupees(10000))
    p["borrowed"] = True
    p["buckets"][1]["month_loss"] = rupees(20000)
    codes = {w["code"] for w in check(p)["warnings"]}
    assert {"leverage", "no_rule:longterm", "no_rule:intraday", "below_tested:fno", "trade_over_limit:fno"} <= codes
    assert "below_tested:longterm" not in codes                      # exactly the tested Rs 1,00,000


def test_a_bucket_over_the_share_limit_warns():
    codes = {w["code"] for w in check(plan(total=200000, reserve=rupees(0), longterm=rupees(150000)))["warnings"]}
    assert "concentration:longterm" in codes


def test_a_warning_can_be_kept_only_with_a_reason(plans):
    p = plan(longterm=rupees(100000), intraday=rupees(5000))
    with pytest.raises(CapitalError) as error:
        plans.save("Normal", json.dumps(p), "first plan")
    assert "type a reason" in str(error.value) and not plans.file.exists()
    keep(p, "no_rule:longterm", "no_rule:intraday")
    state = plans.save("Normal", json.dumps(p), "first plan")
    assert state["active"] == "Normal" and state["plan"]["acknowledged"]["no_rule:intraday"] == "owner chose this"


def test_a_block_is_never_saved(plans):
    with pytest.raises(CapitalError):
        plans.save("Normal", json.dumps(plan(total=1000, longterm=rupees(5000))), "x")
    assert not plans.file.exists()


def test_plan_names_and_unreadable_text_are_refused(plans):
    for name in ("", "a/b", "x" * 31, "<b>"):
        with pytest.raises(CapitalError):
            plans.save(name, json.dumps(plan()), "x")
    for text in ("not json", "[]", "5", "{" * 5000):
        with pytest.raises(CapitalError):
            plans.save("Normal", text, "x")


def saved(plans, **kw):
    p = keep(plan(total=400000, reserve=rupees(40000), longterm=rupees(150000), fno=rupees(150000), **kw),
             "no_rule:longterm", "no_rule:fno", "concentration:longterm", "concentration:fno")
    plans.save("Normal", json.dumps(p), "start")
    return p


def test_the_change_log_says_what_changed_and_why(plans):
    p = saved(plans)
    p2 = deepcopy(p)
    p2["buckets"][0]["amount"] = rupees(160000)
    plans.save("Normal", json.dumps(p2), "more long term")
    log = plans.log()
    assert log[0]["reason"] == "more long term" and "longterm.amount.value: 150000 -> 160000" in log[0]["what_changed"]
    assert log[1]["reason"] == "start" and len(log) == 2


def test_several_plans_switch_and_delete(plans):
    p = saved(plans)
    plans.save("Careful", json.dumps(p), "second")
    assert plans.state()["active"] == "Careful" and plans.state()["names"] == ["Careful", "Normal"]
    assert plans.switch("Normal", "back")["active"] == "Normal"
    with pytest.raises(CapitalError):
        plans.delete("Normal", "x")                                   # the active one stays
    assert plans.delete("Careful", "not needed")["names"] == ["Normal"]
    with pytest.raises(CapitalError):
        plans.switch("Nope", "x")


def test_moving_money_keeps_the_total_and_logs_it(plans):
    saved(plans)
    state = plans.move("fno", "reserve", "10000", "less F&O")
    figures = state["figures"]
    assert figures["buckets"]["fno"]["amount"] == "140000.00" and figures["reserve"] == "50000.00"
    assert Decimal(figures["allocated"]) + Decimal(figures["reserve"]) + Decimal(figures["unallocated"]) == Decimal(figures["total"])
    assert "moved Rs 10,000.00 fno -> reserve" in plans.log()[0]["reason"]


def test_moving_money_refuses_the_impossible(plans):
    saved(plans)
    for args in (("fno", "fno", "5", "x"), ("fno", "longterm", "0", "x"), ("fno", "longterm", "-5", "x"),
                 ("fno", "longterm", "999999999", "x"), ("fno", "longterm", "5", ""), ("fno", "ipo", "5", "x"),
                 ("fno", "nowhere", "5", "x"), ("fno", "longterm", "abc", "x")):
        with pytest.raises(CapitalError):
            plans.move(*args)
    assert plans.state()["figures"]["buckets"]["fno"]["amount"] == "150000.00"


def test_money_in_open_positions_cannot_be_moved(tmp_path):
    held = CapitalPlans(tmp_path / "c", used=lambda: {"fno": 120000})
    saved(held)
    with pytest.raises(CapitalError) as error:
        held.move("fno", "reserve", "40000", "x")
    assert "30,000.00 can move" in str(error.value)
    assert held.move("fno", "reserve", "30000", "x")["figures"]["buckets"]["fno"]["amount"] == "120000.00"


def test_the_gate_says_no_when_unclear(plans, tmp_path):
    assert plans.allows_new_entry("fno")[0] is False                  # no plan saved
    saved(plans)
    assert plans.allows_new_entry("fno") == (True, "")
    assert plans.allows_new_entry("intraday")[0] is False             # off
    assert plans.allows_new_entry("nowhere")[0] is False
    plans.file.write_text("{ broken", encoding="utf-8")
    assert plans.allows_new_entry("fno")[0] is False                  # unreadable
    plans.file.write_text(json.dumps({"active": "x", "plans": {}}), encoding="utf-8")
    assert plans.allows_new_entry("fno")[0] is False                  # wrong shape


def test_the_gate_keeps_an_entry_inside_its_bucket(plans):
    p = saved(plans)
    p["buckets"][1]["max_trade"] = rupees(40000)
    plans.save("Normal", json.dumps(p), "limit")
    assert plans.allows_new_entry("fno", 40000, used=0) == (True, "")
    assert "at most Rs 40,000.00" in plans.allows_new_entry("fno", 50000, used=0)[1]
    assert "Only Rs 10,000.00 is free" in plans.allows_new_entry("fno", 20000, used=140000)[1]
    assert plans.allows_new_entry("fno", "abc")[0] is False


def test_a_plan_that_no_longer_passes_blocks_entries(plans):
    p = saved(plans)
    p["total"] = 100                                                  # edited by hand in the file: no longer adds up
    plans.file.write_text(json.dumps({"version": 1, "active": "Normal", "plans": {"Normal": p}}), encoding="utf-8")
    assert plans.allows_new_entry("fno")[0] is False
    assert plans.state()["blocks"]


def test_the_settings_file_lists_the_five_segments():
    assert [s["id"] for s in load_settings()["segment"]] == ["longterm", "fno", "intraday", "shortterm", "ipo"]


def test_a_preview_judges_without_saving(plans):
    good = plans.preview(json.dumps(keep(plan(longterm=rupees(100000)), "no_rule:longterm", "concentration:longterm")))
    assert good["blocks"] == [] and good["figures"]["allocated"] == "100000.00"
    bad = plans.preview(json.dumps(plan(total=10, longterm=rupees(100000))))
    assert "more than the total" in bad["blocks"][0] and bad["figures"]["unallocated"].startswith("-")
    assert plans.preview("not json")["blocks"] == ["The plan could not be read."]
    assert plans.preview("[]")["figures"] is None
    assert not plans.file.exists()
