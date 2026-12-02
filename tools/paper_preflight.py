"""
paper_preflight.py

WHAT IT DOES : The check before a paper-trading day (or before a new PC is used). Offline: no key, no internet, no
               order. Each line is OK, WARN (the day runs, but look at it) or STOP (fix it first):
               1. Python and the pinned libraries the live day needs;
               2. the round-W1 system: every card the portfolio trades is present, attached and clear;
               3. the NSE holiday list covers this year (and next year in December);
               4. the saved price history: which finished days the live window will ask you to type;
               5. the option price estimate is ready (not the 4-minute learning at 15:05);
               6. the data folder can be written, free disk space, the PC does not sleep (Windows);
               7. no other Live Paper Day window is running; the paper-trading code is committed in git;
               8. the paper account now; with --tests, the paper-trading tests.
WHY NEEDED   : The owner wants the tool deployed for paper trading with no stoppers in the day.
CHANGE IT    : PINNED when pyproject.toml changes; PAPER_CODE / PAPER_TESTS when paper-trading files are added.
BUILD STAGE  : 5 (paper)
STATUS       : BUILT, run on this PC 2 Dec 2026; tests in tests/unit/test_paper_deploy.py.
RUN         : "Paper Trading Preflight.bat" (also run by "Live Paper Day.bat" before the day starts)
EXIT CODE    : 0 = ready (OK / WARN only), 2 = at least one STOP.
"""
import argparse
import importlib
import shutil
import subprocess
import sys
import tomllib
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools"), str(ROOT / "research_fno")]

PINNED = {"pandas": "2.3.3", "numpy": "2.5.3", "pydantic": "2.14.1", "tzdata": "2026.5"}
PAPER_CODE = ["tools/live_paper_day.py", "tools/situation_check.py", "tools/paper_portfolio.py",
              "tools/option_price_estimate.py", "tools/live_day_check.py", "tools/in_day_check.py",
              "src/abhi_trader/strategies/approved", "config/market_holidays.toml"]
PAPER_TESTS = ["tests/unit/test_paper_portfolio.py", "tests/unit/test_live_paper_trade.py",
               "tests/unit/test_live_paper_day.py", "tests/unit/test_situation_check.py",
               "tests/unit/test_paper_deploy.py"]


class Report:
    def __init__(self):
        self.lines, self.stops, self.warns = [], 0, 0

    def ok(self, text):
        self.lines.append(f"  OK    {text}")

    def warn(self, text):
        self.warns += 1
        self.lines.append(f"  WARN  {text}")

    def stop(self, text):
        self.stops += 1
        self.lines.append(f"  STOP  {text}")


def check_python(r: Report) -> bool:
    if sys.version_info < (3, 12):
        r.stop(f"Python {sys.version.split()[0]}: 3.12 or newer is needed (tested 3.12.6).")
    else:
        r.ok(f"Python {sys.version.split()[0]}.")
    fine = True
    for name, pin in PINNED.items():
        try:
            got = getattr(importlib.import_module(name), "__version__", "?")
        except ImportError:
            r.stop(f"{name} is not installed: pip install {name}=={pin}")
            fine = False
            continue
        if got != pin and name != "tzdata":
            r.warn(f"{name} {got} (tested with {pin}).")
    if fine:
        r.ok("Libraries the live day needs are installed (pandas, numpy, pydantic, tzdata).")
    return fine


def check_system(r: Report) -> None:
    import paper_portfolio as pp
    import situation_check as sc
    attached = {c.name for c in sc.option_cards()}
    missing = sorted(set(pp.TRADE) - attached)
    if missing:
        r.stop(f"{len(missing)} card(s) of the round-W1 system are not attached or not clear: {', '.join(missing)}")
    else:
        r.ok(f"Round-W1 system: all {len(pp.TRADE)} cards it trades are attached and clear "
             f"(trades {''.join(sorted(set(pp.TRADE.values())))}, order {pp.PRIORITY}, capital Rs {pp.CAPITAL:,.0f}).")


def check_holidays(r: Report, today: date) -> None:
    import situation_check as sc
    try:
        typed = {date.fromisoformat(d) for d in tomllib.loads(sc.HOLIDAYS_FILE.read_text(encoding="utf-8"))["holidays"]}
    except (OSError, KeyError, ValueError) as error:
        r.stop(f"config/market_holidays.toml cannot be read ({error}).")
        return
    this_year = sorted(d for d in typed if d.year == today.year and d >= today)
    if not any(d.year == today.year for d in typed):
        r.warn(f"No {today.year} holiday in config/market_holidays.toml: type NSE's {today.year} list (else the "
               "'3 days before expiry' trade fires a day late in a holiday week).")
    else:
        r.ok(f"Holiday list has {today.year}" + (f"; next: {this_year[0]}." if this_year else "."))
    if today.month == 12 and not any(d.year == today.year + 1 for d in typed):
        r.warn(f"NSE's {today.year + 1} holiday list is not typed yet in config/market_holidays.toml (needed from "
               f"the first {today.year + 1} expiry week; NSE publishes it in December).")


def check_history(r: Report, places, now: datetime) -> None:
    import live_day_check as live
    import situation_check as sc
    bars = live.history(places)
    if not bars:
        r.stop("No saved NIFTY history (data/daily_prices/index_sector_and_vix/NIFTY.csv).")
        return
    last = date.fromisoformat(bars[-1]["day"])
    gap = live.weekdays_between(last, now.date(), sc.market_holidays(places))
    if gap:
        r.warn(f"Saved prices end {last}. The live window will ask you to type {len(gap)} day(s) at the start "
               f"(open, high, low, close, VIX close): {', '.join(str(d) for d in gap)}.")
    else:
        r.ok(f"Saved prices are up to date (last day {last}).")


def check_estimate(r: Report) -> None:
    import option_price_estimate as ope
    if not ope.OPTIONS.exists():
        r.warn("No option history file: estimated prices are not available (live bid / ask are still used).")
        return
    started = datetime.now()
    ope.ratios()
    ope.call_ratios()
    took = (datetime.now() - started).total_seconds()
    r.ok(f"Option price estimate ready ({took:.0f} s{'; learned and saved now' if took > 30 else ''}).")


def check_machine(r: Report, places) -> None:
    folder = places.calls.parent
    try:
        folder.mkdir(parents=True, exist_ok=True)
        probe = folder / ".preflight_write_test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        r.ok(f"Data folder can be written ({folder.relative_to(ROOT)}).")
    except OSError as error:
        r.stop(f"Cannot write the data folder {folder}: {error}")
    free = shutil.disk_usage(ROOT).free / 2 ** 30
    (r.ok if free >= 2 else r.warn)(f"Free disk space {free:.1f} GB.")
    if sys.platform == "win32":
        try:
            out = subprocess.run(["powercfg", "/query", "SCHEME_CURRENT", "SUB_SLEEP", "STANDBYIDLE"],
                                 capture_output=True, text=True, timeout=20).stdout
            ac = [line for line in out.splitlines() if "Current AC Power Setting Index" in line]
            if ac and int(ac[0].split(":")[-1].strip(), 16) == 0:
                r.ok("The PC does not go to sleep on mains power.")
            elif ac:
                mins = int(ac[0].split(":")[-1].strip(), 16) // 60
                r.warn(f"The PC sleeps after {mins} minutes idle: the day would stop. Set sleep to Never.")
        except (OSError, ValueError, subprocess.SubprocessError):
            r.warn("Could not read the sleep setting (powercfg).")


def check_running(r: Report, places) -> None:
    import live_paper_day as lpd
    try:
        lock = lpd.one_window(places)
        lock.close()
        r.ok("No other Live Paper Day window is running.")
    except Exception as error:                                   # SourceError: already running
        r.warn(f"{error}.")


def check_git(r: Report) -> None:
    try:
        out = subprocess.run(["git", "status", "--porcelain", "--", *PAPER_CODE], cwd=ROOT, capture_output=True,
                             text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        r.warn("git not found: cannot check that the paper-trading code is the committed version.")
        return
    if out.returncode != 0:
        r.warn("Not a git folder: cannot check that the paper-trading code is the committed version.")
    elif out.stdout.strip():
        changed = [line[3:] for line in out.stdout.splitlines()]
        r.warn(f"Paper-trading code changed since the last commit: {', '.join(changed)}. The paper record should "
               "come from committed code (CHANGELOG.md rules).")
    else:
        head = subprocess.run(["git", "log", "-1", "--format=%h %s"], cwd=ROOT, capture_output=True, text=True).stdout
        r.ok(f"Paper-trading code is the committed version ({head.strip()[:70]}).")


def check_account(r: Report, places, today: date) -> None:
    import paper_portfolio as pp
    r.ok(pp.account_line(places, today).strip())
    stopped = pp.stop_reason(places)
    if stopped:
        r.warn(f"The Stop switch is ON ({stopped}): no new paper trade will be taken. Resume it on the dashboard "
               "(System) or: python -I tools/stop_switch.py resume \"why\".")
    else:
        r.ok("Stop switch is off: new paper trades allowed.")
    month = pp.month_result(places, today)
    (r.ok if month > -pp.MONTH_LOSS_LIMIT else r.warn)(
        f"Business rules: 1 lot ({pp.LOT}), most a trade can lose Rs {pp.MAX_LOSS_PER_TRADE:,.0f}, month limit "
        f"Rs {-pp.MONTH_LOSS_LIMIT:,.0f}; this month so far Rs {month:+,.0f}"
        + ("." if month > -pp.MONTH_LOSS_LIMIT else ": LIMIT REACHED, no new trade until next month."))


def check_segments(r: Report, today: date) -> None:
    """Every market segment in one format: what it may paper trade today, and why not."""
    import json
    sys.path.insert(0, str(ROOT / "long_term"))
    from abhi_trader.dashboard.controls import Controls
    r.lines.append("  -- SEGMENTS --")
    state = Controls(ROOT).strategy_test()
    r.ok(f"1. Intraday (shares): WATCH ONLY. No share strategy has passed its test (opening range breakout: "
         f"orb-in-1 failed, orb-in-2 {state or 'unknown'}), so no share trade is taken. The in-day day call runs "
         "inside Live Paper Day.")
    r.ok("2. F&O: PAPER TRADING. The round-W1 system (checks above) runs in Live Paper Day.")
    try:
        import paper_long_term as pl
        st = json.loads(pl.STATE.read_text(encoding="utf-8")) if pl.STATE.is_file() else pl.new_state()
        newest = pl.newest_daily_file()
        stopped = pl.stop_reason(ROOT)
        if st["processed_through"] is None:
            r.warn(f"3. Long term: PAPER TRADING, WAITING for the first buys at the {st['start']} month-end close. "
                   f"NSE daily files saved up to {newest}: run Long Term Paper Trading.bat (downloads them first).")
        else:
            r.ok(f"3. Long term: PAPER TRADING (Rs {st['capital']:,.0f}, {pl.SLOTS} shares); processed through "
                 f"{st['processed_through']}, NSE files to {newest}.")
        if stopped:
            r.warn(f"   Long term: Stop switch is ON ({stopped}): no new share is bought.")
    except Exception as error:                                   # a broken segment must show, not stop the others
        r.stop(f"3. Long term: cannot be read ({type(error).__name__}: {error}).")
    result = ROOT / "docs" / "SHORT_TERM_RESULT.md"
    text = result.read_text(encoding="utf-8") if result.is_file() else ""
    line = next((x.strip("* ") for x in text.splitlines() if "versions met the target" in x), None)
    r.ok("4. Short term (swing): NOT PAPER TRADED: no swing strategy passed its test"
         + (f" (Round 1: {line.rstrip('.')})." if line else " (docs/SHORT_TERM_RESULT.md)."))


def check_tests(r: Report) -> None:
    files = [f for f in PAPER_TESTS if (ROOT / f).exists()]
    out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *files], cwd=ROOT,
                         capture_output=True, text=True)
    last = (out.stdout.strip().splitlines() or ["no output"])[-1]
    (r.ok if out.returncode == 0 else r.stop)(f"Paper-trading tests: {last}")


def run(places=None, now: datetime = None, tests: bool = False) -> Report:
    import live_day_check as live
    places = places or live.Places()
    now = now or datetime.now(live.INDIA)
    r = Report()
    if not check_python(r):
        return r                                                # the rest needs the libraries
    check_system(r)
    check_holidays(r, now.date())
    check_history(r, places, now)
    check_estimate(r)
    check_machine(r, places)
    check_running(r, places)
    check_git(r)
    check_account(r, places, now.date())
    check_segments(r, now.date())
    if tests:
        check_tests(r)
    if now.weekday() >= 5:
        r.warn("Today is a weekend: the live day runs Monday to Friday.")
    return r


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check the PC and the data before a paper-trading day (offline).")
    parser.add_argument("--tests", action="store_true", help="also run the paper-trading tests (about a minute)")
    options = parser.parse_args(argv)
    print("PAPER TRADING PREFLIGHT (offline: no key, no internet, no order)")
    r = run(tests=options.tests)
    print("\n".join(r.lines))
    if r.stops:
        print(f"\nNOT READY: {r.stops} STOP line(s). Fix them, then start again.")
        return 2
    print(f"\nREADY for the paper day" + (f" ({r.warns} WARN line(s): read them)." if r.warns else "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
