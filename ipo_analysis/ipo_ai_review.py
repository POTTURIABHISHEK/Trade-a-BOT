"""
ipo_ai_review.py

WHAT IT DOES : The Gemini part of the New IPOs panel, run by each Refresh (refresh_ipos.py):
                 1. READS THE DOCUMENT: gives Gemini the text of each IPO's official document (SEBI abridged
                    prospectus, or the SME offer document) and has it score the judgement points the code rules
                    cannot (management, related parties, litigation, peers, industry, moat, cash flow...). Every
                    score and red flag must come with an exact quote; code looks for that quote in the document and
                    throws away anything it cannot find. Done once per document (a new document is read again).
                 2. LIVE CHECK: asks Gemini with Google Search (authorised sites only) for the latest subscription
                    by category and the anchor investors. Shown for reading; only the anchor score counts, and only
                    with an authorised source Google really read. Needs Google Search on the key.
                 3. PLAIN WORDS: has Gemini explain each verdict in 3 or 4 sentences from the score itself. Reading
                    only: the score decides, never the explanation.
               Writes data/ipo/<folder>/ai_review.json (the checked document review), ai_scorecard.json (what the
               rating uses), live_check.json and ai_explain.json.
WHY NEEDED   : Owner (3 Dec 2026): "do all the upgrades possible" with the Gemini key. Without it, about 69 of the 100
               points stay blank for every IPO and the ratings are only Quick.
CHANGE IT    : the settings in config/ipo_sources.toml (ai_*); the rules in docs/IPO_ANALYSIS_PLAN.md section 11.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (3 Dec 2026), tested with a pretend Gemini. The owner's scorecard.toml always wins; code-rule
               figures win over Gemini for the metrics the code scores. The tool never applies for an IPO.
"""
import hashlib
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "src"))

import ipo_scorecard as sc                                                # noqa: E402
from abhi_trader.ai import gemini_gateway as gemini                       # noqa: E402
from abhi_trader.news import check_authenticity as auth                   # noqa: E402

INDIA = timezone(timedelta(hours=5, minutes=30))
# what a document cannot tell: demand, grey market, the market's mood (the live check does anchors)
NOT_FROM_DOCUMENT = {"qib_demand", "overall_subscription", "gmp_trend", "anchor_quality", "broad_market_trend",
                     "sector_sentiment", "ipo_market_conditions", "free_float_liquidity"}
DOC_METRICS = {k: v for k, v in sc.METRICS.items() if k not in NOT_FROM_DOCUMENT}
MOST_TEXT = 400_000                       # characters of the document sent (about 100,000 words)
QUOTE_WORDS = 4                           # a quote shorter than this proves nothing
TRIES_A_DAY = 2                           # Gemini requests a day for one document that keeps failing
# a red flag's quote must also SAY the flag, not just be in the document (3 Dec 2026: a quote about negative
# investing and financing cash flows was given for negative OPERATING cash flow)
FLAG_MUST_SAY = {"negative_operating_cash_flow": "operating", "loss_latest_year": "loss",
                 "negative_net_worth": "net worth", "auditor_qualified": "qualif", "promoter_pledge": "pledge",
                 "wilful_defaulter": "wilful defaulter", "heavy_ofs": "offer for sale",
                 "customer_concentration": "customer", "large_related_party_dealings": "related part"}
NO_SEARCH = "Google Search is not switched on for this Gemini key (it needs billing or search quota)"


class ReviewError(Exception):
    pass


# ---------------------------------------------------------------- the document
def document_of(folder: Path):
    """(pdf path, label, link) of the IPO's official document, or None. The SME offer document wins when present."""
    for pdf, info, label in (("offer_document.pdf", "offer_document_source.json", "offer document"),
                             ("sebi_abridged_prospectus.pdf", "sebi_source.json", "SEBI abridged prospectus")):
        path = folder / pdf
        if path.is_file():
            try:
                source = json.loads((folder / info).read_text(encoding="utf-8"))
            except (OSError, ValueError):
                source = {}
            link = str(source.get("pdf") or source.get("link") or source.get("url") or source.get("page") or "")
            return path, label, link
    return None


def pdf_text(body: bytes) -> str:
    import sebi_filings                                                   # pypdf is loaded only when needed
    return sebi_filings.pdf_text(body)


def plain(text: str) -> str:
    """Lower case letters and digits only, single spaces: PDF line breaks and odd symbols do not matter."""
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9.%]+", " ", text.lower())).strip()


def quote_found(quote, document_plain: str) -> bool:
    if not isinstance(quote, str):
        return False
    wanted = plain(quote).strip(". ")
    return len(wanted.split()) >= QUOTE_WORDS and wanted in document_plain


# ---------------------------------------------------------------- 1. reading the document
def review_prompt(company: str, board: str, label: str, text: str) -> str:
    metrics = "\n".join(f"- {key}: {label_} (0 to {most}) [{group}]" for key, (group, label_, most) in DOC_METRICS.items())
    flags = "\n".join(f"- {key}: {level}: {words}" for key, (level, words) in sc.RED_FLAGS.items())
    return f"""You are a strict, sceptical IPO analyst for an Indian retail investor (objective: listing gain and
long-term holding). Below is the text of the {label} of {company} ({board}).
Score each metric below ONLY from this document. Rules:
- Every score needs "quote": 8 to 30 words copied EXACTLY, character for character, from the document, that show
  the fact. Do not join pieces, do not reword, do not fix spelling. A score whose quote is not in the document is
  thrown away.
- "note": one plain sentence with the figure and why it earns that score.
- Be conservative: full marks only when clearly strong. Leave a metric out when the document does not show it.
- P/E and EV/EBITDA versus peers: use the document's comparison with listed industry peers, at the upper price band.
- Red flags: list only those the document shows, each with its exact quote, using only the names given.
Metrics:
{metrics}
Red flags:
{flags}
Answer with JSON only:
{{"summary": "2 plain sentences: what the company does and its main strength or weakness",
"scores": {{"metric_key": {{"score": 0, "note": "", "quote": ""}}}},
"red_flags": [{{"flag": "name", "quote": ""}}]}}

DOCUMENT TEXT:
{text[:MOST_TEXT]}"""


def clean_review(raw: dict, document_plain: str) -> dict:
    """Only metrics we know, scores within their limits, and quotes found in the document."""
    kept, dropped, flags = {}, [], []
    scores = raw.get("scores") if isinstance(raw.get("scores"), dict) else {}
    for key, entry in scores.items():
        if key not in DOC_METRICS or not isinstance(entry, dict):
            continue
        score, most = entry.get("score"), DOC_METRICS[key][2]
        if type(score) not in (int, float) or not 0 <= score <= most:
            dropped.append(f"{key}: score outside 0 to {most}")
        elif not quote_found(entry.get("quote"), document_plain):
            dropped.append(f"{key}: its quote is not in the document")
        else:
            kept[key] = {"score": score, "note": str(entry.get("note", ""))[:300].strip(),
                         "quote": str(entry["quote"])[:400].strip()}
    for item in raw.get("red_flags") if isinstance(raw.get("red_flags"), list) else []:
        if not isinstance(item, dict) or item.get("flag") not in sc.RED_FLAGS:
            continue
        must = FLAG_MUST_SAY.get(item["flag"], "")
        if must and must not in str(item.get("quote", "")).lower():
            dropped.append(f"red flag {item['flag']}: its quote does not say '{must}'")
        elif quote_found(item.get("quote"), document_plain):
            flags.append({"flag": item["flag"], "quote": str(item["quote"])[:400].strip()})
        else:
            dropped.append(f"red flag {item['flag']}: its quote is not in the document")
    return {"summary": str(raw.get("summary", ""))[:500].strip(), "scores": kept, "red_flags": flags,
            "dropped": dropped}


def review_document(folder: Path, facts: dict, ask, model: str, now: str, say=print) -> dict | None:
    """The checked review, read again only when the document changed. None when there is no document."""
    found = document_of(folder)
    if not found:
        return None
    pdf, label, link = found
    body = pdf.read_bytes()
    digest = hashlib.sha256(body).hexdigest()
    old = _read(folder / "ai_review.json")
    if old.get("documentHash") == digest and old.get("model") == model:
        return old
    text = pdf_text(body)
    if len(text) < 2000:
        raise ReviewError(f"the {label} has almost no text (a scanned PDF?)")
    # at most TRIES_A_DAY Gemini requests a day for one document, so a document Gemini keeps failing on cannot use
    # up the day's limit refresh after refresh
    tries_file, day = folder / "ai_review_tries.json", now[:10]
    tries = _read(tries_file)
    count = tries.get("tries", 0) if tries.get("hash") == digest and tries.get("day") == day else 0
    if count >= TRIES_A_DAY:
        raise ReviewError(f"Gemini failed on this document {count} times today; next try tomorrow")
    _write(tries_file, {"hash": digest, "day": day, "tries": count + 1})
    raw = gemini.json_in(ask(review_prompt(facts.get("company", folder.name), facts.get("board", ""), label, text)))
    tries_file.unlink(missing_ok=True)
    review = {"company": facts.get("company", ""), "document": label, "link": link, "documentHash": digest,
              "model": model, "reviewedAt": now, "textSent": min(len(text), MOST_TEXT), "textLength": len(text),
              **clean_review(raw, plain(text))}
    _write(folder / "ai_review.json", review)
    say(f"  Gemini read the {label} of {review['company']}: {len(review['scores'])} scores kept, "
        f"{len(review['dropped'])} thrown away")
    return review


# ---------------------------------------------------------------- 2. live check (Google Search)
def live_prompt(company: str, board: str, today: str) -> str:
    return f"""Today is {today} in India. For the IPO of {company} ({board}), find on authorised sites only:
(1) the latest subscription, overall and by category (QIB, NII, Retail), with the date and time it is as of;
(2) the anchor investors (total amount and the best-known names), if the anchor allotment has happened.
Use Google Search and ONLY these sites:
OFFICIAL: {', '.join(auth.load()['official'])}
MAJOR PRESS: {', '.join(auth.load()['press'])}
Never invent: leave a field empty when not found. anchor_quality is 1 only when well-known domestic mutual funds,
insurers or large foreign funds take most of the anchor book; 0 when unknown or small names do; omit when unknown.
Answer with JSON only:
{{"overall": 0, "qib": 0, "nii": 0, "retail": 0, "as_of": "", "subscription_source": "https address",
"anchors": "", "anchor_quality": 0, "anchor_source": "https address"}}"""


def live_check(company: str, board: str, today: str, ask, now: str, lists: dict | None = None) -> dict:
    lists = lists or auth.load()
    raw = gemini.json_in(ask(live_prompt(company, board, today)))
    searched = getattr(ask, "searched", None)
    times = lambda v: v if type(v) in (int, float) and 0 <= v < 10000 else None
    sub_src = auth.keep_authorised([raw.get("subscription_source")], lists, searched)
    anchor_src = auth.keep_authorised([raw.get("anchor_source")], lists, searched)
    out = {"checkedAt": now, "problem": ""}
    if sub_src and times(raw.get("overall")) is not None:
        out["subscription"] = {"overall": times(raw.get("overall")), "qib": times(raw.get("qib")),
                               "nii": times(raw.get("nii")), "retail": times(raw.get("retail")),
                               "asOf": str(raw.get("as_of", ""))[:60], "source": sub_src[0]}
    if anchor_src and str(raw.get("anchors", "")).strip():
        out["anchors"] = {"text": str(raw["anchors"])[:400].strip(), "source": anchor_src[0]}
        if raw.get("anchor_quality") in (0, 1):
            out["anchors"]["quality"] = raw["anchor_quality"]
    return out


# ---------------------------------------------------------------- 3. plain words
def explain_prompt(rating: dict) -> str:
    facts = {k: rating.get(k) for k in ("company", "rating", "decision", "state", "total", "assessed", "reason",
                                        "pros", "cons", "worstCaseRating", "bestCaseRating")}
    facts["redFlags"] = [f["text"] for f in rating.get("redFlags", [])]
    return f"""Explain this IPO verdict to an Indian retail investor in 3 or 4 short, plain sentences. Use ONLY the
facts below; add nothing, change nothing, and do not give a different decision. Say how sure the verdict is (a
Quick rating rests on few points). No headings, no lists.
{json.dumps(facts, ensure_ascii=False)}"""


def explain_key(rating: dict) -> str:
    parts = [rating.get(k) for k in ("rating", "decision", "state", "total", "assessed")]
    parts.append(sorted(f["key"] for f in rating.get("redFlags", [])))
    return hashlib.sha256(json.dumps(parts, default=str).encode()).hexdigest()[:16]


def explain(rating: dict, ask, now: str) -> dict:
    text = ask(explain_prompt(rating)).strip()
    other = "APPLY" if rating.get("decision") == "AVOID" else "AVOID"
    if not text or re.search(rf"\b(decision|verdict) (is|:)\s*{other}\b", text, re.I):
        raise ReviewError("the explanation did not match the decision")
    return {"key": explain_key(rating), "text": text[:900], "at": now}


# ---------------------------------------------------------------- the card the rating uses
def ai_card(review: dict, live: dict, facts: dict, auto: dict) -> dict | None:
    """Gemini's checked scores, minus the metrics the code rules scored from the figures (code wins there)."""
    code_scored = set((auto or {}).get("scores", {}))
    source = f"{review['document']} {review.get('link', '')}".strip() if review else ""
    scores = {k: {"score": e["score"], "source": f"{source} (Gemini; quote checked)",
                  "note": f"{e['note']} Quote: \"{e['quote']}\""}
              for k, e in (review or {}).get("scores", {}).items() if k not in code_scored}
    anchors = (live or {}).get("anchors", {})
    if "quality" in anchors and "anchor_quality" not in code_scored:
        scores["anchor_quality"] = {"score": anchors["quality"], "source": anchors["source"],
                                    "note": f"Anchors: {anchors['text']} (Gemini with Google Search)"}
    if not scores and not (review or {}).get("red_flags"):
        return None
    by = []
    if review:
        by.append(f"Gemini ({review['model']}) read the {review['document']}; every quote checked in it")
    if "anchor_quality" in scores:
        by.append("anchors by Gemini with Google Search")
    return {**{k: facts.get(k, "") for k in ("company", "board", "status", "price_band", "open_date", "close_date",
                                             "listing_date")},
            "lot": facts.get("lot") or 0, "issue_size_crore": facts.get("issue_size_crore") or 0,
            "objective": "both", "scored_on": str((review or live or {}).get("reviewedAt", ""))[:10],
            "summary": (review or {}).get("summary", ""), "scores": scores,
            "red_flags": [f["flag"] for f in (review or {}).get("red_flags", [])],
            "sources": [x for x in ((review or {}).get("link", ""), anchors.get("source", "")) if x],
            "scored_by": "; ".join(by), "made_by": "ipo_ai_review"}


# ---------------------------------------------------------------- one refresh
def _read(path: Path) -> dict:
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def _write(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    temporary.replace(path)


def _hours_since(stamp: str, now: datetime) -> float:
    try:
        return (now - datetime.fromisoformat(stamp)).total_seconds() / 3600
    except (TypeError, ValueError):
        return 1e9


def make_askers(cfg: dict, today: str, base: Path):
    """(document asker, Google Search asker, model name), sharing one daily count in data/ipo/ai_requests.json (the
    IPO panel's own limit, apart from the news and paper-trading limit). Raises AiError when there is no key."""
    plain_ask = gemini.asker(today, search=False, seconds=float(cfg.get("ai_document_seconds", 240)),
                             limit=int(cfg.get("ai_requests_per_day", 30)), count_file=base / "ai_requests.json")
    search_ask = gemini.Asker(plain_ask.key, plain_ask.model, float(cfg.get("ai_search_seconds", 120)), True,
                              plain_ask.counter)
    return plain_ask, search_ask, plain_ask.model


def run_cards(live: dict[str, dict], base: Path, cfg: dict, now: datetime | None = None, askers=make_askers,
              say=print) -> str:
    """Steps 1 and 2 for every open or coming IPO; writes the ai_scorecard.json files. Returns a short report."""
    now = now or datetime.now(INDIA)
    stamp, today = now.isoformat(timespec="seconds"), now.date().isoformat()
    try:
        doc_ask, search_ask, model = askers(cfg, today, base)
    except (gemini.AiError, OSError, KeyError) as problem:
        return f" Gemini not used ({problem})."
    read, failed, checked, no_search = 0, [], 0, ""
    most_reads = int(cfg.get("ai_documents_per_refresh", 3))
    for folder_name, facts in sorted(live.items(), key=lambda kv: ("Open", "Closed", "Upcoming").index(
            kv[1].get("status")) if kv[1].get("status") in ("Open", "Closed", "Upcoming") else 3):
        folder = base / folder_name
        if (folder / "scorecard.toml").exists():      # the owner's own card wins; no request spent
            continue
        review = _read(folder / "ai_review.json") or None
        found = document_of(folder)
        if found and read < most_reads:
            try:
                review = review_document(folder, facts, doc_ask, model, stamp, say=say)
                read += bool(review and review.get("reviewedAt") == stamp)
            except (gemini.AiError, ReviewError, OSError, ValueError) as problem:
                failed.append(f"{facts.get('company', folder_name)}: {problem}")
                if "requests already made today" in str(problem):
                    break
        live_old = _read(folder / "live_check.json")
        wanted = (cfg.get("ai_live_check", True) and facts.get("status") in ("Open", "Closed") and not no_search
                  and _hours_since(live_old.get("checkedAt", ""), now) >= float(cfg.get("ai_live_check_hours", 3)))
        if wanted:
            try:
                live_old = live_check(facts.get("company", ""), facts.get("board", ""), today, search_ask, stamp)
                checked += 1
            except gemini.AiError as problem:
                live_old = {**live_old, "checkedAt": stamp,
                            "problem": NO_SEARCH if "429" in str(problem) else str(problem)[:200]}
                no_search = live_old["problem"] if "429" in str(problem) else ""
            _write(folder / "live_check.json", live_old)
        card = ai_card(review, live_old, facts, _read(folder / "auto_scorecard.json"))
        if card:
            _write(folder / "ai_scorecard.json", card)
        elif (folder / "ai_scorecard.json").is_file() and _read(folder / "ai_scorecard.json").get("made_by") == \
                "ipo_ai_review":
            (folder / "ai_scorecard.json").unlink()
    report = f" Gemini read {read} document(s); live check for {checked}."
    if no_search:
        report += f" Live check not done: {no_search}."
    if failed:
        report += " Gemini problems: " + " | ".join(failed)[:400] + "."
    return report


def run_explanations(base: Path, cfg: dict, now: datetime | None = None, askers=make_askers, say=print) -> int:
    """Step 3 for each rated IPO whose verdict changed since its last explanation."""
    now = now or datetime.now(INDIA)
    try:
        ask = askers(cfg, now.date().isoformat(), base)[0]
    except (gemini.AiError, OSError, KeyError):
        return 0
    made = 0
    for rating in sc.load_all(base)["ipos"]:
        if made >= int(cfg.get("ai_explanations_per_refresh", 6)) or not rating.get("inLiveList") \
                or not rating.get("rating"):
            continue
        path = base / rating["folder"] / "ai_explain.json"
        if _read(path).get("key") == explain_key(rating):
            continue
        try:
            _write(path, explain(rating, ask, now.isoformat(timespec="seconds")))
            made += 1
        except (gemini.AiError, ReviewError) as problem:
            say(f"  explanation for {rating['company']}: not made ({problem})")
            if "requests already made today" in str(problem):
                break
    return made
