"""
check_authenticity.py

WHAT IT DOES : Says whether a web address is an authorised source (official or major press, from
               config/authorised_sources.toml) and whether a set of sources makes a point AUTHENTIC: at least one
               official source, or at least two different press outlets.
WHY NEEDED   : Rumours must never cause a decision. Owner (3 Dec 2026): Gemini must use authorised data only.
CHANGE IT    : the lists in config/authorised_sources.toml.
BUILD STAGE  : 7 (News and AI)
STATUS       : BUILT (3 Dec 2026), tested.
"""
import re
import tomllib
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[3]
LIST_FILE = ROOT / "config" / "authorised_sources.toml"
_URL = re.compile(r"https?://[^\s\"'<>)\]]+", re.I)


def load(path: Path = LIST_FILE) -> dict:
    found = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    return {kind: tuple(d.lower().strip(".") for d in found.get(kind, []) if isinstance(d, str) and d.strip())
            for kind in ("official", "press")}


def host_of(source: str) -> str:
    """'https://www.nseindia.com/x' -> 'nseindia.com'; a bare domain such as 'nseindia.com' stays as it is."""
    text = str(source).strip().lower()
    found = _URL.search(text)
    host = urlsplit(found.group(0)).hostname if found else (text if re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", text)
                                                            else "")
    host = host or ""
    return host[4:] if host.startswith("www.") else host


def site_of(host: str, lists: dict) -> tuple:
    """(kind, listed site) for an authorised host, else (None, '')."""
    for kind in ("official", "press"):
        for site in lists[kind]:
            if host == site or host.endswith("." + site):
                return kind, site
    return None, ""


def kind_of(source: str, lists: dict | None = None) -> str | None:
    """'official', 'press' or None (not authorised, or not a web address)."""
    return site_of(host_of(source), lists or load())[0]


def keep_authorised(sources, lists: dict | None = None, searched=None, supplied=()) -> list:
    """Only the authorised web addresses. When `searched` (sites Google Search read) is known, a cited site must also
    have been searched or supplied by us: a source the AI did not read is treated as invented."""
    lists = lists or load()
    seen = {site_of(host_of(s), lists)[1] for s in list(searched or []) + list(supplied)} - {""}
    out = []
    for s in sources if isinstance(sources, list) else []:
        if not isinstance(s, str):
            continue
        found = _URL.search(s)
        kind, site = site_of(host_of(s), lists)
        if found and kind and (searched is None or site in seen) and found.group(0) not in out:
            out.append(found.group(0)[:300])
    return out


def is_authentic(sources, lists: dict | None = None) -> tuple:
    """(True/False, why). Authentic = one official source, or two different press outlets."""
    lists = lists or load()
    official, press = set(), set()
    for s in sources or []:
        kind, site = site_of(host_of(s), lists)
        (official if kind == "official" else press if kind == "press" else set()).add(site)
    if official:
        return True, f"official source ({', '.join(sorted(official))})"
    if len(press) >= 2:
        return True, f"{len(press)} press outlets ({', '.join(sorted(press))})"
    return False, ("only one press outlet" if press else "no authorised source")
