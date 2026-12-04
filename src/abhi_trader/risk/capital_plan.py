"""
capital_plan.py

WHAT IT DOES : Holds the owner's own money plan: how much of the total each bucket (F&O, intraday, long term, short
               term, IPO, or any he adds) may use, and each bucket's trade and loss limits. Checks that it adds up
               (blocks), lists risks (warnings the owner may keep with a reason), saves named plans with a change
               log, moves money between buckets, and answers "may this bucket take a new entry?".
WHY NEEDED   : The owner decides every number (docs/CAPITAL_ALLOCATION_PLAN.md); the tool proposes none. The same
               rupee must never be counted in two buckets.
CHANGE IT    : the checks here; the starting buckets and warning facts in config/capital_allocation.toml.
BUILD STAGE  : 6 (Risk, orders and protection)
STATUS       : PARTLY BUILT (4 Dec 2026): the plan, checks, log, moves and the gate answer are built and tested; the
               gate is NOT yet called by the paper systems (that changes paper-trading code: needs the owner's OK) and
               used money is not yet read from them. REAL mode cannot be chosen: no order code exists.

Money is exact (Decimal). A missing, unreadable or inconsistent plan answers "no new entry".
"""
import csv
import json
import os
import re
import tomllib
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

from ..shared.clock import Clock

CONFIG = Path(__file__).resolve().parents[3] / "config" / "capital_allocation.toml"
MOST_BUCKETS, MOST_PLANS = 20, 20
MOST_MONEY = Decimal("10000000000")                      # Rs 1,000 crore: a typing slip, not a real amount
ID = re.compile(r"[a-z0-9_]{1,20}")
PLAN_NAME = re.compile(r"[A-Za-z0-9 _-]{1,30}")
MODES, PROFIT_FATES = ("PAPER", "REAL"), ("stay", "reserve")
LIMITS = ("max_trade", "day_loss", "month_loss")          # each: None, or {"mode": rupees|percent, "value": n} of the bucket
CENT = Decimal("0.01")


class CapitalError(Exception):
    """Words safe to show the owner. `problems` lists each blocking reason."""

    def __init__(self, message: str, problems: list | None = None):
        super().__init__(message)
        self.problems = problems or [message]


def load_settings(path: Path = CONFIG) -> dict:
    return tomllib.loads(Path(path).read_text(encoding="utf-8"))


def money(value, what: str) -> Decimal:
    """Exact rupees from what the owner typed; refuses anything that is not a plain, non-negative, sane number."""
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{what}: type an amount")
    try:
        number = Decimal(str(value).replace(",", "").strip())
    except InvalidOperation:
        raise ValueError(f"{what}: '{value}' is not a number") from None
    if not number.is_finite() or number < 0:
        raise ValueError(f"{what}: must be a number of zero or more")
    if number > MOST_MONEY:
        raise ValueError(f"{what}: that is too large to be right")
    return number.quantize(CENT, ROUND_HALF_UP)


def amount_rupees(spec, base: Decimal, what: str) -> Decimal:
    """{"mode": "rupees"|"percent", "value": n}: percent is of `base` (the total, or the bucket)."""
    if not isinstance(spec, dict) or spec.get("mode") not in ("rupees", "percent"):
        raise ValueError(f"{what}: choose rupees or percent")
    number = money(spec.get("value"), what)
    if spec["mode"] == "percent":
        if number > 100:
            raise ValueError(f"{what}: a percentage cannot be over 100")
        return (base * number / 100).quantize(CENT, ROUND_HALF_UP)
    return number


def empty_plan(settings: dict | None = None) -> dict:
    settings = settings or load_settings()
    return {"total": settings.get("first_plan_total", 0), "reserve": {"mode": "rupees", "value": 0}, "borrowed": False,
            "buckets": [{"id": s["id"], "name": s["name"], "on": False, "mode": "PAPER",
                         "amount": {"mode": "rupees", "value": 0}, "max_trade": None, "day_loss": None,
                         "month_loss": None, "pause_fall_percent": None, "profit": "stay", "note": ""}
                        for s in settings["segment"]],
            "acknowledged": {}}


def resolve(plan: dict) -> dict:
    """Every figure in rupees, or ValueError naming the first thing that cannot be read. Does no judging."""
    if not isinstance(plan, dict) or not isinstance(plan.get("buckets"), list):
        raise ValueError("the plan has no buckets")
    total = money(plan.get("total"), "Total")
    reserve = amount_rupees(plan.get("reserve"), total, "Reserve")
    if not 1 <= len(plan["buckets"]) <= MOST_BUCKETS:
        raise ValueError(f"a plan has 1 to {MOST_BUCKETS} buckets")
    seen, buckets = set(), []
    for bucket in plan["buckets"]:
        if not isinstance(bucket, dict):
            raise ValueError("a bucket is not readable")
        name = str(bucket.get("name", "")).strip()
        if not ID.fullmatch(str(bucket.get("id", ""))) or bucket["id"] in seen:
            raise ValueError(f"bucket '{name or bucket.get('id')}': its id must be unique, 1 to 20 of a-z 0-9 _")
        seen.add(bucket["id"])
        if not 1 <= len(name) <= 30:
            raise ValueError("every bucket needs a name of 1 to 30 letters")
        if bucket.get("mode") not in MODES:
            raise ValueError(f"{name}: mode must be PAPER or REAL")
        amount = amount_rupees(bucket.get("amount"), total, f"{name} amount")
        limits = {}
        for key in LIMITS:
            spec = bucket.get(key)
            limits[key] = None if spec in (None, "") or (isinstance(spec, dict) and spec.get("value") in (None, ""))\
                else amount_rupees(spec, amount, f"{name} {key.replace('_', ' ')}")
        fall = bucket.get("pause_fall_percent")
        if fall not in (None, ""):
            fall = money(fall, f"{name} pause fall")
            if fall > 100:
                raise ValueError(f"{name}: the pause fall cannot be over 100%")
        else:
            fall = None
        buckets.append({"id": bucket["id"], "name": name, "on": bucket.get("on") is True, "mode": bucket["mode"],
                        "amount": amount, "pause_fall_percent": fall, "profit": bucket.get("profit", "stay"),
                        "note": str(bucket.get("note", ""))[:200], **limits})
    ids = {b["id"] for b in buckets}
    for b in buckets:
        fate = b["profit"]
        if fate not in PROFIT_FATES and not (isinstance(fate, str) and fate.startswith("bucket:")):
            raise ValueError(f"{b['name']}: profit must go to stay, reserve or a bucket")
        if fate.startswith("bucket:") and (fate[7:] not in ids or fate[7:] == b["id"]):
            raise ValueError(f"{b['name']}: profit is sent to a bucket that does not exist")
    allocated = sum((b["amount"] for b in buckets if b["on"]), Decimal(0))
    return {"total": total, "reserve": reserve, "buckets": buckets, "allocated": allocated,
            "unallocated": total - reserve - allocated}


def check(plan: dict, settings: dict | None = None, real_allowed=()) -> dict:
    """{"blocks": [...], "warnings": [{"code", "text"}], "resolved": {...} or None}. A block cannot be kept."""
    settings = settings or load_settings()
    try:
        figures = resolve(plan)
    except ValueError as error:
        return {"blocks": [str(error)], "warnings": [], "resolved": None}
    blocks, warnings = [], []
    facts = {s["id"]: s for s in settings["segment"]}
    if figures["unallocated"] < 0:
        blocks.append(f"The buckets (Rs {figures['allocated']:,.2f}) and the reserve (Rs {figures['reserve']:,.2f}) add up to "
                      f"Rs {-figures['unallocated']:,.2f} more than the total (Rs {figures['total']:,.2f}).")
    for b in figures["buckets"]:
        if b["on"] and b["mode"] == "REAL" and b["id"] not in real_allowed:
            blocks.append(f"{b['name']}: REAL cannot be chosen: real orders are not built, and each segment's order switch is off.")
    if plan.get("borrowed") is True:
        warnings.append({"code": "leverage", "text": "Borrowed money (leverage) is on: losses can be larger than the money you put in."})
    limit_share = Decimal(str(settings.get("concentration_percent", 50)))
    for b in figures["buckets"]:
        if not b["on"]:
            continue
        fact = facts.get(b["id"], {})
        if fact and not fact.get("rule_passed", False):
            warnings.append({"code": f"no_rule:{b['id']}", "text": f"{b['name']}: no rule has passed its test here yet."})
        if fact.get("tested_minimum") and b["amount"] < fact["tested_minimum"]:
            warnings.append({"code": f"below_tested:{b['id']}", "text": f"{b['name']}: the tested system used Rs "
                             f"{Decimal(fact['tested_minimum']):,.0f}; this bucket is Rs {b['amount']:,.0f}."})
        worst = Decimal(str(fact.get("worst_trade", 0)))
        if worst and b["amount"] < worst:
            warnings.append({"code": f"trade_over_bucket:{b['id']}", "text": f"{b['name']}: one trade can lose Rs {worst:,.0f}, "
                             f"more than the bucket (Rs {b['amount']:,.0f})."})
        if worst and b["month_loss"] is not None and worst > b["month_loss"]:
            warnings.append({"code": f"trade_over_limit:{b['id']}", "text": f"{b['name']}: one trade can lose Rs {worst:,.0f}, "
                             f"over its monthly loss limit (Rs {b['month_loss']:,.0f})."})
        if figures["total"] > 0 and b["amount"] * 100 > figures["total"] * limit_share:
            warnings.append({"code": f"concentration:{b['id']}", "text": f"{b['name']}: more than {limit_share}% of the total "
                             f"is in this one bucket."})
    return {"blocks": blocks, "warnings": warnings, "resolved": figures}


def unacknowledged(report: dict, plan: dict) -> list:
    """Warnings the owner has not kept with a typed reason."""
    given = plan.get("acknowledged") if isinstance(plan.get("acknowledged"), dict) else {}
    return [w for w in report["warnings"] if not str(given.get(w["code"], "")).strip()]


def flatten(value, prefix="") -> dict:
    if isinstance(value, dict):
        return {k: v for key, item in value.items() for k, v in flatten(item, f"{prefix}{key}.").items()}
    if isinstance(value, list):
        return {k: v for i, item in enumerate(value)
                for k, v in flatten(item, f"{prefix}{item.get('id', i) if isinstance(item, dict) else i}.").items()}
    return {prefix.rstrip("."): value}


def what_changed(old: dict | None, new: dict) -> str:
    before, after = flatten(old or {}), flatten(new)
    changes = [f"{k}: {before.get(k, '-')} -> {after.get(k, '-')}" for k in sorted(set(before) | set(after))
               if before.get(k) != after.get(k) and not k.startswith("acknowledged")]
    return "; ".join(changes[:12])[:600] + (" ..." if len(changes) > 12 else "")


class CapitalPlans:
    """The saved plans (data/capital/plan.json) and their change log (plan_log.csv)."""

    def __init__(self, folder: Path, clock: Clock | None = None, settings: dict | None = None, used=lambda: {},
                 real_allowed=()):
        self.folder, self.clock = Path(folder), clock or Clock()
        self.settings = settings or load_settings()
        self.used, self.real_allowed = used, tuple(real_allowed)       # used() -> {bucket id: rupees in positions}
        self.file, self.log_file = self.folder / "plan.json", self.folder / "plan_log.csv"

    # ---- storage
    def _read(self) -> dict | None:
        try:
            data = json.loads(self.file.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except (OSError, ValueError):
            raise CapitalError("The saved plan cannot be read. New entries stay blocked until it is saved again.")
        if not isinstance(data, dict) or not isinstance(data.get("plans"), dict) or data.get("active") not in data["plans"]:
            raise CapitalError("The saved plan file is not in the right shape. New entries stay blocked until it is saved again.")
        return data

    def _write(self, data: dict) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        temporary = self.file.with_suffix(".new")
        temporary.write_text(json.dumps(data, indent=1), encoding="utf-8")
        os.replace(temporary, self.file)                        # appears all at once

    def _log(self, action: str, name: str, reason: str, detail: str) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        new = not self.log_file.exists()
        with self.log_file.open("a", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            if new:
                writer.writerow(["at", "action", "plan", "reason", "what_changed"])
            writer.writerow([self.clock.now().isoformat(timespec="seconds"), action, name,
                             reason.strip() or "no reason given", detail])

    def log(self, last: int = 20) -> list:
        try:
            with self.log_file.open(encoding="utf-8", newline="") as handle:
                return list(csv.DictReader(handle))[-last:][::-1]
        except OSError:
            return []

    # ---- reading
    def state(self) -> dict:
        data = self._read()
        if data is None:
            plan, names, active = empty_plan(self.settings), [], None
        else:
            active, names = data["active"], sorted(data["plans"])
            plan = data["plans"][active]
        report = check(plan, self.settings, self.real_allowed)
        used = self.used() or {}
        return {"saved": data is not None, "active": active, "names": names, "plan": plan, "blocks": report["blocks"],
                "warnings": report["warnings"], "figures": _plain(report["resolved"]),
                "used": {k: str(v) for k, v in used.items()}, "log": self.log(),
                "segments": [{"id": s["id"], "name": s["name"], "testedMinimum": s["tested_minimum"],
                              "rulePassed": s.get("rule_passed", False)} for s in self.settings["segment"]]}

    def preview(self, plan_text: str) -> dict:
        """What saving this plan would say, without saving anything: blocks, warnings, and the figures in rupees."""
        try:
            plan = json.loads(plan_text)
        except (ValueError, RecursionError):
            plan = None
        if not isinstance(plan, dict):
            return {"blocks": ["The plan could not be read."], "warnings": [], "figures": None}
        report = check(plan, self.settings, self.real_allowed)
        return {"blocks": report["blocks"], "warnings": report["warnings"], "figures": _plain(report["resolved"])}

    # ---- changing
    def save(self, name: str, plan_text: str, reason: str) -> dict:
        name = name.strip()
        if not PLAN_NAME.fullmatch(name):
            raise CapitalError("A plan name is 1 to 30 letters, numbers, spaces, - or _.")
        try:
            plan = json.loads(plan_text)
        except (ValueError, RecursionError):
            raise CapitalError("The plan could not be read.") from None
        if not isinstance(plan, dict):
            raise CapitalError("The plan could not be read.")
        report = check(plan, self.settings, self.real_allowed)
        if report["blocks"]:
            raise CapitalError("The plan was NOT saved: " + " ".join(report["blocks"]), report["blocks"])
        missing = unacknowledged(report, plan)
        if missing:
            raise CapitalError("The plan was NOT saved. To keep these, type a reason for each: "
                               + " ".join(w["text"] for w in missing), [w["text"] for w in missing])
        plan["acknowledged"] = {w["code"]: str(plan["acknowledged"][w["code"]]).strip()[:200] for w in report["warnings"]}
        data = self._read() or {"version": 1, "active": name, "plans": {}}
        if name not in data["plans"] and len(data["plans"]) >= MOST_PLANS:
            raise CapitalError(f"At most {MOST_PLANS} saved plans: delete one first.")
        self._log("save", name, reason, what_changed(data["plans"].get(name), plan))
        data["plans"][name], data["active"] = plan, name
        self._write(data)
        return self.state()

    def switch(self, name: str, reason: str) -> dict:
        data = self._read()
        if data is None or name not in data["plans"]:
            raise CapitalError("There is no saved plan with that name.")
        self._log("switch", name, reason, f"active plan: {data['active']} -> {name}")
        data["active"] = name
        self._write(data)
        return self.state()

    def delete(self, name: str, reason: str) -> dict:
        data = self._read()
        if data is None or name not in data["plans"]:
            raise CapitalError("There is no saved plan with that name.")
        if name == data["active"]:
            raise CapitalError("The active plan cannot be deleted: switch to another plan first.")
        self._log("delete", name, reason, "plan deleted")
        del data["plans"][name]
        self._write(data)
        return self.state()

    def move(self, source: str, target: str, amount: str, reason: str) -> dict:
        """Moves rupees between two buckets, or the reserve ("reserve"), in the active plan."""
        data = self._read()
        if data is None:
            raise CapitalError("Save a plan first.")
        if not reason.strip():
            raise CapitalError("Say why the money moves.")
        try:
            rupees = money(amount, "Amount")
        except ValueError as error:
            raise CapitalError(str(error)) from None
        if rupees <= 0 or source == target:
            raise CapitalError("Choose two different places and an amount above zero.")
        plan = data["plans"][data["active"]]
        figures = check(plan, self.settings, self.real_allowed)["resolved"]
        if figures is None:
            raise CapitalError("The saved plan cannot be read: fix it first.")
        places = {"reserve": plan["reserve"], **{b["id"]: b["amount"] for b in plan["buckets"]}}
        have = {"reserve": figures["reserve"], **{b["id"]: b["amount"] for b in figures["buckets"]}}
        for key in (source, target):
            if key not in places:
                raise CapitalError("That bucket does not exist.")
        by_id = {b["id"]: b for b in plan["buckets"]}
        for key in (source, target):
            if key != "reserve" and not by_id[key]["on"]:
                raise CapitalError(f"{by_id[key]['name']} is off: turn it on first.")
        if rupees > have[source]:
            raise CapitalError(f"Only Rs {have[source]:,.2f} is there to move.")
        in_use = Decimal(str((self.used() or {}).get(source, 0)))
        if source != "reserve" and have[source] - rupees < in_use:
            raise CapitalError(f"Rs {in_use:,.2f} of {by_id[source]['name']} is in open positions: only "
                               f"Rs {have[source] - in_use:,.2f} can move.")
        places[source].update({"mode": "rupees", "value": str(have[source] - rupees)})     # each is the amount's own dict
        places[target].update({"mode": "rupees", "value": str(have[target] + rupees)})
        # a warning the move itself causes is kept with the reason typed for the move (it is also in the log)
        plan.setdefault("acknowledged", {})
        for warning in check(plan, self.settings, self.real_allowed)["warnings"]:
            plan["acknowledged"].setdefault(warning["code"], f"moved money: {reason.strip()}")
        return self.save(data["active"], json.dumps(plan), f"moved Rs {rupees:,.2f} {source} -> {target}: {reason.strip()}")

    # ---- the answer the Risk Manager asks
    def allows_new_entry(self, bucket_id: str, entry_amount=None, used=None) -> tuple[bool, str]:
        """(True, "") or (False, why). Anything unclear means no new entry."""
        try:
            data = self._read()
        except CapitalError as error:
            return False, str(error)
        if data is None:
            return False, "No money plan is saved: new entries are blocked."
        plan = data["plans"][data["active"]]
        report = check(plan, self.settings, self.real_allowed)
        if report["blocks"] or unacknowledged(report, plan):
            return False, "The saved money plan does not pass its checks: new entries are blocked."
        bucket = next((b for b in report["resolved"]["buckets"] if b["id"] == bucket_id), None)
        if bucket is None or not bucket["on"]:
            return False, "That bucket is not on in the money plan."
        if entry_amount is not None:
            try:
                entry = Decimal(str(entry_amount))
                spent = Decimal(str(used if used is not None else (self.used() or {}).get(bucket_id, 0)))
            except InvalidOperation:
                return False, "The amount of the entry is not a number."
            if entry > bucket["amount"] - spent:
                return False, f"Only Rs {max(bucket['amount'] - spent, Decimal(0)):,.2f} is free in {bucket['name']}."
            if bucket["max_trade"] is not None and entry > bucket["max_trade"]:
                return False, f"{bucket['name']}: one trade may use at most Rs {bucket['max_trade']:,.2f}."
        return True, ""


def _plain(figures: dict | None):
    if figures is None:
        return None
    text = lambda v: f"{v:.2f}"                                   # noqa: E731  (the screen formats the rupees)
    return {"total": text(figures["total"]), "reserve": text(figures["reserve"]), "allocated": text(figures["allocated"]),
            "unallocated": text(figures["unallocated"]),
            "buckets": {b["id"]: {"amount": text(b["amount"]), **{k: (None if b[k] is None else text(b[k])) for k in LIMITS}}
                        for b in figures["buckets"]}}
