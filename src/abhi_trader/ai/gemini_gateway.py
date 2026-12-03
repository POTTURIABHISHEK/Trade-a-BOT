"""
gemini_gateway.py

WHAT IT DOES : The only door to the AI service (Google Gemini). Sends one question with Google Search switched on,
               within a time limit, counts the requests made today (and stops at the limit), and returns the
               answer text together with the web sites Google actually searched (so code can check that a cited
               source was really read, not invented). When Google Search is refused (no search quota on the key),
               it asks once more with Gemini's URL reader on the authorised pages the caller gives, so Gemini then
               reads only those pages.
WHY NEEDED   : One place controls AI speed, cost and failures. Owner (3 Dec 2026): Gemini only, used for news and
               for complex cases where a decision is needed; only authorised sources (config/authorised_sources.toml).
CHANGE IT    : the model and limits in config/ai_settings.toml; the key in .env as GEMINI_API_KEY=...
BUILD STAGE  : 7 (News and AI)
STATUS       : BUILT (3 Dec 2026), tested with pretend replies. On this key (3 Dec 2026) plain answers and the URL
               reader work; Google Search is refused (429, no quota) until search quota or billing is enabled.

The key travels only in the x-goog-api-key header, never in a URL, a log or a saved file. What comes back is
untrusted text: callers keep only known fields and check every source (news/check_authenticity.py).
"""
import json
import tomllib
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = ROOT / ".env"
SETTINGS = ROOT / "config" / "ai_settings.toml"
COUNT_FILE = ROOT / "data" / "ai" / "requests_today.json"
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
KEY_NAME = "GEMINI_API_KEY"


class AiError(Exception):
    """The AI could not give an answer. Callers treat this as NO answer: nothing is vetoed, nothing is scored."""


def read_key(env_file: Path = ENV_FILE) -> str | None:
    try:
        lines = Path(env_file).read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError):
        return None
    for line in lines:
        name, found, value = line.partition("=")
        if found and name.strip() == KEY_NAME:
            return value.strip().strip("\"'") or None
    return None


def settings(path: Path = SETTINGS) -> dict:
    found = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    if "api_key" in found or found.get("provider") != "gemini" or not found.get("model"):
        raise AiError(f"{Path(path).name} must name provider gemini and a model, and must never hold a key")
    return found


class Counter:
    """Requests made today, kept in a file, so a fault cannot keep calling (and paying)."""

    def __init__(self, path: Path, limit: int, today: str):
        self.path, self.limit, self.today = Path(path), int(limit), today
        try:
            saved = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            saved = {}
        self.count = saved.get("count", 0) if saved.get("day") == today else 0

    def use(self):
        if self.count >= self.limit:
            raise AiError(f"stopped: {self.limit} Gemini requests already made today")
        self.count += 1
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps({"day": self.today, "count": self.count}), encoding="utf-8")


class Asker:
    """ask(prompt) -> answer text. After each call, .searched holds the sites Google Search read for it (domains,
    as Gemini's grounding data names them), or None when that is not known."""

    def __init__(self, key: str, model: str, seconds: float, search: bool = True, counter: Counter | None = None,
                 opener=urllib.request.urlopen):
        self.key, self.model, self.seconds, self.search = key, model, seconds, search
        self.counter, self.opener, self.searched = counter, opener, None

    def __call__(self, prompt: str, urls=()) -> str:
        """urls: authorised pages Gemini may read instead, when Google Search is refused (at most 20)."""
        self.searched = None
        if self.counter is not None:
            self.counter.use()
        tools = [{"google_search": {}}] if self.search else []
        try:
            data = self._send(prompt, tools)
        except _Refused as refused:
            pages = [u for u in dict.fromkeys(urls) if isinstance(u, str) and u.startswith("https://")][:20]
            if refused.code != 429 or not self.search or not pages:
                raise AiError(str(refused)) from None
            if self.counter is not None:
                self.counter.use()
            note = ("\n\nGoogle Search is not available. Read ONLY these authorised pages with the URL tool, and cite "
                    "only them:\n" + "\n".join(pages))
            try:
                data = self._send(prompt + note, [{"url_context": {}}])
            except _Refused as again:
                raise AiError(str(again)) from None
        candidates = data.get("candidates") or []
        first = candidates[0] if candidates and isinstance(candidates[0], dict) else {}
        text = "".join(p.get("text", "") for p in (first.get("content") or {}).get("parts", []) if isinstance(p, dict))
        if not text:
            why = first.get("finishReason") or (data.get("promptFeedback") or {}).get("blockReason") or "unknown"
            raise AiError(f"Gemini gave no answer ({why})")
        chunks = (first.get("groundingMetadata") or {}).get("groundingChunks")
        read = (first.get("urlContextMetadata") or {}).get("urlMetadata")
        if isinstance(chunks, list):
            self.searched = [str((c.get("web") or {}).get("title", "")).lower() for c in chunks if isinstance(c, dict)]
        if isinstance(read, list):
            self.searched = (self.searched or []) + [
                urlsplit(str(m.get("retrievedUrl", ""))).hostname or "" for m in read
                if isinstance(m, dict) and str(m.get("urlRetrievalStatus", "")).endswith("SUCCESS")]
        return text

    def _send(self, prompt: str, tools: list) -> dict:
        body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0}}
        if tools:
            body["tools"] = tools
        request = urllib.request.Request(URL.format(model=self.model), data=json.dumps(body).encode(), method="POST",
                                         headers={"x-goog-api-key": self.key, "Content-Type": "application/json"})
        try:
            with self.opener(request, timeout=self.seconds) as reply:
                return json.loads(reply.read())
        except urllib.error.HTTPError as problem:
            detail = ""
            try:
                detail = json.loads(problem.read()).get("error", {}).get("message", "")
            except (ValueError, AttributeError, OSError):
                pass
            raise _Refused(problem.code, f"Gemini refused the request ({problem.code}) {detail[:200]}") from None
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as problem:
            raise AiError(f"Gemini did not answer in time or could not be reached ({type(problem).__name__})") from None


class _Refused(Exception):
    def __init__(self, code: int, text: str):
        super().__init__(text)
        self.code = code


def asker(today: str, *, search: bool = True, seconds: float | None = None, limit: int | None = None,
          count_file: Path = COUNT_FILE, env_file: Path = ENV_FILE, settings_file: Path = SETTINGS) -> Asker:
    """A ready Asker from config/ai_settings.toml and the .env key. Raises AiError when there is no key."""
    cfg = settings(settings_file)
    key = read_key(env_file)
    if not key:
        raise AiError(f"no Gemini key: add {KEY_NAME}=... to the .env file in the project folder")
    counter = Counter(count_file, limit or cfg["stop_at_requests_per_day"], today)
    return Asker(key, cfg["model"], seconds or cfg["deadline_seconds"], search, counter)


def json_in(text: str) -> dict:
    """The JSON object inside an answer (Gemini may wrap it in ```json fences or a sentence)."""
    start, end = text.find("{"), text.rfind("}")
    try:
        found = json.loads(text[start:end + 1]) if 0 <= start < end else None
    except ValueError:
        found = None
    if not isinstance(found, dict):
        raise AiError("Gemini's answer was not in the asked format")
    return found
