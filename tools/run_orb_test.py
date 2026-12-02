"""
run_orb_test.py

WHAT IT DOES : Runs the approved opening range test on the saved full download and writes the result page.
WHY NEEDED   : One place enforces approval, complete data, the record of runs and the locked final period.
CHANGE IT    : when you want the result page to show something else.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT (stage 5), tested with a made-up download. Not yet run on real full history.
RUN          : python -I tools/run_orb_test.py                 the 2022-2024 period
               python -I tools/run_orb_test.py --period final  only after the first period passed, once
"""
import argparse
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "backtesting")]

import load_history                                                      # noqa: E402
import prepare_test_days                                                 # noqa: E402
import run_backtest                                                      # noqa: E402
import test_record                                                       # noqa: E402
import unused_data_test as judge                                         # noqa: E402
from test_settings import load_test_settings                             # noqa: E402
from abhi_trader.shared.clock import INDIA                               # noqa: E402
from abhi_trader.sources.market_history import SourceError               # noqa: E402


class Places:
    def __init__(self, root: Path = ROOT):
        self.settings = root / "config" / "orb_test.toml"
        self.nse = root / "data" / "daily_prices" / "nse_official_daily_files"
        self.history = root / "data" / "kotak_history"
        self.results = root / "data" / "test_results"
        self.docs = root / "docs"


def period_dates(settings, period: str):
    p = settings.periods
    return (p.develop_first, p.develop_last) if period == "first" else (p.final_first, p.final_last)


def run(period: str, places: Places, say=print) -> dict:
    settings = load_test_settings(places.settings)
    test_record.require_approval(settings)
    record = test_record.Record(places.results / "orb_record.jsonl")
    settings_print, code_print = settings.fingerprint(), test_record.code_fingerprint()
    first_run = None
    if period == "final":
        first_run = test_record.require_final_allowed(record, settings_print, code_print)

    folder = places.history / f"{period}_period"
    header = load_history.read_header(folder)
    if not header.get("complete"):
        raise SourceError("the download for this period is not complete: run the downloader again")
    first_day, last_day = period_dates(settings, period)
    if header.get("test_first") != first_day.isoformat() or header.get("test_last") != last_day.isoformat() \
            or header.get("universe") != [settings.stocks.universe_size, settings.stocks.universe_lookback_days]:
        raise SourceError("the download was made for different test dates or a different stock list size")
    done = load_history.read_manifest(folder)
    about = {"period": period, "version": settings.version, "settings": settings_print, "code": code_print,
             "data": load_history.data_fingerprint(done)}
    record.add(event="started", **about)

    try:
        say("Reading NSE daily files ...")
        history = prepare_test_days.load_nse_history(places.nse, first_day, last_day)
        report, normal, costly = {}, [], []
        blocks = load_history.minute_days(folder, done, report.setdefault("changes", {}))
        month = None
        for day, stocks in load_history.test_days(blocks, history, set(header["numbers"]), first_day, last_day,
                                                  settings, report):
            if (day.year, day.month) != month:
                month = (day.year, day.month)
                say(f"Testing {day:%B %Y} ...")
            normal += run_backtest.run_day(day, stocks, settings, settings.slippage.normal_percent_per_side)
            costly += run_backtest.run_day(day, stocks, settings, settings.slippage.higher_percent_per_side)
        if not report["sessions_tested"]:
            raise SourceError("no day could be tested: check the download")

        run_folder = places.results / f"{period}_{datetime.now(INDIA):%Y%m%d_%H%M%S_%f}"
        test_record.save_trades(run_folder / "trades_normal_slippage.csv", normal)
        test_record.save_trades(run_folder / "trades_higher_slippage.csv", costly)
        if period == "first":
            verdict = judge.judge_first_period(normal, costly, settings)
        else:
            earlier = places.results / first_run["folder"]
            old = test_record.load_trades(earlier / "trades_normal_slippage.csv")
            old_costly = test_record.load_trades(earlier / "trades_higher_slippage.csv")
            verdict = judge.judge_both_periods(judge.judge_first_period(old, old_costly, settings), old, old_costly,
                                               normal, costly, settings)
    except BaseException as error:
        record.add(event="stopped before a result", reason=type(error).__name__, **about)
        raise

    summary = judge.summarise(normal)
    record.add(event="finished", passed=verdict.passed, folder=run_folder.name, trades=summary.trades,
               profit=round(summary.profit, 2), **about)
    text = build_page(period, settings, verdict, normal, costly, report, header, about, record.versions_tried())
    name = "ORB_RESULT_FIRST_PERIOD.md" if period == "first" else "ORB_RESULT_FINAL_PERIOD.md"
    (places.docs / name).write_text(text, encoding="utf-8", newline="\n")
    say(text)
    return {"verdict": verdict, "report": report, "normal": normal, "costly": costly}


def build_page(period, settings, verdict, normal, costly, report, header, about, versions) -> str:
    base, high = judge.summarise(normal), judge.summarise(costly)
    share = report["usable_stock_days"] / report["universe_stock_days"] if report["universe_stock_days"] else 0
    first_day, last_day = period_dates(settings, period)
    out = [f"# Opening range breakout: result, {period} period ({first_day} to {last_day})", "",
           f"**{'PASSED' if verdict.passed else 'FAILED'}** the marks written before the test. "
           + ("A pass means \"worth the next check\", not that it will make money." if verdict.passed else
              "It is recorded as failed. A changed rule is a new version."), "",
           f"Version {settings.version}. Rules {about['settings']}, code {about['code']}, data {about['data']}. "
           f"Versions tried so far: {versions}.", "",
           "## Pass marks", "", "| Check | Met? | Number found |", "|---|---|---|"]
    out += [f"| {name} | {'yes' if ok else '**no**'} | {value:,.0f} |" for name, ok, value in verdict.checks]
    out += ["", "## Trades", "", "| | Normal slippage | Higher slippage |", "|---|---|---|",
            f"| Trades | {base.trades} | {high.trades} |",
            f"| Profit after charges and slippage, Rs | {base.profit:,.0f} | {high.profit:,.0f} |",
            f"| Share of trades with a profit | {_percent(base.win_share)} | {_percent(high.win_share)} |",
            f"| Largest fall, closed trades, Rs | {base.largest_fall:,.0f} | {high.largest_fall:,.0f} |",
            f"| Trades decided by the stop-first choice or missing data | {base.unknown_order_trades} | "
            f"{high.unknown_order_trades} |"]
    capital = settings.limits.capital_rupees
    out += ["", f"## Return on Rs {capital:,} (ROI), not compounded", "",
            "| Year | Trades | Win rate | ROI | ROI at higher slippage |", "|---|---|---|---|---|"]
    for year in sorted({t.day.year for t in normal} | {t.day.year for t in costly}):
        mine = judge.summarise([t for t in normal if t.day.year == year])
        dear = judge.summarise([t for t in costly if t.day.year == year])
        out.append(f"| {year} | {mine.trades} | {_percent(mine.win_share)} | {mine.profit / capital:+.1%} | "
                   f"{dear.profit / capital:+.1%} |")
    out.append(f"| All | {base.trades} | {_percent(base.win_share)} | {base.profit / capital:+.1%} | "
               f"{high.profit / capital:+.1%} |")
    wins, losses = [t.profit for t in normal if t.profit > 0], [t.profit for t in normal if t.profit <= 0]
    if wins and losses:
        fees = sum(t.charges for t in normal)
        out += ["", f"Average winning trade Rs {sum(wins) / len(wins):,.0f}; average losing trade "
                    f"Rs {sum(losses) / len(losses):,.0f}. Charges alone: Rs {fees:,.0f}. Profit before charges "
                    f"(slippage still included): Rs {base.profit + fees:,.0f}."]
    out += ["", "Normal slippage by year and side:", "", "| Group | Trades | Profit, Rs |", "|---|---|---|"]
    groups = {}
    for trade in normal:
        for key in (str(trade.day.year), "buy" if trade.buy else "short"):
            count, total = groups.get(key, (0, 0.0))
            groups[key] = (count + 1, total + trade.profit)
    out += [f"| {key} | {count} | {total:,.0f} |" for key, (count, total) in sorted(groups.items())]
    out += ["", "## How much of the market was really tested", "",
            f"- Normal sessions tested: {report['sessions_tested']}",
            f"- Chosen stock-days that had usable data: **{share:.1%}** "
            f"({report['usable_stock_days']:,} of {report['universe_stock_days']:,}). No pass mark covers this: "
            "missing stocks can make the past look better or worse than it was.",
            f"- Stocks not found in Kotak's current list: {len(header.get('not_in_kotak', {}))}",
            f"- Download pieces that kept failing: {len(header.get('unavailable', []))}",
            f"- Days not treated as normal sessions ({len(report['not_normal_days'])}): "
            + (", ".join(report["not_normal_days"][:30]) or "none")
            + (" ..." if len(report["not_normal_days"]) > 30 else ""),
            f"- Days with times moved back one minute ({len(report['moved_back_days'])}): "
            + (", ".join(report["moved_back_days"]) or "none")]
    out += [f"- Skipped stock-days, {reason}: {n:,}" for reason, n in sorted(report["skipped"].items())]
    out += [f"- {name}: {n:,}" for name, n in sorted(report["changes"].items())]
    out += ["", "Not modelled: see `ORB_TEST_PLAN.md`. Past results do not promise future results."]
    return "\n".join(out) + "\n"


def _percent(value):
    return "no trades" if value is None else f"{value:.1%}"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run the approved opening range test.")
    parser.add_argument("--period", choices=["first", "final"], default="first")
    options = parser.parse_args(argv)
    try:
        run(options.period, Places())
        return 0
    except (test_record.NotAllowed, SourceError) as error:
        print(f"STOPPED: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
