"""
open_missing_pages.py

WHAT IT DOES : Opens, in your own browser, the ipoindex page of every IPO that has no page saved yet, so you can save
               each one with Ctrl+S into data/ipo/inbox. It reads nothing from the website itself.
WHY NEEDED   : Only IPOs whose own page is saved get a real score (owner, 2 Dec 2026: "only Monomark is scored").
               ipoindex.in's terms forbid automatic collection, so you save the pages; this saves you finding them.
CHANGE IT    : when you want more or fewer pages opened at once.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT. Opens browser tabs only; never downloads, never fetches.
RUN          : python -I ipo_analysis/open_missing_pages.py   (Save IPO Pages.bat runs it)
"""
import json
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RATINGS = ROOT / "data" / "ipo" / "ratings.json"
MOST_TABS = 15


def missing(ratings_file: Path | None = None) -> list[tuple[str, str]]:
    """(company, ipoindex link) for each IPO still waiting for its own page."""
    try:
        data = json.loads((ratings_file or RATINGS).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    out = []
    for ipo in data.get("ipos", []):
        if ipo.get("ownPageSaved") is not False or not str(ipo.get("scoredBy", "")).startswith("Code rules"):
            continue
        link = next((s for s in ipo.get("liveSources", []) + ipo.get("sources", [])
                     if isinstance(s, str) and s.startswith("https://ipoindex.in/")), "")
        if link:
            out.append((str(ipo.get("company") or ipo.get("folder")), link))
    return out


def main(opener=webbrowser.open, wait=time.sleep, say=print) -> int:
    todo = missing()
    if not todo:
        say("Every IPO in the list already has its page saved (or the list is empty: save https://ipoindex.in/ first).")
        opener("https://ipoindex.in/")
        return 0
    say(f"{len(todo)} IPO page(s) to save. In each tab: Ctrl+S, 'Webpage, HTML Only', save into data\\ipo\\inbox.")
    for company, link in todo[:MOST_TABS]:
        say(f"  {company}: {link}")
        opener(link)
        wait(0.4)
    if len(todo) > MOST_TABS:
        say(f"{len(todo) - MOST_TABS} more: run this again after saving these.")
    say("Then press Refresh on the New IPOs screen.")
    return len(todo)


if __name__ == "__main__":
    main()
