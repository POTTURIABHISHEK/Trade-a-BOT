"""
fill_index_gaps.py

WHAT IT DOES : Fills missing weekday NSE days in the saved NIFTY and India VIX daily files from CSV files the owner
               downloads by hand from NSE's "Historical Index Data" and "Historical VIX" pages.
WHY NEEDED   : One missing VIX day makes volatility "unknown" for about a year of later days, and one missing NIFTY
               day blocks direction for months. The saved files miss 4 NIFTY and 18 VIX weekdays.
CHANGE IT    : when NSE changes its download columns or date format, or the agreement limit below.
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT (1 Dec 2026), tested with made-up NSE files only; not yet run on real NSE downloads.
RUN          : python -I tools/fill_index_gaps.py            (check only, changes nothing)
               python -I tools/fill_index_gaps.py --apply    (fills the gaps)
               add --extend-back to also add days before the first saved day (2 Dec 2026: 2016 history)

Put the downloaded files in data/daily_prices/index_gap_fill/NIFTY/ and .../INDIA_VIX/ (any number of .csv files).
Safety:
  - only weekday NSE days that are missing are added; existing rows are never changed;
  - the download must agree with the saved file (closes within AGREE_PERCENT on every shared day, at least
    MIN_SHARED_DAYS shared days), otherwise nothing is written: this catches a wrong file or a wrong index;
  - a row that is not a possible candle (prices above zero, open and close inside low-high) is set aside
    and listed, never used or repaired;
  - the original file is copied once to index_sector_and_vix/originals/ before the first change;
  - every filled day and the source file fingerprints are written to docs/INDEX_GAP_FILL.md.
Weekend special sessions are not filled: they are not required (owner decision, 1 Dec 2026).
"""
import argparse
import csv
import hashlib
import io
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from abhi_trader.sources.market_history import index_trading_days  # noqa: E402

DAILY = ROOT / "data" / "daily_prices"
INDEX_FOLDER = DAILY / "index_sector_and_vix"
DOWNLOADS = DAILY / "index_gap_fill"
NSE_FOLDER = DAILY / "nse_official_daily_files"
RECORD = ROOT / "docs" / "INDEX_GAP_FILL.md"
NAMES = ("NIFTY", "INDIA_VIX")
AGREE_PERCENT = 0.5        # saved and downloaded closes must agree this closely on shared days
MIN_SHARED_DAYS = 5        # proves the download is the same index as the saved file
DATE_FORMATS = ("%d-%b-%Y", "%d %b %Y", "%d-%m-%Y", "%Y-%m-%d", "%d/%m/%Y", "%d-%B-%Y", "%d %B %Y")


class FillError(Exception):
    """The download cannot be trusted; nothing is written."""


def _number(text: str) -> float:
    return float(text.replace(",", "").replace('"', "").strip())


def _day(text: str) -> date:
    text = text.strip().strip('"')
    for pattern in DATE_FORMATS:
        try:
            return datetime.strptime(text.title() if "%b" in pattern or "%B" in pattern else text, pattern).date()
        except ValueError:
            pass
    raise ValueError(f"unknown date format: {text!r}")


def read_nse_download(raw: bytes, label: str) -> tuple:
    """
    ({day: (open, high, low, close)}, [skipped]) from one NSE historical CSV. Column names may have spaces or a BOM.
    NSE's own files have some broken rows (for example open, high and low 0 with only a close): those are set
    aside in `skipped`, never used and never repaired.
    """
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig", errors="replace"))))
    rows = [r for r in rows if any(cell.strip() for cell in r)]
    if not rows:
        raise FillError(f"{label}: empty file")
    names = [cell.strip().lower() for cell in rows[0]]
    try:
        at = {key: names.index(key) for key in ("date", "open", "high", "low", "close")}
    except ValueError:
        raise FillError(f"{label}: needs columns Date, Open, High, Low, Close; found {rows[0]}") from None
    found, skipped = {}, []
    for number, row in enumerate(rows[1:], start=2):
        try:
            day = _day(row[at["date"]])
            o, h, l, c = (_number(row[at[k]]) for k in ("open", "high", "low", "close"))
        except (ValueError, IndexError) as error:
            raise FillError(f"{label} line {number}: {error}") from None
        if min(o, h, l, c) <= 0 or not (l <= min(o, c) and max(o, c) <= h):
            skipped.append(f"{label} line {number}: {day} ({o}, {h}, {l}, {c})")
            continue
        if day in found and found[day] != (o, h, l, c):
            raise FillError(f"{label}: two different rows for {day}")
        found[day] = (o, h, l, c)
    return found, skipped


def read_saved(path: Path) -> tuple:
    """(header line, {day: original text line}, {day: close}) from a saved datetime,open,high,low,close,volume file."""
    lines = path.read_text(encoding="utf-8").splitlines()
    header, rows, closes = lines[0], {}, {}
    for line in lines[1:]:
        if not line.strip():
            continue
        cells = line.split(",")
        day = date.fromisoformat(cells[0][:10])
        rows[day], closes[day] = line, float(cells[4])
    return header, rows, closes


def plan_fill(saved_closes: dict, downloaded: dict, required_days: list, extend_back: bool = False) -> dict:
    """
    {'add': {day: candle}, 'still_missing': [days], 'shared': n, 'largest_difference': percent}.
    Raises FillError when the download does not agree with the saved file. With extend_back, required days before
    the first saved day are added too (the NSE calendar says which days those are), so the file starts earlier.
    """
    shared = sorted(set(saved_closes) & set(downloaded))
    if len(shared) < MIN_SHARED_DAYS:
        raise FillError(f"only {len(shared)} days in both files, need {MIN_SHARED_DAYS}: download a range that "
                        "also covers days around the gaps")
    differences = {d: abs(downloaded[d][3] / saved_closes[d] - 1) * 100 for d in shared}
    worst = max(differences, key=differences.get)
    if differences[worst] > AGREE_PERCENT:
        raise FillError(f"closes disagree by {differences[worst]:.2f}% on {worst} (saved {saved_closes[worst]}, "
                        f"download {downloaded[worst][3]}): wrong file or wrong index?")
    first, last = min(saved_closes), max(saved_closes)
    if extend_back and downloaded:
        first = max(min(downloaded), required_days[0]) if required_days else first
    missing = [d for d in required_days if first <= d <= last and d not in saved_closes]
    return {"add": {d: downloaded[d] for d in missing if d in downloaded},
            "still_missing": [d for d in missing if d not in downloaded],
            "shared": len(shared), "largest_difference": differences[worst]}


def written_lines(header: str, rows: dict, add: dict) -> str:
    out = dict(rows)
    for day, (o, h, l, c) in add.items():
        out[day] = f"{day.isoformat()},{o},{h},{l},{c},0.0"
    return "\n".join([header] + [out[d] for d in sorted(out)]) + "\n"


def fill_one(name: str, required_days: list, *, index_folder=INDEX_FOLDER, downloads=DOWNLOADS, apply=False,
             extend_back=False) -> dict:
    target = index_folder / f"{name}.csv"
    header, rows, closes = read_saved(target)
    sources, downloaded, skipped = [], {}, []
    for path in sorted((downloads / name).glob("*.csv")) if (downloads / name).is_dir() else []:
        raw = path.read_bytes()
        sources.append((path.name, hashlib.sha256(raw).hexdigest()[:16]))
        usable, broken = read_nse_download(raw, path.name)
        skipped += broken
        for day, candle in usable.items():
            if day in downloaded and downloaded[day] != candle:
                raise FillError(f"{name}: files disagree about {day}")
            downloaded[day] = candle
    if not downloaded:
        missing = [d for d in required_days if min(closes) <= d <= max(closes) and d not in closes]
        return {"name": name, "add": {}, "still_missing": missing, "shared": 0, "largest_difference": None,
                "sources": sources, "skipped": skipped, "written": False}
    plan = plan_fill(closes, downloaded, required_days, extend_back)
    plan.update(name=name, sources=sources, skipped=skipped, written=False)
    if apply and plan["add"]:
        originals = index_folder / "originals"
        originals.mkdir(exist_ok=True)
        if not (originals / target.name).exists():
            shutil.copy2(target, originals / target.name)
        target.write_text(written_lines(header, rows, plan["add"]), encoding="utf-8", newline="\n")
        plan["written"] = True
    return plan


def record_page(results: list, applied: bool) -> str:
    out = ["# Index gap fill", "",
           f"Made by `tools/fill_index_gaps.py` on {datetime.now():%Y-%m-%d %H:%M}. "
           + ("Gaps were **filled**." if applied else "**Check only: nothing was changed.**"), "",
           "Source: CSV files downloaded in the owner's browser (Claude in Chrome, owner approved, 1 and 2 Dec 2026) from NSE's Historical Index Data / Historical VIX pages. "
           "Only missing weekday NSE days were added; existing rows were not changed. Weekend special sessions "
           "are not required (owner decision, 1 Dec 2026). Volume of added rows is 0 (index volume is not used).", ""]
    for r in results:
        out += [f"## {r['name']}", ""]
        out += [f"- Source files: {', '.join(f'{n} (sha256 {h})' for n, h in r['sources']) or 'none found'}"]
        if r["largest_difference"] is not None:
            out += [f"- Agreement check: {r['shared']} shared days, largest close difference "
                    f"{r['largest_difference']:.3f}% (limit {AGREE_PERCENT}%)"]
        out += [f"- {'Added' if r['written'] else 'Would add'}: {len(r['add'])} "
                f"({', '.join(map(str, sorted(r['add']))) or 'none'})",
                f"- Still missing: {len(r['still_missing'])} ({', '.join(map(str, r['still_missing'])) or 'none'})",
                f"- Broken rows in the download, not used: {len(r['skipped'])}"] + [f"  - {s}" for s in r["skipped"]] + [""]
    return "\n".join(out)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[3])
    parser.add_argument("--apply", action="store_true", help="write the filled files (default: check only)")
    parser.add_argument("--extend-back", action="store_true",
                        help="also add NSE days before the first saved day (back to the first NSE daily file)")
    args = parser.parse_args(argv)
    required = index_trading_days(NSE_FOLDER)
    results = []
    for name in NAMES:
        try:
            results.append(fill_one(name, required, apply=args.apply, extend_back=args.extend_back))
        except FillError as error:
            print(f"{name}: NOT FILLED. {error}")
            return 1
    page = record_page(results, args.apply)
    if args.apply:
        RECORD.write_text(page, encoding="utf-8", newline="\n")
    print(page)
    if not args.apply:
        print("Check only. Run again with --apply to fill.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
