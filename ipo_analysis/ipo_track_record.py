"""
ipo_track_record.py

WHAT IT DOES : Keeps score of the tool's own IPO verdicts. While an IPO is closed but not yet listed, it records the
               panel's last verdict (rating, APPLY or AVOID, points). On the listing day it finds the share in NSE's
               official daily file (bhavcopy, saved by tools/download_nse_daily.py) by company name and records the
               opening and closing price against the issue price (top of the price band). Saves
               data/ipo/track_record.json; the New IPOs screen shows it as "How past verdicts did".
WHY NEEDED   : Owner (3 Dec 2026): close the gaps. Without a record nobody can tell whether APPLY verdicts really did
               better than AVOID ones, and the scoring limits can never be checked.
CHANGE IT    : when NSE changes its daily file (tools/download_nse_daily.py); rules in docs/IPO_ANALYSIS_PLAN.md
               section 11.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (3 Dec 2026), tested with made-up NSE files. A verdict is frozen once its listing is found.
               Shares listed only on BSE are not in NSE's file and stay "not found".
"""
import csv
import io
import json
import re
import sys
import zipfile
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sebi_filings                                                       # noqa: E402

NSE_RAW = ROOT / "data" / "daily_prices" / "nse_downloads"
RECORD_NAME = "track_record.json"
SHARE_SERIES = {"EQ", "BE", "BZ", "SM", "ST"}       # main board and SME
GIVE_UP_DAYS = 7                                     # after this, a listing not found in NSE's files is "not found"


def issue_price(band: str):
    """The top of the price band in rupees: 'Rs 163 - Rs 172' -> 172.0; None when unknown."""
    numbers = [float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*(?:\.\d+)?", str(band or ""))]
    return max(numbers) if numbers else None


def _words(name: str) -> list[str]:
    return [w.rstrip("s") for w in sebi_filings.name_key(name).split()]


def listing_row(company: str, day: date, raw_folder: Path = NSE_RAW) -> dict | None:
    """The company's row in NSE's bhavcopy for `day`, or None (no file yet, or not listed on NSE)."""
    path = raw_folder / f"{day:%Y%m%d}_bhav.csv.zip"
    if not path.is_file():
        return None
    with zipfile.ZipFile(path) as z:
        text = z.read(z.namelist()[0]).decode("utf-8-sig")
    want = _words(company)
    for row in csv.DictReader(io.StringIO(text)):
        if row.get("SctySrs", "").strip() in SHARE_SERIES and want and _words(row.get("FinInstrmNm", "")) == want:
            try:
                return {"symbol": row["TckrSymb"].strip(), "series": row["SctySrs"].strip(),
                        "open": float(row["OpnPric"]), "close": float(row["ClsPric"]),
                        "high": float(row["HghPric"]), "low": float(row["LwPric"])}
            except (KeyError, ValueError):
                return None
    return None


def update(ratings: list[dict], base: Path, today: date, raw_folder: Path = NSE_RAW) -> dict:
    """Records verdicts of closed IPOs and fills in listing results. Returns the whole record."""
    path = base / RECORD_NAME
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        record = {}
    entries = record.get("ipos", {}) if isinstance(record.get("ipos"), dict) else {}
    for r in ratings:
        if r.get("status") != "Closed" or not r.get("inLiveList"):
            continue
        old = entries.get(r["folder"], {})
        if old.get("listing"):                       # frozen: the result is known
            continue
        entries[r["folder"]] = {**old, "company": r["company"], "board": r["board"], "priceBand": r["priceBand"],
                                "issuePrice": issue_price(r["priceBand"]), "listingDate": r.get("listingDate", ""),
                                "rating": r["rating"], "decision": r["decision"], "state": r["state"],
                                "total": r["total"], "assessed": r["assessed"], "scoredBy": r["scoredBy"],
                                "verdictAt": r.get("scoredOn", "") or today.isoformat()}
    for folder, e in entries.items():
        if e.get("listing") or not e.get("listingDate"):
            continue
        try:
            day = date.fromisoformat(e["listingDate"])
        except ValueError:
            continue
        if day > today:
            continue
        row = listing_row(e["company"], day, raw_folder)
        price = e.get("issuePrice")
        if row and price:
            e["listing"] = {**row, "day": day.isoformat(),
                            "openGainPercent": round((row["open"] / price - 1) * 100, 2),
                            "closeGainPercent": round((row["close"] / price - 1) * 100, 2),
                            "source": f"NSE bhavcopy {day:%d %b %Y}"}
            e.pop("problem", None)
        elif today - day > timedelta(days=GIVE_UP_DAYS):
            e["problem"] = "not found in NSE's daily files (listed on BSE only, or a different name)"
        else:
            e["problem"] = "waiting for NSE's file for the listing day"
    record = {"ipos": entries, "summary": summary(entries)}
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(record, indent=1), encoding="utf-8")
    temporary.replace(path)
    return record


def summary(entries: dict) -> dict:
    """Average listing-day close gain for APPLY and for AVOID verdicts, with how many listings each rests on."""
    out = {}
    for decision in ("APPLY", "AVOID"):
        gains = [e["listing"]["closeGainPercent"] for e in entries.values()
                 if e.get("decision") == decision and e.get("listing")]
        out[decision] = {"count": len(gains),
                         "averageCloseGainPercent": round(sum(gains) / len(gains), 2) if gains else None,
                         "listedAboveIssue": sum(1 for g in gains if g > 0)}
    return out


def load(base: Path) -> dict:
    try:
        found = json.loads((base / RECORD_NAME).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"ipos": {}, "summary": summary({})}
    return found if isinstance(found, dict) else {"ipos": {}, "summary": summary({})}
