"""
live_ipos.py

WHAT IT DOES : Asks Gemini (Google Gemini API, with Google Search, authorised sites only) which Indian IPOs are
               open now, opening soon, or just closed, then has it draft each one's 100-point scorecard. Saves the list to data/ipo/live_list.json
               and each draft to data/ipo/<company>/ai_scorecard.json, then rates everything for the dashboard.
WHY NEEDED   : The owner wants the New IPOs panel to show live IPOs, which to apply for, with a score and reasons.
               Claude is used for building the tool; Gemini is the AI inside it (owner, 3 Dec 2026).
CHANGE IT    : settings in config/ipo_live.toml; rules in docs/IPO_ANALYSIS_PLAN.md section 7.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (2 Dec 2026); moved from OpenAI to Gemini 3 Dec 2026, tested with a pretend Gemini.
RUN          : python -I ipo_analysis/live_ipos.py           (or the Refresh button on the New IPOs screen)
               python -I ipo_analysis/live_ipos.py --if-stale (only when the list is older than refresh_hours)

What Gemini sends back is untrusted: only known fields are kept, every score is checked against its limit, and a
score whose source is not an authorised site (config/authorised_sources.toml) that Google Search really read counts
as not scored. A scorecard.toml written by the owner (or with Claude) always wins over a Gemini draft. The tool
never applies for an IPO.
"""
import json
import re
import sys
import tomllib
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "src"))

import ipo_scorecard as sc                                                 # noqa: E402
from abhi_trader.ai import gemini_gateway as gemini                        # noqa: E402
from abhi_trader.news import check_authenticity as auth                    # noqa: E402

IPO_DATA = ROOT / "data" / "ipo"
SETTINGS = ROOT / "config" / "ipo_live.toml"
INDIA = timezone(timedelta(hours=5, minutes=30))
STATUSES = ("Open", "Upcoming", "Closed")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


LiveError = gemini.AiError          # anything that stops a refresh; the message is shown on the screen


def settings(path: Path = SETTINGS) -> dict:
    found = tomllib.loads(path.read_text(encoding="utf-8"))
    if "api_key" in found or not isinstance(found.get("model"), str) or not found["model"]:
        raise LiveError("config/ipo_live.toml must name a model and must never hold a key")
    return found


def key_of(name: str) -> str:
    """Folder name for a company: 'Monomark Engineering (India) Ltd' -> 'monomark_engineering'."""
    words = re.sub(r"[^a-z0-9 ]", " ", name.lower().replace("(india)", " ")).split()
    while words and words[-1] in ("ltd", "limited", "pvt", "private", "india", "co"):
        words.pop()
    return "_".join(words)[:60] or "unnamed"


read_key, json_in, Counter = gemini.read_key, gemini.json_in, gemini.Counter


# ---------------------------------------------------------------- the two questions
def sites() -> str:
    lists = auth.load()
    return (f"OFFICIAL: {', '.join(lists['official'])}\nMAJOR PRESS: {', '.join(lists['press'])}")


SOURCE_RULE = """Use Google Search and ONLY pages on these authorised sites (search with site:, e.g. site:nseindia.com).
Ignore every other site: no blogs, forums, social media, tips or grey-market sites. Every source must be the full
https address of the authorised page the fact is on."""


def list_prompt(today: str, cfg: dict) -> str:
    boards = "main-board and SME" if cfg.get("include_sme", True) else "main-board only (no SME)"
    return f"""Today is {today} in India. List every Indian IPO ({boards}) that is
(a) open for bidding today, (b) opens within the next {cfg.get('days_ahead', 14)} days, or (c) closed in the last
3 days and is not listed yet.
{SOURCE_RULE}
{sites()}
Never invent a figure: leave it empty ("" or 0) when not found.
Answer with JSON only, no other text:
{{"ipos": [{{"company": "", "board": "Mainboard or SME", "status": "Open or Upcoming or Closed",
"open_date": "YYYY-MM-DD", "close_date": "YYYY-MM-DD", "listing_date": "YYYY-MM-DD", "price_band": "Rs a to b",
"lot": 0, "issue_size_crore": 0, "subscription": "latest times subscribed by category with time, or empty",
"sources": ["url"]}}]}}"""


def score_prompt(ipo: dict, today: str) -> str:
    metrics = "\n".join(f"- {key}: {label} (0 to {most}) [{group}]"
                        for key, (group, label, most) in sc.METRICS.items())
    flags = "\n".join(f"- {key}: {level}: {text}" for key, (level, text) in sc.RED_FLAGS.items())
    return f"""Today is {today} in India. You are a strict, sceptical IPO analyst for an Indian retail
investor whose objective is both listing gain and long-term holding.
IPO: {ipo['company']} ({ipo['board']}), price band {ipo['price_band'] or 'unknown'}, bidding
{ipo['open_date'] or '?'} to {ipo['close_date'] or '?'}.
Find the facts in the RHP or DRHP (SEBI, NSE, BSE), the exchanges' subscription data, and authorised press.
{SOURCE_RULE}
{sites()}
Score every metric below. Rules:
- Score only from a fact you found on an authorised site. Each score needs a short note with the figure, and its
  source: the full https address (plus RHP page if known). If you cannot find it on an authorised site, leave the
  metric out: it then counts as not scored. Never guess.
- Be conservative: full marks only when clearly strong. Compare P/E and EV/EBITDA with listed peers in the RHP.
- Grey market premium (GMP) is unofficial and not on an authorised site: leave it out.
- List every red flag that applies, using only the names given.
Metrics:
{metrics}
Red flags:
{flags}
Answer with JSON only, no other text:
{{"summary": "2 or 3 plain sentences: what the company does and the main reasons for the score",
"red_flags": ["name"], "scores": {{"metric_key": {{"score": 0, "note": "", "source": ""}}}},
"sources": ["url"]}}"""


def _text(value, most=200) -> str:
    return value.strip()[:most] if isinstance(value, str) else ""


def clean_ipo(raw, lists: dict | None = None, searched=None) -> dict | None:
    """Keeps only known fields with the right kind of value, and only authorised sources. None when there is no
    company or status."""
    lists = lists or auth.load()
    if not isinstance(raw, dict):
        return None
    company, status = _text(raw.get("company"), 120), _text(raw.get("status"), 20).capitalize()
    if not company or status not in STATUSES:
        return None
    number = lambda v: v if type(v) in (int, float) and v == v and 0 < v < 1e7 else None
    day = lambda v: v if isinstance(v, str) and DATE.fullmatch(v) else ""
    return {"company": company, "board": "SME" if "sme" in _text(raw.get("board")).lower() else "Mainboard",
            "status": status, "open_date": day(raw.get("open_date")), "close_date": day(raw.get("close_date")),
            "listing_date": day(raw.get("listing_date")), "price_band": _text(raw.get("price_band"), 40),
            "lot": int(raw["lot"]) if number(raw.get("lot")) else 0,
            "issue_size_crore": number(raw.get("issue_size_crore")) or 0,
            "subscription": _text(raw.get("subscription"), 300),
            "sources": auth.keep_authorised(raw.get("sources"), lists, searched)[:6],
            "folder": key_of(company)}


def clean_card(raw: dict, ipo: dict, model: str, now: str, lists: dict | None = None, searched=None) -> dict:
    """A score keeps its source only when it is an authorised site Google Search really read; otherwise the source is
    emptied, and a score without a source counts as not scored (ipo_scorecard.py)."""
    lists = lists or auth.load()
    scores = raw.get("scores") if isinstance(raw.get("scores"), dict) else {}
    kept = {}
    for key in sc.METRICS:
        entry = scores.get(key)
        if isinstance(entry, dict):
            good = auth.keep_authorised([_text(entry.get("source"), 300)], lists, searched)
            note = _text(entry.get("note"), 300)
            kept[key] = {"score": entry.get("score"), "source": good[0] if good else "",
                         "note": note if good else f"{note} (not scored: source is not an authorised site)".strip()}
    flags = [f for f in raw.get("red_flags", []) if isinstance(f, str)][:20] \
        if isinstance(raw.get("red_flags"), list) else []
    sources = auth.keep_authorised(raw.get("sources"), lists, searched)[:10]
    return {**{k: ipo[k] for k in ("company", "board", "status", "price_band", "lot", "open_date", "close_date",
                                   "listing_date", "issue_size_crore")},
            "objective": "both", "scored_on": now[:10], "summary": _text(raw.get("summary"), 600),
            "red_flags": flags, "scores": kept, "sources": sources or ipo["sources"],
            "scored_by": f"Gemini draft ({model})", "drafted_at": now}


def needs_draft(folder: Path, ipo: dict, now: datetime, cfg: dict) -> bool:
    if (folder / "scorecard.toml").exists():          # the owner's own card wins; no money spent
        return False
    try:
        old = json.loads((folder / "ai_scorecard.json").read_text(encoding="utf-8"))
        made = datetime.fromisoformat(old["drafted_at"])
    except (OSError, ValueError, KeyError, TypeError):
        return True
    hours = (now - made).total_seconds() / 3600
    return ipo["status"] == "Open" and hours >= cfg.get("rescore_open_hours", 12)


def write_state(base: Path, state: str, message: str, now: str):
    (base / "refresh_state.json").write_text(json.dumps({"state": state, "message": message, "at": now}),
                                             encoding="utf-8")
    sc.build(base, say=lambda *_: None)


def refresh(base: Path = IPO_DATA, ask=None, cfg: dict | None = None, now: datetime | None = None,
            say=print) -> int:
    base.mkdir(parents=True, exist_ok=True)
    now = now or datetime.now(INDIA)
    stamp = now.isoformat(timespec="seconds")
    try:
        cfg = cfg or settings()
        if ask is None:
            key = read_key()
            if not key:
                raise LiveError(f"no Gemini key: add {gemini.KEY_NAME}=... to the .env file in the project folder")
            ask = gemini.Asker(key, cfg["model"], int(cfg.get("deadline_seconds", 120)))
        lists = auth.load()
        counter = Counter(base / "ai_requests.json", int(cfg.get("stop_at_requests_per_day", 40)),
                          now.date().isoformat())
        write_state(base, "running", "Asking Gemini for open and coming IPOs...", stamp)
        counter.use()
        found = json_in(ask(list_prompt(now.date().isoformat(), cfg))).get("ipos", [])
        searched = getattr(ask, "searched", None)
        ipos = [i for i in (clean_ipo(r, lists, searched) for r in (found if isinstance(found, list) else [])) if i]
        (base / "live_list.json").write_text(json.dumps({"fetchedAt": stamp, "ipos": ipos}, indent=1),
                                             encoding="utf-8")
        say(f"Found {len(ipos)} IPOs.")
        drafted, failed = 0, []
        for ipo in sorted(ipos, key=lambda i: STATUSES.index(i["status"])):
            folder = base / ipo["folder"]
            if drafted >= int(cfg.get("most_scored_per_refresh", 8)) or not needs_draft(folder, ipo, now, cfg):
                continue
            write_state(base, "running", f"Gemini is scoring {ipo['company']}...", stamp)
            try:
                counter.use()
                answer = json_in(ask(score_prompt(ipo, now.date().isoformat())))
                card = clean_card(answer, ipo, cfg["model"], stamp, lists, getattr(ask, "searched", None))
            except LiveError as problem:
                if "requests already made today" in str(problem):
                    raise
                failed.append(f"{ipo['company']}: {problem}")
                continue
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "ai_scorecard.json").write_text(json.dumps(card, indent=1), encoding="utf-8")
            drafted += 1
            say(f"Scored {ipo['company']}.")
        message = f"{len(ipos)} IPOs found; {drafted} scored by Gemini"
        message += ("; not scored: " + " | ".join(failed)) if failed else ""
        write_state(base, "done", message, datetime.now(INDIA).isoformat(timespec="seconds"))
        say(message)
        return 0
    except (LiveError, OSError, tomllib.TOMLDecodeError) as problem:
        write_state(base, "failed", str(problem), datetime.now(INDIA).isoformat(timespec="seconds"))
        say(f"STOPPED: {problem}")
        return 1


def is_stale(base: Path = IPO_DATA, cfg: dict | None = None, now: datetime | None = None) -> bool:
    try:
        cfg = cfg or settings()
        fetched = json.loads((base / "live_list.json").read_text(encoding="utf-8"))["fetchedAt"]
        age = (now or datetime.now(INDIA)) - datetime.fromisoformat(fetched)
        return age.total_seconds() >= 3600 * float(cfg.get("refresh_hours", 6))
    except (OSError, ValueError, KeyError, TypeError, LiveError, tomllib.TOMLDecodeError):
        return True


if __name__ == "__main__":
    if "--if-stale" in sys.argv[1:] and not is_stale():
        print("The live IPO list is recent; nothing fetched.")
        sys.exit(0)
    sys.exit(refresh())
