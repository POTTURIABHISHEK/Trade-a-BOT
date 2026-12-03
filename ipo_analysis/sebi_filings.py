"""
sebi_filings.py

WHAT IT DOES : Finds each open or coming main-board IPO in SEBI's list of red herring documents, downloads its
               abridged prospectus PDF once, and reads the official figures from it: revenue, profit after tax,
               EBITDA, net worth and borrowings by year, the part-year, and what the new money is for.
WHY NEEDED   : The owner asked for IPO data to load from the internet from verified sources (2 Dec 2026). SEBI is the
               regulator; its filing is the official document. Rules: docs/IPO_ANALYSIS_PLAN.md section 9.
CHANGE IT    : when SEBI changes its listing page or the prospectus table layout. Switch: config/ipo_sources.toml.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (2 Dec 2026). Reads slowly (3 s between requests), only HTTPS on sebi.gov.in, no cookies, no
               personal details. A figure is kept only when its row has one number per period; otherwise not known.
               SME issues are not filed with SEBI and are not found here.
"""
import html
import io
import json
import re
import time
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urlsplit

from pypdf import PdfReader

LISTING = "https://www.sebi.gov.in/sebiweb/home/HomeAction.do?doListing=yes&sid=3&ssid=15&smid=11"
NEXT_PAGE = "https://www.sebi.gov.in/sebiweb/ajax/home/getnewslistinfo.jsp"
AGENT = "Mozilla/5.0 (personal IPO reader)"
LARGEST = 40 * 1024 * 1024
PDF_NAME = "sebi_abridged_prospectus.pdf"
SOURCE_NAME = "sebi_source.json"

ROW = re.compile(r"<td[^>]*>\s*([A-Z][a-z]{2} \d{2}, \d{4})\s*</td>\s*<td>\s*<a href=\"(https://www\.sebi\.gov\.in/filings/"
                 r"public-issues/[^\"]+)\"[^>]*title=\"(.*?)\"", re.S)
PDF_IN_TITLE = re.compile(r"href=\s*'([^']+\.pdf)'", re.I)


class SebiError(Exception):
    pass


# ---------------- reading the web, politely ----------------
def safe_link(link: str) -> str:
    link = html.unescape(link).strip()
    parts = urlsplit(link)
    if parts.scheme != "https" or not (parts.hostname or "").endswith("sebi.gov.in"):
        raise SebiError(f"not an HTTPS link on sebi.gov.in: {link}")
    # some hrefs carry raw spaces or brackets
    return parts._replace(path=quote(parts.path, safe="/%()-_.~")).geturl()


def _get(link: str, opener=urllib.request.urlopen) -> bytes:
    request = urllib.request.Request(safe_link(link), headers={"User-Agent": AGENT})
    with opener(request, timeout=90) as answer:
        final = answer.geturl() if hasattr(answer, "geturl") else link
        safe_link(final)                                    # a redirect must stay on sebi.gov.in
        body = answer.read(LARGEST + 1)
    if len(body) > LARGEST:
        raise SebiError(f"file larger than {LARGEST // 2**20} MB: {link}")
    return body


def parse_listing(page: str) -> list[dict]:
    """[{date, title, detail, pdf}] from a listing page, newest first."""
    rows = []
    for day, detail, title in ROW.findall(page):
        pdf = PDF_IN_TITLE.search(html.unescape(title))
        name = re.sub(r"\s+", " ", html.unescape(title).split("<br>")[0].split("<br")[0]).strip()
        rows.append({"date": datetime.strptime(day, "%b %d, %Y").date().isoformat(), "title": name,
                     "detail": detail, "pdf": pdf.group(1) if pdf else ""})
    return rows


def name_key(text: str) -> str:
    """Company name reduced for matching: 'TMC TRANSFORMERS (INDIA) LIMITED - RHP' -> 'tmc transformers'."""
    text = re.sub(r"\s*[-–]\s*(rhp|red herring.*|abridged.*)$", "", text.strip(), flags=re.I).lower()
    text = re.sub(r"\(india\)|\bindia\b|\blimited\b|\bltd\.?|\bprivate\b|&|\band\b|[^a-z0-9 ]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def match(company: str, rows: list[dict]) -> dict | None:
    """The newest listing row for this company, or None. Names must agree word for word (plural 's' ignored)."""
    want = [w.rstrip("s") for w in name_key(company).split()]
    for row in rows:
        have = [w.rstrip("s") for w in name_key(row["title"]).split()]
        if want and have == want:
            return row
    return None


# ---------------- reading the abridged prospectus ----------------
LABELS = {
    "revenue": r"revenue\s+from\s+operations",
    "total_income": r"total\s+income",
    "pat": r"(restated\s+)?(net\s+)?profit\s*/?\s*(\(\s*loss\s*\))?\s*(after\s+tax|for\s+the\s+(year|period))|\bpat\b(?!\s*margin)",
    "ebitda": r"(adjusted\s+)?ebi(t)?da\b(?!\s*margin)|ebidta\b",
    "net_worth": r"(?<!on )(?<!on\s)net\s*worth",
    "borrowings": r"total\s+borrowings?",
    "eps": r"(-\s*)?basic(\s*/\s*diluted)?(\s+earnings\s+per\s+(equity\s+)?share)?",
    "nav": r"net\s+asset\s+value\s*(\([^)]*\))?\s*per\s+(equity\s+)?share",
}
PER_SHARE = ("eps", "nav")                        # rupees per share: not turned into crore
NUMBER = re.compile(r"\(\s*[\d,]+(?:\.\d+)?\s*\)|-?\d[\d,]*(?:\.\d+)?")
UNIT = re.compile(r"(?:₹|rs\.?|inr)\s*(?:in\s*)?(million|lakhs?|lacs?|crores?)|in\s*(?:₹|rs\.?|inr)?\s*(million|lakhs?|lacs?|crores?)", re.I)
MONTHS = "january|february|march|april|may|june|july|august|september|october|november|december"
PERIOD = re.compile(rf"({MONTHS})\s+(\d{{1,2}}),?\s*(\d{{4}})|(?:fiscal|fy)\s*(\d{{4}})|(\d{{1,2}})\s+({MONTHS}),?\s*(\d{{4}})", re.I)


def _to_crore(unit: str) -> float:
    unit = unit.lower()
    return 0.1 if unit.startswith("million") else 0.01 if unit.startswith(("lakh", "lac")) else 1.0


def _number(text: str) -> float:
    text = text.replace(",", "").replace(" ", "")
    return -float(text.strip("()")) if text.startswith("(") else float(text)


def pdf_text(body: bytes) -> str:
    return "\n".join((page.extract_text() or "") for page in PdfReader(io.BytesIO(body)).pages)


def _periods(head: str) -> list[str]:
    """Column periods in the order first named: a March year-end is a full year (FY26), any other date a part-year."""
    out = []
    head = re.sub(r"\s+", " ", head)
    for m in PERIOD.finditer(head):
        if m.group(4):
            labels = [f"FY{m.group(4)[-2:]}"]
        else:
            month, day, year = (m.group(1), m.group(2), m.group(3)) if m.group(1) else (m.group(6), m.group(5), m.group(7))
            year_end = month.lower() == "march" and day == "31"
            labels = [f"FY{year[-2:]}" if year_end else f"part {month.title()} {day}, {year}"]
            if year_end:                          # "March 31, 2026 2025 2024": the bare years are more year-ends
                more = re.match(r"((?:\s*,?\s*(?:and\s+)?20\d\d\b)+)", head[m.end():])
                labels += [f"FY{y[-2:]}" for y in re.findall(r"20\d\d", more.group(1))] if more else []
        out += [x for x in labels if x not in out]
    return out


def _row_values(chunk: str, label: str) -> list[float]:
    chunk = re.sub(label, " ", chunk, count=1, flags=re.I)
    chunk = re.sub(r"\((?:₹|rs\.?|inr|in\b|%)[^)]*\)", " ", chunk, flags=re.I | re.S)    # "(in ₹)", "(₹ in million)"
    # footnote marks like (4) stand before the first figure; a figure like (60) after it is a negative number
    first = re.search(r"\d[\d,]*\.\d+|\d{1,3}(,\d{2,3})+|\d{3,}", chunk)
    cut = first.start() if first else len(chunk)
    chunk = re.sub(r"\(\d{1,2}\)", " ", chunk[:cut]) + chunk[cut:]
    kept = chunk.split("\n")[:1]                  # the row ends where the next row's words begin
    for line in chunk.split("\n")[1:]:
        if re.match(r"\s*-?\s*[A-Za-z]", line):
            break
        kept.append(line)
    text = "\n".join(kept).replace("*", " ")
    text = re.sub(r"(?<![\d.])\d{1,3}(?:\.\d+)?\s*%", " ", text)     # percentages are other rows' figures
    return [_number(v) for v in NUMBER.findall(text)]


def summary_table(text: str) -> dict:
    """The financial summary: {periods: [...], unit_to_crore, rows: {name: [values per period]}}; empty when not found."""
    start = re.search(r"summary of (the )?restated (consolidated |standalone )?financial (information|statements)"
                      r"|selected financial information|summary financial information", text, re.I)
    if not start:
        return {}
    block = text[start.start(): start.start() + 7000]
    end = re.search(r"\n\s*notes?\s*:|\n\s*\*\s*not annuali[sz]ed|\n\s*\(1\)\s", block[300:], re.I)
    block = block[: 300 + end.start()] if end else block
    block = re.sub(r"(?m)^\s*\d{1,2}\s+(?=[A-Za-z])", "", block)       # serial numbers before row names
    unit = UNIT.search(block)
    if not unit:
        return {}
    scale = _to_crore(unit.group(1) or unit.group(2))
    found = {name: re.search(p, block, re.I) for name, p in LABELS.items()}
    starts = sorted((m.start(), name) for name, m in found.items() if m)
    if not starts:
        return {}
    periods = _periods(block[: starts[0][0]])
    if len(periods) < 2:
        return {}
    rows = {}
    body = block
    for k, (at, name) in enumerate(starts):
        stop = starts[k + 1][0] if k + 1 < len(starts) else len(body)
        values = _row_values(body[at:stop], LABELS[name])
        if len(values) == len(periods):                     # exactly one figure per period, else not known
            factor = 1 if name in PER_SHARE else scale
            rows[name] = [round(v * factor, 2) for v in values]
    return {"periods": periods, "unit_to_crore": scale, "rows": rows}


def objects_of_offer(text: str, scale: float) -> list[dict]:
    start = re.search(r"objects of the (offer|issue)", text, re.I)
    if not start:
        return []
    block = text[start.end(): start.end() + 2500]
    stop = re.search(r"net proceeds\s*(\(\d\))?\s*[\d\[]|total\s", block, re.I)
    block = block[: stop.start()] if stop else block
    uses = []
    for line in block.split("\n"):
        found = re.match(r"\s*(.{12,200}?)\s+([\d,]+\.\d+)\s*$", line)
        if found and not re.search(r"particulars|estimated amount", found.group(1), re.I):
            uses.append({"use": re.sub(r"\(\d\)", "", found.group(1)).strip()[:120], "what": "",
                         "crore": round(_number(found.group(2)) * scale, 2)})
    return uses[:10]


def read_prospectus(body: bytes) -> dict:
    """Facts in the shape auto_score.py reads. Only what was found; nothing guessed."""
    text = pdf_text(body)
    table = summary_table(text)
    facts: dict = {}
    if table:
        periods, rows = table["periods"], table["rows"]
        years = [i for i, p in enumerate(periods) if p.startswith("FY")]
        part = [i for i, p in enumerate(periods) if p.startswith("part")]
        income = rows.get("revenue") or rows.get("total_income")
        by_year = lambda vals: {periods[i]: vals[i] for i in years} if vals else None
        if income:
            facts["income_by_year"] = by_year(income)
        if rows.get("pat"):
            facts["pat_by_year"] = by_year(rows["pat"])
        if income and rows.get("ebitda"):
            facts["ebitda_margin_by_year"] = {periods[i]: round(rows["ebitda"][i] / income[i] * 100, 2)
                                              for i in years if income[i] > 0}
        latest = max(years, key=lambda i: periods[i]) if years else None
        if latest is not None and rows.get("net_worth"):
            worth = rows["net_worth"][latest]
            facts["net_worth_crore"] = worth
            if worth > 0 and rows.get("borrowings"):
                facts["debt_equity"] = round(rows["borrowings"][latest] / worth, 2)
            if worth > 0 and rows.get("pat"):
                facts["roe"] = round(rows["pat"][latest] / worth * 100, 1)
        if part and income and rows.get("pat"):
            i = part[0]
            facts["part_year"] = {"period": periods[i].removeprefix("part "), "income": income[i], "pat": rows["pat"][i]}
        facts["sebi_table"] = table
        # per-share figures of the latest full year, for P/E and P/B at the price band (worked out in refresh_ipos)
        for name in PER_SHARE:
            if latest is not None and rows.get(name):
                facts[f"{name}_latest"] = rows[name][latest]
        fresh = re.search(r"fresh\s+issue.{0,400}?aggregating\s+up\s+to\s+(?:₹|rs\.?)\s*([\d,]+(?:\.\d+)?)\s*(million|lakhs?|lacs?|crores?)",
                          text, re.I | re.S)
        if fresh:
            facts["fresh_issue_crore"] = round(_number(fresh.group(1)) * _to_crore(fresh.group(2)), 2)
        uses = objects_of_offer(text, table["unit_to_crore"])
        if uses:
            facts["uses"] = uses
    # the numbered risks under a "Risk factors" heading, written in sentences (not the capitalised notices)
    for heading in re.finditer(r"risk factors", text, re.I):
        listed = [x.strip() for x in re.findall(r"\n\s*\d{1,2}\.\s+([A-Z][^\n]{30,240})",
                                                text[heading.end(): heading.end() + 8000]) if not x.isupper()]
        if len(listed) >= 3:
            facts["risks"] = listed[:8]
            break
    return facts


# ---------------- the whole step ----------------
def update(live: dict[str, dict], base: Path, wait_seconds: float = 3, get=_get, wait=time.sleep, say=print,
           rows: list[dict] | None = None) -> dict:
    """For each main-board IPO in `live` ({folder: facts}), make sure its SEBI PDF is saved, and return
    {folder: official facts}. Downloads only what is missing. Problems are reported, never guessed around."""
    found: dict[str, dict] = {}
    wanted = {f: x for f, x in live.items() if str(x.get("board", "")).lower() != "sme" and x.get("company")}
    if not wanted:
        return found
    missing = [f for f in wanted if not (base / f / PDF_NAME).exists()]
    if missing and rows is None:
        rows = listing(get)
    rows = rows or []
    for folder, facts in sorted(wanted.items()):
        target, record = base / folder / PDF_NAME, base / folder / SOURCE_NAME
        if not target.exists():
            row = match(facts["company"], rows)
            if not row or not row["pdf"]:
                say(f"  SEBI: no red herring document found for {facts['company']}")
                continue
            wait(wait_seconds)
            body = get(row["pdf"])
            if not body.startswith(b"%PDF"):
                say(f"  SEBI: {facts['company']}: the link did not give a PDF")
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(body)
            record.write_text(json.dumps({"link": row["pdf"], "listing_title": row["title"], "filed_on": row["date"],
                                          "detail_page": row["detail"], "bytes": len(body),
                                          "downloaded_at": datetime.now().astimezone().isoformat(timespec="seconds")},
                                         indent=1), encoding="utf-8")
            say(f"  SEBI: saved the abridged prospectus of {facts['company']} ({len(body) // 1024} KB)")
        try:
            source = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
            official = read_prospectus(target.read_bytes())
        except Exception as problem:                     # a broken PDF must not stop the other IPOs
            say(f"  SEBI: {facts['company']}: the PDF could not be read ({problem})")
            continue
        official["sebi_link"] = source.get("link", "")
        official["sebi_filed_on"] = source.get("filed_on", "")
        found[folder] = official
    return found


def valuation(facts: dict) -> dict:
    """P/E and P/B at the top of the price band (pre-issue per-share figures from the filing), and the share of the
    issue that existing owners sell. Each only when its inputs are known; never guessed."""
    out: dict = {}
    prices = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", str(facts.get("price_band", "")))]
    top = max(prices) if prices else None
    eps, nav = facts.get("eps_latest"), facts.get("nav_latest")
    if top and type(eps) in (int, float) and eps > 0:
        out["pe"] = round(top / eps, 1)
    elif top and type(eps) in (int, float):
        out["pe"] = 0.0                                   # a loss: auto_score reads this as "no earnings to value"
    if top and type(nav) in (int, float) and nav > 0:
        out["pb"] = round(top / nav, 2)
    fresh, size = facts.get("fresh_issue_crore"), facts.get("issue_size_crore")
    if type(fresh) in (int, float) and type(size) in (int, float) and size > 0 and 0 <= fresh <= size * 1.02:
        out["ofs_percent"] = round(max(0.0, (1 - fresh / size) * 100), 1)
    return out


# ---------------- prospectuses the owner saved (SME issues are filed with NSE/BSE, not SEBI) ----------------
SAVED_CACHE = "saved_prospectus_facts.json"


def which_ipo(text: str, live: dict[str, dict]) -> str | None:
    """The live IPO a prospectus belongs to: its company name appears on the first pages. None if unsure."""
    words = name_key(text[:6000])
    hits = [f for f, x in live.items() if name_key(str(x.get("company", ""))) and
            re.search(r"\b" + r"\s+".join(w.rstrip("s") + "s?" for w in name_key(str(x["company"])).split()) + r"\b", words)]
    return hits[0] if len(hits) == 1 else None


def from_saved_pdfs(inbox: Path, live: dict[str, dict], base: Path, say=print) -> dict:
    """{folder: facts} from prospectus PDFs (RHP, DRHP or abridged) the owner saved into the inbox. Each file is read
    once; its facts are kept in data/ipo/<folder>/saved_prospectus_facts.json with the file's name and size."""
    found: dict[str, dict] = {}
    for pdf in sorted(inbox.glob("*.pdf"), key=lambda p: p.stat().st_mtime):
        stamp = {"file": pdf.name, "bytes": pdf.stat().st_size}
        cached = next((json.loads(c.read_text(encoding="utf-8")) for c in base.glob(f"*/{SAVED_CACHE}")
                       if json.loads(c.read_text(encoding="utf-8")).get("stamp") == stamp), None)
        if cached and cached.get("folder") in live:
            found[cached["folder"]] = cached["facts"]
            continue
        try:
            body = pdf.read_bytes()
            text = pdf_text(body)
        except Exception as problem:                                  # a broken file must not stop the rest
            say(f"  {pdf.name}: could not be read as a PDF ({problem})")
            continue
        folder = which_ipo(text, live)
        if not folder:
            say(f"  {pdf.name}: no open or coming IPO's name found on its first pages; not used")
            continue
        facts = read_prospectus(body)
        if not facts.get("income_by_year"):
            say(f"  {pdf.name}: matched {live[folder]['company']}, but its financial summary table could not be read")
        facts["sebi_link"] = f"prospectus saved by you: {pdf.name}"
        facts["sebi_filed_on"] = datetime.fromtimestamp(pdf.stat().st_mtime).date().isoformat()
        facts["document"] = "saved prospectus"
        (base / folder).mkdir(parents=True, exist_ok=True)
        (base / folder / SAVED_CACHE).write_text(json.dumps({"stamp": stamp, "folder": folder, "facts": facts},
                                                            default=str), encoding="utf-8")
        say(f"  {pdf.name}: read as the prospectus of {live[folder]['company']}")
        found[folder] = facts
    return found


# ---------------- new IPOs found on SEBI itself (plan section 10) ----------------
DATE_WORDS = r"(?:[A-Za-z]+,\s*)?([A-Za-z]+\s+\d{1,2},\s*\d{4})"
OPENS = re.compile(r"BID\s*/\s*(?:OFFER|ISSUE)\s+OPENS\s+ON\W{0,6}" + DATE_WORDS, re.I)
CLOSES = re.compile(r"BID\s*/\s*(?:OFFER|ISSUE)\s+CLOSES\s+ON\W{0,6}(?:\(\d\))?\W{0,6}" + DATE_WORDS, re.I)


def _day(text: str) -> str:
    try:
        return datetime.strptime(re.sub(r"\s+", " ", text.replace(",", ", ")).replace(" ,", ",").strip()
                                 .replace(",  ", ", "), "%B %d, %Y").date().isoformat()
    except ValueError:
        return ""


def bid_dates(text: str) -> tuple[str, str]:
    """(open, close) as YYYY-MM-DD from the prospectus' bid/offer programme; "" when not stated."""
    flat = re.sub(r"\s+", " ", text)
    opens, closes = OPENS.search(flat), CLOSES.search(flat)
    return (_day(opens.group(1)) if opens else "", _day(closes.group(1)) if closes else "")


def listing(get=_get) -> list[dict]:
    rows = parse_listing(get(LISTING).decode("utf-8", errors="replace"))
    if not rows:
        raise SebiError("SEBI's list of red herring documents could not be read (the page layout may have changed)")
    return rows


def company_name(title: str) -> str:
    """'TMC TRANSFORMERS (INDIA) LIMITED - RHP' -> 'TMC Transformers (India)'."""
    name = re.sub(r"\s*[-–]\s*(rhp|red herring.*|abridged.*)$", "", title.strip(), flags=re.I)
    name = re.sub(r"\s+(limited|ltd\.?)$", "", name, flags=re.I).strip()
    return " ".join(w if not w.isupper() or len(w) <= 3 else w.title() for w in name.split()) if name.isupper() else name


def discover(rows: list[dict], known: dict[str, dict], base: Path, today_iso: str, folder_of, wait_seconds: float = 3,
             get=_get, wait=time.sleep, say=print, days_back: int = 30) -> dict[str, dict]:
    """{folder: facts} for main-board IPOs in SEBI's list that are not known yet and whose bidding has not closed.
    Their PDFs are saved like the others, so update() reads their figures next."""
    found: dict[str, dict] = {}
    newest_first = [r for r in rows if r["pdf"] and (datetime.fromisoformat(today_iso) - datetime.fromisoformat(r["date"])).days <= days_back]
    known_names = [str(x.get("company", "")) for x in known.values()]
    for row in newest_first:
        name = company_name(row["title"])
        if any(match(k, [row]) for k in known_names) or any(match(name, [{"title": f["company"]}]) for f in found.values()):
            continue
        folder = folder_of(name)
        target, record = base / folder / PDF_NAME, base / folder / SOURCE_NAME
        if not target.exists():
            wait(wait_seconds)
            body = get(row["pdf"])
            if not body.startswith(b"%PDF"):
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(body)
            record.write_text(json.dumps({"link": row["pdf"], "listing_title": row["title"], "filed_on": row["date"],
                                          "detail_page": row["detail"], "bytes": len(body),
                                          "downloaded_at": datetime.now().astimezone().isoformat(timespec="seconds")},
                                         indent=1), encoding="utf-8")
        try:
            opens, closes = bid_dates(pdf_text(target.read_bytes()))
        except Exception as problem:                     # a broken PDF must not stop the rest
            say(f"  SEBI: {name}: the PDF could not be read ({problem})")
            continue
        if not closes or closes < today_iso:
            continue                                     # over already, or dates not stated: not shown as live
        found[folder] = {"company": name, "board": "Mainboard", "status": "Open" if opens and opens <= today_iso else "Upcoming",
                         "open_date": opens, "close_date": closes, "listing_date": "", "price_band": "", "lot": None,
                         "link": row["detail"], "detail_page": False, "found_on_sebi": True,
                         "saved_on": f"SEBI list read {today_iso}"}
        say(f"  SEBI: new IPO found: {name} (bidding {opens or 'not known'} to {closes})")
    return found
