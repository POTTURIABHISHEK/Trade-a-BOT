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
from live_ipos import key_of                                              # noqa: E402

IPO_DATA = ROOT / "data" / "ipo"
SETTINGS = ROOT / "config" / "ipo_sources.toml"
INDIA = timezone(timedelta(hours=5, minutes=30))
HOME = "https://ipoindex.in/"
MOST_PAGE_BYTES = 3_000_000


class RefreshError(Exception):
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
        if not ipos:
            raise RefreshError(f"no saved ipoindex pages found in {inbox}. Save https://ipoindex.in/ and each "
                               "IPO's page there (Chrome: Ctrl+S), then press Refresh again")
        live, made = [], 0
        for folder, facts in sorted(ipos.items()):
            if facts.get("status") == "Listed":
                continue
            facts["source"] = f"ipoindex.in page saved {facts['saved_on']}"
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
                         "folder": folder, "detailPage": facts["detail_page"]})
        (base / "live_list.json").write_text(json.dumps({
            "fetchedAt": newest.isoformat(timespec="seconds"), "source": "ipoindex.in pages saved by the owner",
            "ipos": live}, indent=1), encoding="utf-8")
        without = [i["company"] for i in live if not i["detailPage"]]
        message = f"{len(live)} IPOs read from saved pages; {made} scored by code rules."
        if without:
            message += f" Save the IPO's own page for a fuller score: {', '.join(without)}."
        state("done", message)
        say(message)
        return 0
    except (RefreshError, OSError, ValueError, tomllib.TOMLDecodeError) as problem:
        state("failed", str(problem))
        say(f"STOPPED: {problem}")
        return 1


if __name__ == "__main__":
    sys.exit(refresh())
