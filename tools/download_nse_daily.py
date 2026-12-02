"""
download_nse_daily.py

WHAT IT DOES : Downloads NSE's free end-of-day files for every weekday after the newest saved day: the share
               "bhavcopy" (all EQ, BE and BZ shares) and the index closes (NIFTY 50, India VIX). Keeps each download
               unchanged in data/daily_prices/nse_downloads/, writes the day in the project's own format to
               data/daily_prices/nse_official_daily_files/YYYYMMDD.csv and adds the NIFTY and VIX rows.
WHY NEEDED   : Owner (2 Dec 2026): long-term paper trading needs new daily prices, and the project had no downloader.
CHANGE IT    : when NSE changes its file names or columns (URLS, BHAV_COLUMNS below).
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT, tested with made-up NSE files. Reads NSE's public archive only: no login, no broker, no orders.
RUN          : python -I tools/download_nse_daily.py            (downloads missing days up to the last finished day)
               python -I tools/download_nse_daily.py --check    (lists the days it would fetch, connects to nothing)

Safety:
  - an existing day file or index row is never changed; days are only added;
  - a download is refused (nothing written) if its trade date is wrong, it has fewer than MIN_SHARES shares, a row
    is not a possible price, or fewer than AGREE_SHARE of shares' previous closes agree with our previous saved day;
  - a day NSE has not published (holiday, or not out yet) is listed and skipped;
  - the index files are copied once to index_sector_and_vix/originals_before_download/ before the first change;
  - the request carries a generic program name, no personal details; one request a second at most.
"""
import argparse
import csv
import hashlib
import io
import shutil
import sys
import time
import urllib.error
import urllib.request
import zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DAILY = ROOT / "data" / "daily_prices"
NSE_FOLDER = DAILY / "nse_official_daily_files"
RAW = DAILY / "nse_downloads"
RECORD = RAW / "download_record.csv"
INDEX_FOLDER = DAILY / "index_sector_and_vix"
INDEX_BACKUP = INDEX_FOLDER / "originals_before_download"
INDEXES = {"Nifty 50": INDEX_FOLDER / "NIFTY.csv", "India VIX": INDEX_FOLDER / "INDIA_VIX.csv"}
URLS = {"bhav": "https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_{d:%Y%m%d}_F_0000.csv.zip",
        "index": "https://nsearchives.nseindia.com/content/indices/ind_close_all_{d:%d%m%Y}.csv"}
AGENT = "Mozilla/5.0 (compatible; daily-file-reader/1)"     # generic; NSE refuses requests with no browser name
SERIES = ("EQ", "BE", "BZ")                                  # the series the saved files hold
BHAV_COLUMNS = ("TradDt", "TckrSymb", "SctySrs", "ISIN", "OpnPric", "HghPric", "LwPric", "ClsPric", "PrvsClsgPric",
                "TtlTradgVol", "TtlTrfVal")
OUT_COLUMNS = ("symbol", "series", "isin", "open", "high", "low", "close", "prevclose", "qty", "value")
MIN_SHARES, AGREE_SHARE, AGREE_GAP = 1500, 0.90, 0.005
READY_HOUR = 19                                             # NSE files are out by evening, India time
INDIA = timezone(timedelta(hours=5, minutes=30))
PAUSE = 1.0
LOOK_BACK_DAYS = 31                                         # fetch at most this many days back in one run


class NotPublished(Exception):
    pass


class Refused(Exception):
    pass


def send(url: str, timeout: float = 30.0) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as reply:
            return reply.read()
    except urllib.error.HTTPError as error:
        if error.code in (403, 404):
            raise NotPublished(f"NSE answered {error.code}") from error
        raise


# ---------- which days ----------

def newest_saved(folder: Path = NSE_FOLDER):
    days = sorted(p.stem for p in folder.glob("*.csv") if p.stem.isdigit() and len(p.stem) == 8)
    return datetime.strptime(days[-1], "%Y%m%d").date() if days else None


def days_to_get(newest, now: datetime) -> list:
    last = now.date() if now.hour >= READY_HOUR else now.date() - timedelta(days=1)
    first = max(newest + timedelta(days=1), last - timedelta(days=LOOK_BACK_DAYS))
    return [first + timedelta(days=k) for k in range((last - first).days + 1) if (first + timedelta(days=k)).weekday() < 5]


# ---------- shares ----------

def bhav_rows(raw_zip: bytes, day: date) -> list:
    """The day's EQ/BE/BZ rows in the project's format. Raises Refused when the file does not look right."""
    try:
        with zipfile.ZipFile(io.BytesIO(raw_zip)) as z:
            text = z.read(z.namelist()[0]).decode("utf-8-sig")
    except (zipfile.BadZipFile, IndexError) as error:
        raise Refused(f"not a readable zip ({error})") from error
    reader = csv.DictReader(io.StringIO(text))
    missing = [c for c in BHAV_COLUMNS if c not in (reader.fieldnames or [])]
    if missing:
        raise Refused(f"columns missing: {', '.join(missing)}")
    out = []
    for row in reader:
        if row["SctySrs"].strip() not in SERIES:
            continue
        if row["TradDt"].strip() != day.isoformat():
            raise Refused(f"trade date {row['TradDt']} is not {day}")
        try:
            o, h, lo, c, prev = (float(row[k]) for k in ("OpnPric", "HghPric", "LwPric", "ClsPric", "PrvsClsgPric"))
            qty, value = float(row["TtlTradgVol"]), float(row["TtlTrfVal"])
        except ValueError as error:
            raise Refused(f"{row['TckrSymb']}: unreadable number ({error})") from error
        if min(o, h, lo, c) <= 0 or not lo <= min(o, c) <= max(o, c) <= h:
            raise Refused(f"{row['TckrSymb']}: not a possible price row")
        out.append({"symbol": row["TckrSymb"].strip(), "series": row["SctySrs"].strip(), "isin": row["ISIN"].strip(),
                    "open": o, "high": h, "low": lo, "close": c, "prevclose": prev, "qty": int(qty), "value": value})
    if len(out) < MIN_SHARES:
        raise Refused(f"only {len(out)} shares (expected at least {MIN_SHARES})")
    return out


def previous_closes(folder: Path, before: date) -> dict:
    days = sorted(p for p in folder.glob("*.csv") if p.stem.isdigit() and len(p.stem) == 8 and p.stem < f"{before:%Y%m%d}")
    if not days:
        return {}
    with days[-1].open(encoding="utf-8", newline="") as f:
        return {(r["symbol"], r["series"]): float(r["close"]) for r in csv.DictReader(f)}


def agreement(rows: list, previous: dict):
    """Share of shares whose NSE previous close is within AGREE_GAP of our saved close (None when nothing to compare)."""
    pairs = [(r["prevclose"], previous[(r["symbol"], r["series"])]) for r in rows if (r["symbol"], r["series"]) in previous]
    if len(pairs) < 100:
        return None
    return sum(1 for a, b in pairs if b > 0 and abs(a / b - 1) <= AGREE_GAP) / len(pairs)


def write_day(rows: list, path: Path) -> None:
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=OUT_COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)


# ---------- indexes ----------

def index_rows(raw: bytes, day: date) -> dict:
    """{index name: 'YYYY-MM-DD,open,high,low,close,0.0'} for the indexes in INDEXES found in the file."""
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig", errors="replace")))
    out = {}
    for row in reader:
        name = (row.get("Index Name") or "").strip()
        if name.lower() not in {k.lower() for k in INDEXES}:
            continue
        key = next(k for k in INDEXES if k.lower() == name.lower())
        try:
            when = datetime.strptime(row["Index Date"].strip(), "%d-%m-%Y").date()
            o, h, lo, c = (float(row[k]) for k in ("Open Index Value", "High Index Value", "Low Index Value",
                                                    "Closing Index Value"))
        except (KeyError, ValueError):
            continue
        if when != day or min(o, h, lo, c) <= 0 or not lo <= min(o, c) <= max(o, c) <= h:
            continue
        out[key] = f"{day.isoformat()},{o},{h},{lo},{c},0.0"
    return out


def last_index_day(path: Path):
    lines = [x for x in path.read_text(encoding="utf-8-sig").splitlines() if x.strip()]
    return date.fromisoformat(lines[-1][:10]) if len(lines) > 1 else None


def add_index_row(path: Path, line: str, backup: Path = INDEX_BACKUP) -> bool:
    day = date.fromisoformat(line[:10])
    last = last_index_day(path)
    if last is not None and day <= last:
        return False                                          # never change or reorder saved rows
    backup.mkdir(parents=True, exist_ok=True)
    if not (backup / path.name).is_file():
        shutil.copy2(path, backup / path.name)
    text = path.read_text(encoding="utf-8-sig")
    path.write_text(text + ("" if text.endswith("\n") else "\n") + line + "\n", encoding="utf-8", newline="\n")
    return True


# ---------- one day ----------

def record(day: date, kind: str, raw: bytes | None, result: str, path: Path = RECORD) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.is_file()
    with path.open("a", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(["fetched_at", "day", "file", "sha256", "bytes", "result"])
        w.writerow([datetime.now(INDIA).isoformat(timespec="seconds"), day.isoformat(), kind,
                    hashlib.sha256(raw).hexdigest() if raw else "", len(raw) if raw else 0, result])


def get_day(day: date, fetch=send, nse_folder: Path = NSE_FOLDER, raw_folder: Path = RAW,
            indexes: dict = INDEXES, wait=time.sleep) -> str:
    target = nse_folder / f"{day:%Y%m%d}.csv"
    if target.is_file():
        return "already saved"
    try:
        raw = fetch(URLS["bhav"].format(d=day))
    except NotPublished as why:
        record(day, "bhav", None, f"not published: {why}", raw_folder / RECORD.name)
        return f"not published ({why}): holiday, or not out yet"
    raw_folder.mkdir(parents=True, exist_ok=True)
    (raw_folder / f"{day:%Y%m%d}_bhav.csv.zip").write_bytes(raw)
    try:
        rows = bhav_rows(raw, day)
        agree = agreement(rows, previous_closes(nse_folder, day))
        if agree is not None and agree < AGREE_SHARE:
            raise Refused(f"only {agree:.0%} of previous closes agree with our saved day")
    except Refused as why:
        record(day, "bhav", raw, f"refused: {why}", raw_folder / RECORD.name)
        return f"REFUSED, nothing written: {why}"
    write_day(rows, target)
    record(day, "bhav", raw, f"saved {len(rows)} shares", raw_folder / RECORD.name)
    said = f"saved {len(rows)} shares" + (f" ({agree:.0%} previous closes agree)" if agree is not None else "")
    wait(PAUSE)
    try:
        raw_i = fetch(URLS["index"].format(d=day))
    except NotPublished as why:
        record(day, "index", None, f"not published: {why}", raw_folder / RECORD.name)
        return said + f"; index closes not published ({why})"
    (raw_folder / f"{day:%Y%m%d}_indices.csv").write_bytes(raw_i)
    found = index_rows(raw_i, day)
    added = [name for name, line in found.items() if add_index_row(indexes[name], line)]
    record(day, "index", raw_i, "added " + (", ".join(added) or "nothing"), raw_folder / RECORD.name)
    missing = [n for n in indexes if n not in found]
    return said + f"; index rows added: {', '.join(added) or 'none'}" + (f" (not in file: {', '.join(missing)})" if missing else "")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("Safety:")[0], formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--check", action="store_true", help="list the days it would fetch; connect to nothing")
    args = ap.parse_args(argv)
    newest = newest_saved()
    if newest is None:
        print(f"No saved daily files in {NSE_FOLDER}")
        return 1
    days = days_to_get(newest, datetime.now(INDIA))
    print(f"Newest saved day: {newest}. Days to fetch: {', '.join(map(str, days)) or 'none'}")
    if args.check or not days:
        return 0
    for k, day in enumerate(days):
        if k:
            time.sleep(PAUSE)
        try:
            print(f"{day}: {get_day(day)}")
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            print(f"{day}: could not reach NSE ({error}); stopped. Run again later.")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
