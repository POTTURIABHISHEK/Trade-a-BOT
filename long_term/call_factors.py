"""
call_factors.py

WHAT IT DOES : Reads a company's saved conference-call, investor-meeting and AGM transcripts (.txt or .pdf) and works
               out three factors: the tone of the latest call, the change from the call before, and whether guidance
               was raised or cut. It quotes every sentence that scored.
WHY NEEDED   : What management says about demand, margins, orders and guidance is a long-term deciding factor.
CHANGE IT    : only by changing docs/LONG_TERM_FACTORS_PLAN.md section 4 first (the phrase lists are part of it).
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT, tested with made-up transcripts. No transcripts are saved yet, so real shares are "not known".

Fixed phrase lists, no AI: the same words always give the same score, and each score can be checked by hand.
A phrase with "no", "not", "never" or "without" in the 3 words before it is not counted.
"""
import re
from datetime import date
from pathlib import Path

from technical_factors import AGAINST, NEUTRAL, NOT_KNOWN, SUPPORTS, factor

GROUP = "calls"
OLDEST_DAYS = 200
QUOTES = 3
POSITIVE = (
    "strong demand", "robust demand", "healthy demand", "demand remains strong", "record revenue", "record order",
    "highest ever", "order book", "order inflow", "margin expansion", "margins expanded", "margins improved",
    "improvement in margins", "market share gain", "gained market share", "capacity expansion", "new capacity",
    "debt free", "debt-free", "reduced debt", "net cash", "strong cash flow", "free cash flow", "double digit growth",
    "double-digit growth", "ahead of guidance", "better than expected", "visibility", "tailwind", "pricing power",
    "operating leverage", "new customers", "new orders", "export growth", "volume growth",
)
CAUTION = (
    "headwind", "slowdown", "slow down", "subdued", "weak demand", "muted demand", "soft demand", "demand pressure",
    "margin pressure", "pressure on margins", "margins declined", "margin contraction", "lower margins", "price war",
    "pricing pressure", "delay", "delayed", "postponed", "one-off", "one off", "write-off", "write off", "impairment",
    "provision", "inventory build", "destocking", "de-stocking", "attrition", "labour issue", "labor issue",
    "litigation", "regulatory issue", "uncertain", "uncertainty", "challenging", "decline in volume", "loss of order",
    "working capital stretch", "higher debt", "cash burn", "below guidance", "lower than expected",
)
RAISED = ("raise our guidance", "raised our guidance", "raising our guidance", "revise our guidance upward",
          "revised our guidance upward", "upgrade our guidance", "upgraded our guidance", "guidance upgrade",
          "increase our guidance", "increased our guidance", "revised upwards", "revise upwards")
CUT = ("lower our guidance", "lowered our guidance", "lowering our guidance", "cut our guidance", "reduce our guidance",
       "reduced our guidance", "revise our guidance downward", "revised our guidance downward", "revised downwards",
       "revise downwards", "withdraw our guidance", "withdrawn our guidance", "guidance cut", "guidance downgrade")
NEGATION = re.compile(r"\b(no|not|never|without|nor)\b(\W+\w+){0,2}\W*$", re.I)
SENTENCE = re.compile(r"(?<=[.!?])\s+")
CALL_FILE = re.compile(r"^(\d{4}-\d{2}-\d{2})")


def read_text(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader                     # only when a PDF transcript is saved
        return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
    return path.read_text(encoding="utf-8", errors="replace")


def saved_calls(folder: Path, as_of: date) -> list:
    """[(call day, path)] on or before as_of, oldest first. File names start with the call day."""
    if not folder.is_dir():
        return []
    found = {}
    for p in folder.iterdir():
        m = CALL_FILE.match(p.name)
        if m and p.suffix.lower() in (".txt", ".pdf"):
            try:
                day = date.fromisoformat(m.group(1))
            except ValueError:
                continue
            if day <= as_of:
                found.setdefault(day, p)
    return sorted(found.items())


def _hits(sentence: str, phrases) -> list:
    low = sentence.lower()
    out = []
    for phrase in phrases:
        for m in re.finditer(r"\b" + re.escape(phrase) + r"\b", low):
            if not NEGATION.search(low[:m.start()]):
                out.append(phrase)
    return out


def score(text: str) -> dict:
    """{'tone', 'positive', 'caution', 'raised', 'cut', quotes}. tone is None when nothing scored."""
    flat = re.sub(r"\s+", " ", text)
    pos, neg, raised, cut = [], [], [], []
    for s in SENTENCE.split(flat):
        p, n = _hits(s, POSITIVE), _hits(s, CAUTION)
        if p:
            pos.append((s.strip(), p))
        if n:
            neg.append((s.strip(), n))
        if _hits(s, RAISED):
            raised.append(s.strip())
        if _hits(s, CUT):
            cut.append(s.strip())
    np_, nn = sum(len(p) for _, p in pos), sum(len(n) for _, n in neg)
    tone = (np_ - nn) / (np_ + nn) if np_ + nn else None
    return {"tone": tone, "positive": np_, "caution": nn, "positiveQuotes": pos[:QUOTES], "cautionQuotes": neg[:QUOTES],
            "raised": raised[:QUOTES], "cut": cut[:QUOTES]}


def _unknown(key: str, name: str, why: str) -> dict:
    return factor(key, name, None, NOT_KNOWN, why, group=GROUP, source="")


def _quote(items) -> list:
    return [{"text": s[:400], "phrases": sorted(set(p))} for s, p in items]


def all_factors(folder: Path, as_of: date) -> list:
    names = ("Tone of the latest call", "Tone change from the call before", "Guidance raised or cut")
    calls = saved_calls(folder, as_of)
    if not calls:
        why = "no call or meeting transcript saved for this share"
        return [_unknown(k, n, why) for k, n in zip(("callTone", "callChange", "guidance"), names)]
    day, path = calls[-1]
    if (as_of - day).days > OLDEST_DAYS:
        why = f"the latest saved transcript ({day}) is more than {OLDEST_DAYS} days old"
        return [_unknown(k, n, why) for k, n in zip(("callTone", "callChange", "guidance"), names)]
    src = f"transcript {path.name} ({day})"
    now = score(read_text(path))
    out = []
    if now["tone"] is None:
        out.append(_unknown("callTone", names[0], "no scored phrase found in the transcript"))
    else:
        t = now["tone"]
        s = SUPPORTS if t >= 0.25 else AGAINST if t <= -0.10 else NEUTRAL
        f = factor("callTone", names[0], round(t, 4), s, f"{now['positive']} positive and {now['caution']} caution "
                   f"phrases", f"{t:+.2f}", group=GROUP, source=src)
        f["quotes"] = {"positive": _quote(now["positiveQuotes"]), "caution": _quote(now["cautionQuotes"])}
        out.append(f)
    if len(calls) < 2 or now["tone"] is None:
        out.append(_unknown("callChange", names[1], "only one scored transcript saved"))
    else:
        before_day, before_path = calls[-2]
        before = score(read_text(before_path))
        if before["tone"] is None:
            out.append(_unknown("callChange", names[1], f"no scored phrase in the call of {before_day}"))
        else:
            x = now["tone"] - before["tone"]
            s = SUPPORTS if x >= 0.10 else AGAINST if x <= -0.15 else NEUTRAL
            out.append(factor("callChange", names[1], round(x, 4), s, f"{before['tone']:+.2f} on {before_day} to "
                              f"{now['tone']:+.2f} on {day}", f"{x:+.2f}", group=GROUP, source=src))
    if now["cut"]:
        g = factor("guidance", names[2], "cut", AGAINST, "guidance cut or withdrawn", "cut", group=GROUP, source=src)
    elif now["raised"]:
        g = factor("guidance", names[2], "raised", SUPPORTS, "guidance raised", "raised", group=GROUP, source=src)
    else:
        g = factor("guidance", names[2], "not changed", NEUTRAL, "no raise or cut of guidance found", "no change",
                   group=GROUP, source=src)
    g["quotes"] = {"positive": [{"text": s[:400], "phrases": []} for s in now["raised"]],
                   "caution": [{"text": s[:400], "phrases": []} for s in now["cut"]]}
    out.append(g)
    return out
