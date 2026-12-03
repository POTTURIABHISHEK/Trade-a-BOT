"""
test_ipo_open_pages.py

WHAT IT DOES : Checks that Save IPO Pages opens exactly the IPOs still waiting for their own page, and nothing else.
WHY NEEDED   : Only IPOs with their page saved are scored; the opener must point at the right pages.
CHANGE IT    : when ipo_analysis/open_missing_pages.py changes.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT. No browser is opened and no website is contacted.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ipo_analysis"))
import open_missing_pages as pages                                          # noqa: E402


def test_only_ipos_without_their_page_are_opened(tmp_path, monkeypatch):
    ratings = tmp_path / "ratings.json"
    ratings.write_text(json.dumps({"ipos": [
        {"company": "A", "ownPageSaved": False, "scoredBy": "Code rules (x)", "liveSources": ["https://ipoindex.in/ipo/a/"], "sources": []},
        {"company": "B", "ownPageSaved": True, "scoredBy": "Code rules (x)", "liveSources": ["https://ipoindex.in/ipo/b/"], "sources": []},
        {"company": "C", "ownPageSaved": False, "scoredBy": "Owner (with Claude)", "liveSources": ["https://ipoindex.in/ipo/c/"], "sources": []},
        {"company": "D", "ownPageSaved": False, "scoredBy": "Code rules (x)", "liveSources": ["https://elsewhere.example/d"], "sources": []},
    ]}), encoding="utf-8")
    monkeypatch.setattr(pages, "RATINGS", ratings)
    opened = []
    assert pages.main(opener=opened.append, wait=lambda s: None, say=lambda s: None) == 1
    assert opened == ["https://ipoindex.in/ipo/a/"]


def test_no_ratings_file_opens_only_the_home_page(tmp_path, monkeypatch):
    monkeypatch.setattr(pages, "RATINGS", tmp_path / "none.json")
    opened = []
    assert pages.main(opener=opened.append, wait=lambda s: None, say=lambda s: None) == 0
    assert opened == ["https://ipoindex.in/"]
