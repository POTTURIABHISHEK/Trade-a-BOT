"""
refresh_ipos.py

WHAT IT DOES : Brings the New IPOs panel up to date: reads the ipoindex pages saved in data/ipo/inbox (list pages and
               IPO pages), works out each IPO's facts, scores them by code rules (auto_score.py), and rates them all
               (ipo_scorecard.py). Fetches the pages itself only when config/ipo_sources.toml records ipoindex's
               written permission.
WHY NEEDED   : The owner wants live IPOs, which are open and which open soon, each with a score and APPLY or AVOID,
               without an AI key. ipoindex's terms forbid automated scraping without permission.
CHANGE IT    : settings in config/ipo_sources.toml; rules in docs/IPO_ANALYSIS_PLAN.md section 8.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (2 Dec 2026), checked on pages saved that day. Automatic fetching is built but OFF.
RUN          : python -I ipo_analysis/refresh_ipos.py      (or Refresh on the New IPOs screen)
"""
import json
import os
import sys
import time
import tomllib
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

import auto_score                                                         # noqa: E402
import ipo_scorecard as sc                                                # noqa: E402
import ipoindex_pages as pages                                            # noqa: E402
import ipo_news                                                           # noqa: E402
import offer_documents                                                    # noqa: E402
import sme_documents                                                      # noqa: E402
import sebi_filings                                                       # noqa: E402
import ipo_ai_review                                                      # noqa: E402
import ipo_track_record                                                   # noqa: E402
from live_ipos import key_of                                              # noqa: E402

IPO_DATA = ROOT / "data" / "ipo"
SETTINGS = ROOT / "config" / "ipo_sources.toml"
INDIA = timezone(timedelta(hours=5, minutes=30))
HOME = "https://ipoindex.in/"
MOST_PAGE_BYTES = 3_000_000


class RefreshError(Exception):
    pass


LOCK_NAME = "refresh.lock"
LOCK_STALE_MINUTES = 30          # a lock older than this was left by a refresh that died; it is taken over


def take_lock(base: Path) -> bool:
    """True when this refresh may run. Only one at a time: the dashboard's hourly refresh, the Refresh button and a
    refresh started by hand would otherwise read the same files and spend Gemini requests twice (3 Dec 2026)."""
    lock = base / LOCK_NAME
    for _ in range(2):
        try:
            handle = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(handle, json.dumps({"pid": os.getpid(), "at": time.time()}).encode())
            os.close(handle)
            return True
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime < LOCK_STALE_MINUTES * 60:
                    return False
                lock.unlink()
            except FileNotFoundError:
                pass
    return False


def drop_lock(base: Path):
    try:
        (base / LOCK_NAME).unlink()
    except FileNotFoundError:
        pass


def settings(path: Path = SETTINGS) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def may_fetch(cfg: dict) -> bool:
    return cfg.get("ipoindex_auto_fetch") is True and bool(str(cfg.get("ipoindex_permission", "")).strip())


def fetch_pages(inbox: Path, cfg: dict, opener=urllib.request.urlopen, wait=time.sleep, say=print) -> int:
    """Only with recorded permission. Saves the home page, then each listed IPO's own page, slowly."""
    if not may_fetch(cfg):
        return 0
    inbox.mkdir(parents=True, exist_ok=True)

    def get(link: str) -> str:
        if not link.startswith(HOME):
            raise RefreshError(f"refused a link outside ipoindex.in: {link[:80]}")
        request = urllib.request.Request(link, headers={"User-Agent": "ABHI-AI-Trader personal IPO panel"})
        with opener(request, timeout=30) as reply:
            return reply.read(MOST_PAGE_BYTES).decode("utf-8", "replace")

    home = get(HOME)
    (inbox / "fetched_home.html").write_text(home, encoding="utf-8")
    saved = 1
    for row in pages.parse_list_page(home, date.today())[: int(cfg.get("most_pages_per_refresh", 20))]:
        if row["status"] == "Listed" or not row["slug"]:
            continue
        wait(float(cfg.get("seconds_between_pages", 5)))
        (inbox / f"fetched_{row['slug']}.html").write_text(get(row["link"]), encoding="utf-8")
        saved += 1
    say(f"Fetched {saved} pages from ipoindex.in (permission: {cfg['ipoindex_permission']}).")
    return saved


def status_on(facts: dict, today: date) -> str:
    """Open, Upcoming, Closed or Listed on `today`, from the dates; the saved word only when dates are missing."""
    day = today.isoformat()
    if facts.get("status") == "Listed" or (facts.get("listing_date") and facts["listing_date"] <= day):
        return "Listed"
    if facts.get("open_date") and facts.get("close_date"):
        return "Upcoming" if day < facts["open_date"] else "Open" if day <= facts["close_date"] else "Closed"
    return facts.get("status", "")


def read_inbox(inbox: Path, today: date, keep_days: int) -> tuple:
    """(IPOs by folder, newest save time). The newest saved page wins for each IPO."""
    cards, details, newest = {}, {}, None
    files = sorted((p for p in inbox.glob("*.htm*") if p.is_file()), key=lambda p: p.stat().st_mtime)
    for path in files:
        saved = datetime.fromtimestamp(path.stat().st_mtime, INDIA)
        if (datetime.now(INDIA) - saved).days > keep_days:
            continue
        page = path.read_text(encoding="utf-8", errors="replace")
        kind = pages.kind_of(page)
        if kind == "list":
            for row in pages.parse_list_page(page, today):
                cards[key_of(row["company"])] = {**row, "saved": saved}
        elif kind == "ipo":
            facts = pages.parse_ipo_page(page, today)
            if facts.get("company"):
                details[key_of(facts["company"])] = {**facts, "saved": saved, "detail_page": True}
        else:
            continue
        newest = max(newest, saved) if newest else saved
    ipos = {}
    for folder in set(cards) | set(details):
        card, detail = cards.get(folder, {}), details.get(folder, {})
        # the detail page has more; the newer page's status and subscription are fresher
        merged = {**card, **detail} if detail.get("saved", 0) and (not card or detail["saved"] >= card["saved"]) \
            else {**detail, **card}
        merged["detail_page"] = bool(detail)
        merged["saved_on"] = max(x["saved"] for x in (card, detail) if x).strftime("%d %b %Y %H:%M")
        ipos[folder] = merged
    return ipos, newest


def refresh(base: Path = IPO_DATA, cfg: dict | None = None, today: date | None = None, fetcher=fetch_pages,
            say=print) -> int:
    base.mkdir(parents=True, exist_ok=True)
    if not take_lock(base):
        say("Another IPO refresh is already running; this one is skipped.")
        return 0
    try:
        return _refresh(base, cfg, today, fetcher, say)
    finally:
        drop_lock(base)


def _refresh(base: Path, cfg: dict | None, today: date | None, fetcher, say) -> int:
    today = today or datetime.now(INDIA).date()
    stamp = lambda: datetime.now(INDIA).isoformat(timespec="seconds")

    def state(word, message):
        (base / "refresh_state.json").write_text(json.dumps({"state": word, "message": message, "at": stamp()}),
                                                 encoding="utf-8")
        sc.build(base, say=lambda *_: None)

    try:
        cfg = cfg or settings()
        inbox = ROOT / cfg.get("inbox_folder", "data/ipo/inbox") if base == IPO_DATA else base / "inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        if may_fetch(cfg):
            state("running", "Fetching pages from ipoindex.in (with your recorded permission)...")
            fetcher(inbox, cfg, say=say)
        ipos, newest = read_inbox(inbox, today, int(cfg.get("keep_pages_days", 10)))
        for facts in ipos.values():                 # a page saved days ago: today's state comes from its dates
            facts["status"] = status_on(facts, today)
        # official figures from SEBI's filings (plan sections 9 and 10); a SEBI problem never stops the rest
        official, sebi_note, found_new = {}, "", 0
        if cfg.get("sebi_auto_fetch", False):
            state("running", "Reading SEBI's list of new IPOs and their official figures from sebi.gov.in...")
            try:
                rows = sebi_filings.listing()
                new = sebi_filings.discover(rows, ipos, base, today.isoformat(), key_of,
                                            float(cfg.get("sebi_seconds_between", 3)), say=say)
                ipos.update(new)
                found_new = len(new)
                official = sebi_filings.update({f: x for f, x in ipos.items() if x.get("status") != "Listed"}, base,
                                               float(cfg.get("sebi_seconds_between", 3)), say=say, rows=rows)
            except (sebi_filings.SebiError, OSError) as problem:
                sebi_note = f" SEBI could not be read this time ({problem})."
        if not ipos:
            raise RefreshError(f"no IPO found: SEBI could not be read and no ipoindex pages are saved in {inbox}. Save "
                               "https://ipoindex.in/ and each IPO's page there (Chrome: Ctrl+S), then press Refresh again")
        # news headlines for each IPO (plan section 10): reading only, never scored
        news_said = {}
        if cfg.get("ipo_news", False):
            state("running", "Reading the latest IPO news headlines...")
            news_said = ipo_news.update({f: x for f, x in ipos.items() if x.get("status") != "Listed"}, base, say=say)
        for folder, said in news_said.items():
            if said.get("price_band") and not ipos[folder].get("price_band"):
                ipos[folder]["price_band"] = said["price_band"]
                ipos[folder]["price_band_from"] = said["band_from"]
        # prospectus PDFs you saved yourself (SME issues are filed with NSE/BSE): the official document, read the same way
        saved = sebi_filings.from_saved_pdfs(inbox, {f: x for f, x in ipos.items() if x.get("status") != "Listed"},
                                             base, say=say)
        official.update({f: x for f, x in saved.items() if f not in official or not official[f].get("income_by_year")})
        # SME offer documents: found on the lead managers' pages or in the inbox, read by code (sme_documents.py)
        sme_live = {f: x for f, x in ipos.items() if x.get("status") != "Listed" and x.get("board") == "SME"}
        if sme_live:
            state("running", "Looking for SME offer documents and reading their figures...")
            try:
                sme_documents.fetch_new(sme_live, base, cfg, inbox, say=say)
                sme_documents.read_new(sme_live, base, today.isoformat(), say=say)
            except OSError as problem:
                say(f"  SME documents: stopped this time ({problem})")
        # figures copied from an SME's own offer document (RHP / Prospectus), page by page (offer_documents.py)
        copied = offer_documents.read_all({f: x for f, x in ipos.items() if x.get("status") != "Listed"}, base, say=say)
        official.update({f: x for f, x in copied.items() if f not in official or not official[f].get("income_by_year")})
        live, made = [], 0
        for folder, facts in sorted(ipos.items()):
            if facts.get("status") == "Listed":
                continue
            facts["source"] = ("SEBI list" if facts.get("found_on_sebi") else
                               f"ipoindex.in page saved {facts['saved_on']}")
            if folder in official:                  # the official filing wins for the company's own figures
                facts.update({k: v for k, v in official[folder].items() if k != "sebi_table" and v})
                facts["source"] = (f"prospectus PDF you saved ({facts['sebi_link'].split(': ', 1)[-1]})"
                                   if facts.get("document") == "saved prospectus"
                                   else facts["document_label"] if facts.get("document") == "offer document"
                                   else f"SEBI abridged prospectus filed {facts.get('sebi_filed_on', '')}")
                facts.update(sebi_filings.valuation(facts))
            made_card = auto_score.card(facts, today, facts["saved_on"])
            (base / folder).mkdir(exist_ok=True)
            (base / folder / "auto_scorecard.json").write_text(json.dumps(made_card, indent=1), encoding="utf-8")
            made += 1
            live.append({"company": facts.get("company", ""), "board": facts.get("board", ""),
                         "status": facts.get("status", ""), "open_date": facts.get("open_date", ""),
                         "close_date": facts.get("close_date", ""), "listing_date": facts.get("listing_date", ""),
                         "price_band": facts.get("price_band", ""), "lot": facts.get("lot") or 0,
                         "issue_size_crore": facts.get("issue_size_crore") or 0,
                         "subscription": made_card["subscription"], "sources": made_card["sources"],
                         "folder": folder, "detailPage": facts["detail_page"] or folder in official,
                         "sebiFiling": facts.get("sebi_link", ""), "foundOnSebi": bool(facts.get("found_on_sebi")),
                         "priceBandFrom": facts.get("price_band_from", "")})
        (base / "live_list.json").write_text(json.dumps({
            "fetchedAt": stamp(), "pagesSavedAt": newest.isoformat(timespec="seconds") if newest else "",
            "source": "SEBI list and filings, news headlines, and ipoindex.in pages saved by the owner",
            "ipos": live}, indent=1), encoding="utf-8")
        # Gemini reads each official document and checks the subscription and anchors (plan section 11)
        ai_note = ""
        if cfg.get("ai_review", False):
            state("running", "Gemini is reading the IPO documents (each score checked against a quote)...")
            try:                                    # Gemini is extra: a fault there never stops the refresh
                ai_note = ipo_ai_review.run_cards({f: x for f, x in ipos.items() if x.get("status") != "Listed"},
                                                  base, cfg, say=say)
                ipo_ai_review.run_explanations(base, cfg, say=say)
            except Exception as problem:            # noqa: BLE001 - reported on the screen, the rest goes on
                ai_note = f" Gemini step stopped ({type(problem).__name__}: {str(problem)[:150]})."
        # the panel's own past verdicts against the listing-day prices in NSE's official daily files
        try:
            record = ipo_track_record.update(sc.load_all(base)["ipos"], base, today)
        except Exception as problem:                # noqa: BLE001
            record = {"ipos": {}}
            ai_note += f" Track record not updated ({type(problem).__name__})."
        without = [i["company"] for i in live if not i["detailPage"]]
        message = (f"{len(live)} IPOs ({found_new} new from SEBI today); {made} scored by code rules; "
                   f"{sum(1 for i in live if i['sebiFiling'])} with official figures; news read for "
                   f"{len(news_said)}.{sebi_note}{ai_note} Verdicts on record: {len(record['ipos'])}.")
        if without:
            message += f" No page or SEBI filing yet (SME issues are not filed with SEBI): {', '.join(without)}."
        state("done", message)
        say(message)
        return 0
    except (RefreshError, OSError, ValueError, tomllib.TOMLDecodeError) as problem:
        state("failed", str(problem))
        say(f"STOPPED: {problem}")
        return 1
    except Exception as problem:                    # noqa: BLE001 - never leave the screen showing "running"
        state("failed", f"unexpected {type(problem).__name__}: {str(problem)[:200]}")
        say(f"STOPPED (unexpected): {type(problem).__name__}: {problem}")
        return 1


if __name__ == "__main__":
    sys.exit(refresh())
