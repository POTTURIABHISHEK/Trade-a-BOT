"""
sme_documents.py

WHAT IT DOES : Finds each open or coming SME IPO's offer document by itself and reads it:
                 1. looks on the "offer documents" pages of the lead managers listed in config/ipo_sources.toml
                    (SEBI's rules make the lead manager publish the document) for a PDF of that company, following a
                    company's own page on the same site once; prefers the final Prospectus, then the Red Herring
                    Prospectus, then the draft;
                 2. or takes a PDF the owner saved into data/ipo/inbox whose cover names the company;
                 3. checks the cover names the company, saves it as data/ipo/<folder>/offer_document.pdf with
                    offer_document_source.json (where it came from), and reads it with sme_reader.py into
                    offer_document.json. A document that fails a check is not used: offer_document_problem.json says
                    why, and the screen asks for it to be read by hand.
WHY NEEDED   : Owner (3 Dec 2026): automate the SME data. SME documents are filed with NSE Emerge / BSE SME, which may
               not be read by tools; the lead manager and the company publish the same document.
CHANGE IT    : add a lead manager's offer-documents page to config/ipo_sources.toml (sme_lead_manager_pages).
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (3 Dec 2026). Fetches only when sme_auto_fetch = true; obeys each site's robots.txt, one request
               every few seconds, a generic program name, PDFs of at most 40 MB. Never overwrites figures copied by
               hand. Never fetches from nseindia.com or bseindia.com.
"""
import html as htmllib
import json
import re
import shutil
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from datetime import datetime, timedelta, timezone
from pathlib import Path

import sme_reader

AGENT = "Mozilla/5.0 (compatible; document-reader/1)"
MOST_PAGE_BYTES = 3_000_000
MOST_PDF_BYTES = 40_000_000
REFUSED_HOSTS = ("nseindia.com", "bseindia.com")          # exchange terms: not read by tools
INDIA = timezone(timedelta(hours=5, minutes=30))
KIND_RANK = {"Prospectus": 3, "Red Herring Prospectus": 2, "Draft Red Herring Prospectus": 1, "Draft Prospectus": 1}
NOT_THE_DOCUMENT = re.compile(r"abri[dg]|addendum|corrigend|advt|advert|announcement|gid|general\s*information"
                              r"|basis|allotment|notice|certificate|material|consent|anchor|price\s*band|form", re.I)
MIN_PAGES = 100                                            # a full RHP has hundreds; an abridged one about 10-20
SKIP_WORDS = {"limited", "ltd", "the", "and", "private", "pvt", "india", "of"}


class Fetcher:
    """Polite reads from public web pages: robots.txt obeyed, a pause between requests, size limits."""

    def __init__(self, seconds_between: float = 3.0, opener=urllib.request.urlopen, wait=time.sleep):
        self.gap, self.opener, self.wait, self.robots, self.last = seconds_between, opener, wait, {}, 0.0

    def allowed(self, url: str) -> bool:
        host = urllib.parse.urlsplit(url).netloc.lower()
        if not url.startswith("https://") or any(host == h or host.endswith("." + h) for h in REFUSED_HOSTS):
            return False
        if host not in self.robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                rp.parse(self._get(f"https://{host}/robots.txt", 200_000).decode("utf-8", "replace").splitlines())
            except (OSError, ValueError):
                rp.parse([])                               # no robots.txt: nothing is disallowed
            self.robots[host] = rp
        return self.robots[host].can_fetch(AGENT, url)

    def _get(self, url: str, most: int) -> bytes:
        pause = self.gap - (time.monotonic() - self.last)
        if pause > 0:
            self.wait(pause)
        self.last = time.monotonic()
        request = urllib.request.Request(url, headers={"User-Agent": AGENT})
        with self.opener(request, timeout=60) as reply:
            body = reply.read(most + 1)
        if len(body) > most:
            raise ValueError(f"larger than {most // 1_000_000} MB")
        return body

    def page(self, url: str) -> str:
        if not self.allowed(url):
            raise PermissionError(f"not allowed to read {url}")
        return self._get(url, MOST_PAGE_BYTES).decode("utf-8", "replace")

    def pdf(self, url: str) -> bytes:
        if not self.allowed(url):
            raise PermissionError(f"not allowed to read {url}")
        body = self._get(url, MOST_PDF_BYTES)
        if not body.startswith(b"%PDF"):
            raise ValueError("not a PDF")
        return body


def key(name: str) -> str:
    """'A J Packaging Limited' -> 'ajpackaging': letters and digits only, without Limited, Ltd and the like."""
    words = [w for w in re.findall(r"[a-z0-9]+", name.lower().replace("&", " and ")) if w not in SKIP_WORDS]
    return "".join(words)


def kind_of(words: str) -> str | None:
    """The document a link points to, from its text and address; None for anything else."""
    w = words.lower()
    if NOT_THE_DOCUMENT.search(w):
        return None
    if re.search(r"drhp|draft\s*red\s*herring", w):
        return "Draft Red Herring Prospectus"
    if re.search(r"draft", w) and "prospectus" in w:
        return "Draft Prospectus"
    if re.search(r"\brhp\b|red[\s_-]*herring", w):
        return "Red Herring Prospectus"
    if "prospectus" in w:
        return "Prospectus"
    return None


def links(page: str, base: str) -> list[dict]:
    """Every link on the page: address, its own words (text, title, aria-label) and the company heading above it
    (the last 'Something Limited' in the page text before the link)."""
    out, text_so_far = [], ""
    for m in re.finditer(r"<a\b([^>]*)>(.*?)</a>", page, re.I | re.S):
        attrs, inner = m.group(1), m.group(2)
        href = re.search(r"""href\s*=\s*["']([^"']+)["']""", attrs, re.I)
        if not href or href.group(1).startswith(("#", "javascript", "mailto")):
            continue
        before = re.sub(r"<[^>]+>", " ", page[max(0, m.start() - 3000): m.start()])
        heads = re.findall(r"([A-Z][\w&.,'\- ]{1,70}?\s+(?:Limited|Ltd\.?))", htmllib.unescape(before))
        extra = " ".join(re.findall(r"""(?:title|aria-label)\s*=\s*["']([^"']+)["']""", attrs, re.I))
        words = htmllib.unescape(re.sub(r"<[^>]+>", " ", inner) + " " + extra)
        url = urllib.parse.urljoin(base, htmllib.unescape(href.group(1).strip()))
        out.append({"url": url, "words": re.sub(r"\s+", " ", words).strip(), "heading": heads[-1] if heads else ""})
    return out


def candidates(page: str, base: str, company: str) -> tuple[list[dict], list[str]]:
    """(the company's documents on this page, best first; same-site pages about the company to look at once)."""
    want, docs, follow = key(company), [], []
    host = urllib.parse.urlsplit(base).netloc
    for ln in links(page, base):
        named = want in key(ln["words"]) or want in key(urllib.parse.unquote(ln["url"])) or want == key(ln["heading"])
        if not named:
            continue
        is_pdf = ".pdf" in ln["url"].lower()
        if is_pdf:
            kind = kind_of(ln["words"] + " " + urllib.parse.unquote(ln["url"].rsplit("/", 1)[-1]))
            if kind:
                docs.append({**ln, "kind": kind})
        elif urllib.parse.urlsplit(ln["url"]).netloc == host and ln["url"] != base:
            follow.append(ln["url"])
    docs.sort(key=lambda d: -KIND_RANK[d["kind"]])
    return docs, list(dict.fromkeys(follow))[:3]


def find(company: str, lead_manager_pages: list[str], fetch: Fetcher, say=print) -> list[dict]:
    """The company's documents on the lead managers' pages, best first."""
    found = []
    for page_url in lead_manager_pages:
        try:
            docs, follow = candidates(fetch.page(page_url), page_url, company)
            for sub in follow:
                more, _ = candidates(fetch.page(sub), sub, company)
                docs += more
        except (OSError, ValueError, PermissionError) as problem:
            say(f"  SME documents: {page_url} not read ({problem})")
            continue
        found += [dict(d, found_on=page_url) for d in docs]
    found.sort(key=lambda d: -KIND_RANK[d["kind"]])
    return found


def names_company(pages: list[str], company: str) -> bool:
    return key(company) in key(" ".join(pages[:2])[:20000])


def _save(folder: Path, body: bytes | None, source: dict, copy_from: Path | None = None) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    pdf = folder / "offer_document.pdf"
    tmp = pdf.with_suffix(".tmp")
    if copy_from:
        shutil.copyfile(copy_from, tmp)
    else:
        tmp.write_bytes(body)
    tmp.replace(pdf)
    cache = pdf.with_suffix(".pages.json")
    if cache.exists():
        cache.unlink()
    (folder / "offer_document_source.json").write_text(json.dumps(source, indent=1), encoding="utf-8")


def _first_pages(path: Path) -> tuple[list[str], int]:
    """(text of the first two pages, number of pages)."""
    from pypdf import PdfReader
    reader = PdfReader(str(path))
    return [(reader.pages[i].extract_text() or "") for i in range(min(2, len(reader.pages)))], len(reader.pages)


def check(path: Path, company: str) -> str:
    """The document's kind, from its own cover, if it is the company's full offer document; else ValueError why."""
    first, count = _first_pages(path)
    if count < MIN_PAGES:
        raise ValueError(f"only {count} pages: not the full offer document (an abridged one?)")
    if not names_company(first, company):
        raise ValueError(f"its cover does not name {company}")
    try:
        return sme_reader.cover(first)["document"]
    except sme_reader.NotRead as why:
        raise ValueError(str(why)) from None


def fetch_new(live_sme: dict[str, dict], base: Path, cfg: dict, inbox: Path, fetch: Fetcher | None = None,
              say=print) -> list[str]:
    """Gets a better offer document for each SME IPO that has none, or only a draft. Returns the folders changed."""
    changed = []
    pages_cfg = [u for u in cfg.get("sme_lead_manager_pages", []) if isinstance(u, str)]
    for folder, facts in sorted(live_sme.items()):
        company = str(facts.get("company", "")).strip()
        if not company:
            continue
        here = base / folder
        source_file = here / "offer_document_source.json"
        have = json.loads(source_file.read_text(encoding="utf-8")) if source_file.is_file() else {}
        have_rank = KIND_RANK.get(have.get("kind", ""), 0)
        if (here / "offer_document.pdf").is_file() and not have:
            have_rank = 2                                  # a document placed by hand: kept unless a final one comes
        if have_rank >= 3:
            continue
        # the owner's own saved PDF in the inbox
        for pdf in sorted(inbox.glob("*.pdf")):
            try:
                kind = check(pdf, company)
            except Exception:                                  # another company's, or a broken PDF: not this one
                continue
            if KIND_RANK.get(kind, 0) > have_rank:
                _save(here, None, {"url": f"saved by you: {pdf.name}", "kind": kind, "found_on": str(inbox),
                                   "at": datetime.now(INDIA).isoformat(timespec="seconds")}, copy_from=pdf)
                say(f"  SME documents: {company}: {kind} taken from the inbox ({pdf.name})")
                changed.append(folder)
                have_rank = KIND_RANK.get(kind, 0)
                break
        if have_rank >= 3 or not cfg.get("sme_auto_fetch", False) or not pages_cfg:
            continue
        fetch = fetch or Fetcher(float(cfg.get("sme_seconds_between", 3)))
        for doc in find(company, pages_cfg, fetch, say):
            if KIND_RANK[doc["kind"]] <= have_rank:
                break
            try:
                body = fetch.pdf(doc["url"])
                tmp = here / "offer_document_check.tmp"
                here.mkdir(parents=True, exist_ok=True)
                tmp.write_bytes(body)
                try:
                    kind = check(tmp, company)
                finally:
                    tmp.unlink()
                if KIND_RANK.get(kind, 0) <= have_rank:
                    continue
            except (OSError, ValueError, PermissionError) as problem:
                say(f"  SME documents: {doc['url']} not used ({problem})")
                continue
            except Exception as problem:                       # pypdf: not a readable PDF
                say(f"  SME documents: {doc['url']} is not a readable PDF ({type(problem).__name__})")
                continue
            _save(here, body, {"url": doc["url"], "kind": kind, "found_on": doc["found_on"],
                               "link_words": doc["words"][:200], "bytes": len(body),
                               "at": datetime.now(INDIA).isoformat(timespec="seconds")})
            say(f"  SME documents: {company}: {kind} saved from {doc['url']}")
            changed.append(folder)
            break
    return changed


def read_new(live_sme: dict[str, dict], base: Path, today_iso: str, say=print) -> dict[str, str]:
    """Reads offer_document.pdf into offer_document.json where there is no hand copy and the PDF is newer than the
    figures. Returns {folder: 'read' or the reason it was refused}."""
    out = {}
    for folder in sorted(live_sme):
        here = base / folder
        pdf, figures = here / "offer_document.pdf", here / "offer_document.json"
        problem_file = here / "offer_document_problem.json"
        if not pdf.is_file():
            continue
        if figures.is_file():
            done = json.loads(figures.read_text(encoding="utf-8"))
            by_hand = not str(done.get("copied", "")).startswith("Read by code")
            if by_hand or figures.stat().st_mtime >= pdf.stat().st_mtime:
                continue                                   # figures copied by hand always stay
        source = here / "offer_document_source.json"
        link = json.loads(source.read_text(encoding="utf-8")).get("url", "") if source.is_file() else ""
        try:
            doc = sme_reader.read(sme_reader.pdf_pages(pdf), link, today_iso)
        except sme_reader.NotRead as why:
            problem_file.write_text(json.dumps({"at": today_iso, "reason": str(why)}), encoding="utf-8")
            say(f"  SME documents: {live_sme[folder].get('company', folder)}: not read by code ({why})")
            out[folder] = str(why)
            continue
        except Exception as problem:                           # a broken PDF never stops the rest
            out[folder] = f"the PDF could not be opened ({type(problem).__name__})"
            problem_file.write_text(json.dumps({"at": today_iso, "reason": out[folder]}), encoding="utf-8")
            continue
        doc["company"] = live_sme[folder].get("company", "")
        figures.write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
        if problem_file.exists():
            problem_file.unlink()
        say(f"  SME documents: {doc['company']}: figures read from the {doc['document']} (pages {doc['pages']})")
        out[folder] = "read"
    return out
