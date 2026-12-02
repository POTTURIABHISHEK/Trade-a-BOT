"""
live_ipos.py

WHAT IT DOES : Asks ChatGPT (OpenAI API, with web search) which Indian IPOs are open now, opening soon, or just
               closed, then has it draft each one's 100-point scorecard. Saves the list to data/ipo/live_list.json
               and each draft to data/ipo/<company>/ai_scorecard.json, then rates everything for the dashboard.
WHY NEEDED   : The owner wants the New IPOs panel to show live IPOs, which to apply for, with a score and reasons.
               Claude is used for building the tool; ChatGPT is the AI inside it (docs/ARCHITECTURE.md).
CHANGE IT    : settings in config/ipo_live.toml; rules in docs/IPO_ANALYSIS_PLAN.md section 7.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (2 Dec 2026), tested with a pretend OpenAI. Not yet run against the real API.
RUN          : python -I ipo_analysis/live_ipos.py           (or the Refresh button on the New IPOs screen)
               python -I ipo_analysis/live_ipos.py --if-stale (only when the list is older than refresh_hours)

What ChatGPT sends back is untrusted: only known fields are kept, every score is checked against its limit, and a
score without a source counts as not scored. A scorecard.toml written by the owner (or with Claude) always wins over
a ChatGPT draft. The tool never applies for an IPO.
"""
import json
import re
import sys
import tomllib
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

import ipo_scorecard as sc                                                 # noqa: E402

IPO_DATA = ROOT / "data" / "ipo"
SETTINGS = ROOT / "config" / "ipo_live.toml"
ENV_FILE = ROOT / ".env"
OPENAI_URL = "https://api.openai.com/v1/responses"
INDIA = timezone(timedelta(hours=5, minutes=30))
STATUSES = ("Open", "Upcoming", "Closed")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


class LiveError(Exception):
    """Anything that stops a refresh; the message is shown on the screen."""


def settings(path: Path = SETTINGS) -> dict:
    found = tomllib.loads(path.read_text(encoding="utf-8"))
    if "api_key" in found or not isinstance(found.get("model"), str) or not found["model"]:
        raise LiveError("config/ipo_live.toml must name a model and must never hold a key")
    return found


def read_key(env_file: Path = ENV_FILE) -> str | None:
    try:
        lines = env_file.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError):
        return None
    for line in lines:
        name, found, value = line.partition("=")
        if found and name.strip() == "OPENAI_API_KEY":
            return value.strip().strip("\"'") or None
    return None


def key_of(name: str) -> str:
    """Folder name for a company: 'Monomark Engineering (India) Ltd' -> 'monomark_engineering'."""
    words = re.sub(r"[^a-z0-9 ]", " ", name.lower().replace("(india)", " ")).split()
    while words and words[-1] in ("ltd", "limited", "pvt", "private", "india", "co"):
        words.pop()
    return "_".join(words)[:60] or "unnamed"


# ---------------------------------------------------------------- talking to OpenAI
def openai_asker(key: str, model: str, seconds: int, opener=urllib.request.urlopen):
    """A function prompt -> reply text. Uses the Responses API with the web_search tool."""
    def ask(prompt: str) -> str:
        body = json.dumps({"model": model, "tools": [{"type": "web_search"}], "input": prompt}).encode()
        request = urllib.request.Request(OPENAI_URL, data=body, method="POST", headers={
            "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        try:
            with opener(request, timeout=seconds) as reply:
                data = json.loads(reply.read())
        except urllib.error.HTTPError as problem:
            detail = ""
            try:
                detail = json.loads(problem.read()).get("error", {}).get("message", "")
            except (ValueError, AttributeError, OSError):
                pass
            raise LiveError(f"OpenAI refused the request ({problem.code}) {detail[:200]}") from None
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as problem:
            raise LiveError(f"OpenAI did not answer in time or could not be reached ({problem})") from None
        text = "".join(part.get("text", "") for item in data.get("output", []) if item.get("type") == "message"
                       for part in item.get("content", []) if part.get("type") == "output_text")
        if not text:
            raise LiveError(f"OpenAI gave no answer (status {data.get('status', 'unknown')})")
        return text
    return ask


def json_in(text: str) -> dict:
    start, end = text.find("{"), text.rfind("}")
    try:
        found = json.loads(text[start:end + 1]) if 0 <= start < end else None
    except ValueError:
        found = None
    if not isinstance(found, dict):
        raise LiveError("ChatGPT's answer was not in the asked format")
    return found


class Counter:
    """Requests made today, kept in a file, so a fault cannot keep calling (and paying)."""

    def __init__(self, path: Path, limit: int, today: str):
        self.path, self.limit, self.today = path, limit, today
        try:
            saved = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            saved = {}
        self.count = saved.get("count", 0) if saved.get("day") == today else 0

    def use(self):
        if self.count >= self.limit:
            raise LiveError(f"stopped: {self.limit} OpenAI requests already made today (config/ipo_live.toml)")
        self.count += 1
        self.path.write_text(json.dumps({"day": self.today, "count": self.count}), encoding="utf-8")


# ---------------------------------------------------------------- the two questions
def list_prompt(today: str, cfg: dict) -> str:
    boards = "main-board and SME" if cfg.get("include_sme", True) else "main-board only (no SME)"
    return f"""Today is {today} in India. Use web search. List every Indian IPO ({boards}) that is
(a) open for bidding today, (b) opens within the next {cfg.get('days_ahead', 14)} days, or (c) closed in the last
3 days and is not listed yet. Prefer NSE, BSE, SEBI and the company's RHP; use other sites only when needed.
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
    return f"""Today is {today} in India. Use web search. You are a strict, sceptical IPO analyst for an Indian retail
investor whose objective is both listing gain and long-term holding.
IPO: {ipo['company']} ({ipo['board']}), price band {ipo['price_band'] or 'unknown'}, bidding
{ipo['open_date'] or '?'} to {ipo['close_date'] or '?'}.
Find the facts in the RHP or DRHP (SEBI, NSE, BSE), the exchanges' subscription data, and reliable news.
Score every metric below. Rules:
- Score only from a fact you found. Each score needs a short note with the figure, and a source (URL, plus RHP page
  if known). If you cannot find it, leave the metric out: it then counts as not scored. Never guess.
- Be conservative: full marks only when clearly strong. Compare P/E and EV/EBITDA with listed peers in the RHP.
- Grey market premium (GMP) is unofficial: note it as such.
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


def clean_ipo(raw) -> dict | None:
    """Keeps only known fields with the right kind of value. None when there is no company or status."""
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
            "sources": [_text(s, 300) for s in raw.get("sources", []) if isinstance(s, str)][:6],
            "folder": key_of(company)}


def clean_card(raw: dict, ipo: dict, model: str, now: str) -> dict:
    scores = raw.get("scores") if isinstance(raw.get("scores"), dict) else {}
    kept = {}
    for key in sc.METRICS:
        entry = scores.get(key)
        if isinstance(entry, dict):
            kept[key] = {"score": entry.get("score"), "note": _text(entry.get("note"), 300),
                         "source": _text(entry.get("source"), 300)}
    flags = [f for f in raw.get("red_flags", []) if isinstance(f, str)][:20] \
        if isinstance(raw.get("red_flags"), list) else []
    sources = [_text(s, 300) for s in raw.get("sources", []) if isinstance(s, str)][:10] \
        if isinstance(raw.get("sources"), list) else []
    return {**{k: ipo[k] for k in ("company", "board", "status", "price_band", "lot", "open_date", "close_date",
                                   "listing_date", "issue_size_crore")},
            "objective": "both", "scored_on": now[:10], "summary": _text(raw.get("summary"), 600),
            "red_flags": flags, "scores": kept, "sources": sources or ipo["sources"],
            "scored_by": f"ChatGPT draft ({model})", "drafted_at": now}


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
                raise LiveError("no OpenAI key: add OPENAI_API_KEY=... to the .env file in the project folder")
            ask = openai_asker(key, cfg["model"], int(cfg.get("deadline_seconds", 240)))
        counter = Counter(base / "ai_requests.json", int(cfg.get("stop_at_requests_per_day", 40)),
                          now.date().isoformat())
        write_state(base, "running", "Asking ChatGPT for open and coming IPOs...", stamp)
        counter.use()
        found = json_in(ask(list_prompt(now.date().isoformat(), cfg))).get("ipos", [])
        ipos = [i for i in (clean_ipo(r) for r in (found if isinstance(found, list) else [])) if i]
        (base / "live_list.json").write_text(json.dumps({"fetchedAt": stamp, "ipos": ipos}, indent=1),
                                             encoding="utf-8")
        say(f"Found {len(ipos)} IPOs.")
        drafted, failed = 0, []
        for ipo in sorted(ipos, key=lambda i: STATUSES.index(i["status"])):
            folder = base / ipo["folder"]
            if drafted >= int(cfg.get("most_scored_per_refresh", 8)) or not needs_draft(folder, ipo, now, cfg):
                continue
            write_state(base, "running", f"ChatGPT is scoring {ipo['company']}...", stamp)
            try:
                counter.use()
                card = clean_card(json_in(ask(score_prompt(ipo, now.date().isoformat()))), ipo, cfg["model"],
                                  stamp)
            except LiveError as problem:
                if "requests already made today" in str(problem):
                    raise
                failed.append(f"{ipo['company']}: {problem}")
                continue
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "ai_scorecard.json").write_text(json.dumps(card, indent=1), encoding="utf-8")
            drafted += 1
            say(f"Scored {ipo['company']}.")
        message = f"{len(ipos)} IPOs found; {drafted} scored by ChatGPT"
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
