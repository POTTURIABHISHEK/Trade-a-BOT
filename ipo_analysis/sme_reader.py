"""
sme_reader.py

WHAT IT DOES : Reads an SME offer document (Red Herring Prospectus, Prospectus or Draft) by code and writes the same
               offer_document.json that offer_documents.py turns into facts: revenue, profit and EBITDA parts by year
               from the RESTATED profit and loss summary, net worth and borrowings from the restated assets and
               liabilities summary, EPS and NAV from "Basis for Issue Price", fresh and sale shares from the cover,
               the uses of the money and the main risks, each with the page it came from.
WHY NEEDED   : Owner (3 Dec 2026): automate the SME data. Copying 300-450 page documents by hand does not scale.
               Plan: docs/IPO_ANALYSIS_PLAN.md section 9 (SME documents found and read by the tool).
CHANGE IT    : when a document is refused that a person can read: add its label or date form here, with a test.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (3 Dec 2026), checked against four documents copied by hand on 3 Dec 2026. A figure is used ONLY
               when every check passes: one figure per period, profit below revenue, and the share count from
               profit / EPS agreeing with net worth / NAV within 12%. Anything else is refused with the reason, and
               the IPO stays "needs the document read by hand". Never guessed.
"""
import json
import re
from datetime import date
from pathlib import Path

TABLE_CHARS = 5000
MONTHS = {m: i for i, m in enumerate(("january", "february", "march", "april", "may", "june", "july", "august",
                                      "september", "october", "november", "december"), 1)}
MON = r"(january|february|march|april|may|june|july|august|september|october|november|december)"
DATE = re.compile(
    rf"(?P<a>{MON})\s+(?P<ad>\d{{1,2}})(?:st|nd|rd|th)?\s*,?\s*(?P<ay>20\d\d)"          # March 31, 2026
    rf"|(?P<bd>\d{{1,2}})(?:st|nd|rd|th)?\s+(?P<b>{MON})\s*,?\s*(?P<by>20\d\d)"          # 31st March, 2026
    r"|(?P<cd>\d{1,2})[./-](?P<cm>\d{1,2})[./-](?P<cy>20\d\d)",                         # 31/03/2026, 31.03.2026
    re.I)
FIGURE = re.compile(r"\(\d[\d,]*\.\d{2}\)|-?\d[\d,]*\.\d{2}|~|nil(?![a-z])", re.I)
ROWS = {
    "revenue": r"revenue\s*from\s*operations",
    "other_income": r"other\s*income",
    "pbt": r"profit\s*/?\s*\(?\s*loss\s*\)?\s*before\s*tax|profit\s*before\s*tax|net\s*profit\s*before\s*tax",
    "finance_cost": r"financ(?:e|ial)\s*costs?",
    "depreciation": r"depreciation",
    "pat": r"profit\s*/?\s*\(?\s*loss\s*\)?\s*after\s*tax|profit\s*after\s*tax|net\s*profit\s*after\s*tax(?:es)?"
           r"|net\s*profit\s*for\s*the\s*(?:period|year)|(?:restated\s*)?profit\s*(?:/\s*\(?\s*loss\s*\)?\s*)?"
           r"(?:for\s*the\s*(?:period|year)|attributable\s*to)",
}
PL_HEADING = r"(?:restated|summary)[^.]{0,80}?profit\s*(?:and|&)\s*loss|profit\s*(?:and|&)\s*loss\s*statement"
SHEET_HEADING = (r"(?:restated|summary)[^.]{0,80}?(?:as\s*sets\s*(?:and|&)\s*liabilities|balance\s*sheet)"
                 r"|statement\s*of\s*as\s*sets\s*(?:and|&)\s*liabilities")
SHEET_ROWS = {
    "share_capital": r"(?:equity\s*)?share\s*capital",
    "reserves": r"reserves\s*(?:and|&)\s*surplus|other\s*equity",
    "total_equity": r"(?:total\s*equity|total\s*shareholders?['’]?\s*funds?|net\s*worth)(?!\s*(?:and|&))",
    "long_borrowings": r"long[\s-]*term\s*borrowings",
    "short_borrowings": r"short[\s-]*term\s*borrowings",
}


class NotRead(Exception):
    """The document could not be read safely; the message says why."""


def when(m: re.Match) -> date:
    if m.group("a"):
        return date(int(m.group("ay")), MONTHS[m.group("a").lower()], int(m.group("ad")))
    if m.group("b"):
        return date(int(m.group("by")), MONTHS[m.group("b").lower()], int(m.group("bd")))
    return date(int(m.group("cy")), int(m.group("cm")), int(m.group("cd")))


def fy(d: date) -> str:
    return f"FY{str(d.year)[-2:]}"


def periods(head: str) -> list[date]:
    """The column dates in the order printed, each once."""
    out = []
    for m in DATE.finditer(re.sub(r"\s+", " ", head)):
        try:
            d = when(m)
        except ValueError:
            continue
        if d not in out:
            out.append(d)
    return out


def figures(text: str) -> list[float | None]:
    """Figures in a row. Spaces are dropped first, because the PDF splits numbers ("2,541.7 9"); every figure in these
    tables has two decimals, so the row still splits into the right numbers. A dash or Nil is nothing (None)."""
    out = []
    text = re.sub(r"(?<![\w.])[-–](?![\w.])", "~", text)                     # a dash on its own: nothing
    for tok in FIGURE.findall(re.sub(r"[ \t]+", "", text)):
        if tok in ("-", "~") or tok.lower() == "nil":
            out.append(None)
        elif tok.startswith("("):
            out.append(-float(tok.strip("()").replace(",", "")))
        else:
            out.append(float(tok.replace(",", "")))
    return out


def row(block: str, label: str, n: int, last: bool = False) -> list | None:
    """The n figures on the line that starts with `label` (or continues onto the next lines while the label wraps).
    With last=True the last such line wins (a "profit after tax" total printed after a sub-total)."""
    found = None
    for m in re.finditer(rf"(?im)^[ \t\w().]{{0,14}}?(?:{label})[^\n]*", block):
        rest = block[m.start():]
        lines = rest.split("\n")
        text, got = "", []
        for k, line in enumerate(lines[:4]):
            if k and got and re.match(r"\s*[A-Za-z(]", line):
                break
            piece = line[re.search(label, line, re.I).end():] if k == 0 else line
            piece = re.sub(r"\((?:[ivxlc]+\s*[-+]\s*[ivxlc]+|[ivxlc]+)\)", "", piece, flags=re.I)  # (III-IV)
            text += " " + piece
            got = figures(text)
            if len(got) >= n:
                break
        if len(got) == n or (len(got) > n and len(got) % n == 0):   # a second table set beside the first
            found = got[:n]
            if not last:
                return found
    return found


def find_table(pages: list[str], heading: str, first_row: str, n_min: int = 3):
    """Each (page number, block, head) of a table under `heading` whose first_row has n_min or more figures."""
    for p, text in enumerate(pages):
        for h in re.finditer(heading, text, re.I):
            block = (text[h.start():] + "\n" + (pages[p + 1] if p + 1 < len(pages) else ""))[:TABLE_CHARS]
            if re.search(r"\.{8,}", block[:300]):                    # the table of contents
                continue
            if not re.search(r"lakh", block[:1500], re.I):
                continue
            r = re.search(rf"(?im)^[ \t\w().]{{0,14}}?(?:{first_row})[^\n]*", block)
            if r and len(figures(block[r.start(): r.start() + 250])) >= n_min:
                yield p + 1, block, block[:r.start()]


def columns(head: str) -> list[str]:
    """Column labels from the table head: FY26 for a March 31 year end, 'part June 30, 2026' for a stub period."""
    out = []
    for d in periods(head):
        out.append(fy(d) if (d.month, d.day) == (3, 31) else f"part {d:%B} {d.day}, {d.year}")
    return out


def profit_and_loss(pages: list[str]) -> dict:
    """The first restated profit and loss table with two or more year ends and both a revenue and a profit row."""
    tried = []
    for page, block, head in find_table(pages, PL_HEADING, ROWS["revenue"]):
        try:
            return _profit_and_loss(page, block, head)
        except NotRead as why:
            tried.append(str(why))
    raise NotRead("no restated profit and loss summary could be read" + (f" ({'; '.join(tried[:2])})" if tried else ""))


def _profit_and_loss(page: int, block: str, head: str) -> dict:
    cols = columns(head)
    if len([c for c in cols if c.startswith("FY")]) < 2:
        raise NotRead(f"the profit and loss summary on page {page} does not show two or more year ends ({cols})")
    out = {"page": page, "columns": cols}
    stop = re.search(r"earnings\s*per\s*(?:equity\s*)?share", block, re.I)
    body = block[: stop.start()] if stop else block
    for name, label in ROWS.items():
        got = row(body, label, len(cols), last=(name == "pat"))
        if got is not None:
            out[name] = dict(zip(cols, got))
    for need in ("revenue", "pat"):
        if need not in out:
            raise NotRead(f"the profit and loss summary on page {page} has no row for {need} with "
                          f"{len(cols)} figures")
    return out


def assets_and_liabilities(pages: list[str], latest: str) -> dict:
    """The first restated assets and liabilities table with a `latest` year-end column and a share capital row."""
    for page, block, head in find_table(pages, SHEET_HEADING, SHEET_ROWS["share_capital"], n_min=2):
        cols = columns(head)
        if latest not in cols:
            continue
        out = {"page": page, "columns": cols}
        for name, label in SHEET_ROWS.items():
            got = row(block, label, len(cols))
            if got is not None:
                out[name] = dict(zip(cols, got))
        if "share_capital" in out:
            return out
    raise NotRead(f"no restated assets and liabilities summary with a {latest} column and a share capital row")


def per_share(pages: list[str], latest: date) -> dict:
    """EPS and NAV of the latest year end from 'Basis for Issue / Offer Price' (both are compulsory there)."""
    want = re.compile(rf"(?:{latest:%B}\s+{latest.day}(?:st|nd|rd|th)?\s*,?\s*{latest.year}"
                      rf"|{latest.day}(?:st|nd|rd|th)?\s+{latest:%B}\s*,?\s*{latest.year}"
                      rf"|{latest.day:02d}[./-]{latest.month:02d}[./-]{latest.year}"
                      rf"|FY\s*{latest.year - 1}\s*-\s*{str(latest.year)[-2:]})", re.I)
    out = {}
    for p, text in enumerate(pages):
        if not re.search(r"basis\s*for\s*(?:the\s*)?(?:issue|offer)\s*price", text, re.I) or re.search(r"\.{8,}", text):
            continue
        window = "\n".join(pages[p: p + 4])
        for key, phrase in (("eps_latest", r"earnings?\s*per\s*(?:equity\s*)?share"),
                            ("nav_latest", r"net\s*asset\s*value")):
            if key in out:
                continue
            start = re.search(phrase, window, re.I)
            if not start:
                continue
            for line in window[start.end(): start.end() + 2500].split("\n"):
                if want.search(line):
                    got = figures(want.sub(" ", line))
                    if got and got[0] is not None:
                        out[key], out[key + "_page"] = got[0], p + 1
                        break
        if "eps_latest" in out and "nav_latest" in out:
            break
    return out


def issue_shares(pages: list[str]) -> dict:
    cover = re.sub(r"\s+", " ", " ".join(pages[:2]))
    found = [int(x.replace(",", "")) for x in re.findall(r"up\s*to\s*([\d,]{5,})\s*\*?\s*equity\s*shares", cover, re.I)]
    if not found:
        raise NotRead("the cover page does not state the number of shares offered")
    fresh = found[0]
    if len(found) >= 3 and found[0] + found[1] == found[2]:
        return {"fresh_shares": fresh, "ofs_shares": found[1]}
    if len(found) >= 2 and found[1] == fresh:
        return {"fresh_shares": fresh, "ofs_shares": 0}
    raise NotRead(f"the cover's share counts do not add up ({found[:3]})")


def uses_of_money(pages: list[str]) -> list[dict]:
    """The named objects with their amounts (Rs lakh), only when the table is complete: it must end with the
    'General corporate purposes' row, which is always last. Otherwise none (not known)."""
    for p, text in enumerate(pages):
        if not re.search(r"(?m)^\s*OBJECTS?\s*OF\s*THE\s*(?:ISSUE|OFFER)\s*$", text) or re.search(r"\.{8,}", text):
            continue
        window = "\n".join(pages[p: p + 3])
        for start in re.finditer(r"utili[sz]ation\s*of\s*(?:the\s*)?(?:net\s*proceeds|funds)|requirement\s*of\s*funds"
                                 r"|in\s*the\s*manner\s*set\s*forth\s*below|deployed\s*in\s*accordance"
                                 r"|proposed\s*to\s*be\s*used\s*in\s*the\s*manner", window, re.I):
            uses = _uses_table(window[start.end(): start.end() + 4000])
            if uses:
                return uses
    return []


def _uses_table(text: str) -> list[dict]:
    """The rows before 'General corporate purposes'; [] if that row never comes (the table was not complete)."""
    uses, label = [], ""
    for line in text.split("\n"):
        if re.search(r"general\s*corporate", line, re.I):
            return uses
        amount = re.search(r"(\d[\d,]*\.\d{2})", line)
        if re.search(r"gross\s*proceeds|net\s*proceeds|issue\s*(?:related\s*)?expenses|^\s*total", line, re.I) \
                or (not amount and len(line.strip()) > 105):          # a sentence, not a table row
            label = ""
            continue
        words = re.sub(r"\bFY\b|(?<!\w)[-–](?!\w)", " ", re.sub(r"[\d,.\[\]●*%()]+", " ", line))
        words = re.sub(r"\s+", " ", words).strip()
        if len(words) >= 4 and not re.match(r"(?i)(?:sr|s)?\.?\s*no\b|particulars|amount|estimated|₹|page\s*of\b",
                                            words):
            label = (label + " " + words).strip()
        if amount and label:
            uses.append({"use": re.sub(r"^\d+\s*[.)]?\s*", "", label).strip(" ;:")[:160],
                         "lakh": float(amount.group(1).replace(",", ""))})
            label = ""
    return []


def risks(pages: list[str]) -> list[str]:
    text = "\n".join(pages)
    starts = [m.start() for m in re.finditer(r"(?m)^\s*(?:SECTION\s*[IVX]+\s*[:–-]\s*)?RISK\s*FACTORS\s*$", text)]
    body = text[starts[-1]:] if starts else ""
    inner = re.search(r"internal\s*risk", body, re.I)
    body = body[inner.start():] if inner else body
    out, want = [], 1
    for n, head in re.findall(r"(?m)^\s*(\d{1,2})\.\s+([A-Z][^\n]{20,}(?:\n[^\n]{5,}){0,2})", body[:150000]):
        if int(n) != want:
            continue
        head = re.sub(r"\s+", " ", head)
        out.append((head.split(". ")[0] if len(head) > 220 else head).strip()[:220])
        want += 1
        if want > 8:
            break
    return out


def cover(pages: list[str]) -> dict:
    first = re.sub(r"\s+", " ", " ".join(pages[:2]))
    kind = re.search(r"(draft\s*red\s*herring\s*prospectus|red\s*herring\s*prospectus|draft\s*prospectus|prospectus)"
                     r"\s*dated\s*:?\s*", first, re.I)
    if not kind:
        raise NotRead("the cover does not say which document this is (Red Herring Prospectus, Prospectus or draft)")
    d = DATE.search(first[kind.end(): kind.end() + 40])
    name = " ".join(w.capitalize() for w in kind.group(1).lower().split())
    return {"document": name, "dated": when(d).isoformat() if d else ""}


def read(pages: list[str], link: str, read_on: str) -> dict:
    """offer_document.json from the document's pages. Raises NotRead with the reason when a check fails."""
    doc = cover(pages)
    pl = profit_and_loss(pages)
    years = [c for c in pl["columns"] if c.startswith("FY")]
    latest = years[0]
    sheet = assets_and_liabilities(pages, latest)
    at = latest
    if "total_equity" in sheet and sheet["total_equity"].get(at):
        worth = sheet["total_equity"][at]
    elif sheet.get("share_capital", {}).get(at) and at in sheet.get("reserves", {}):
        worth = round(sheet["share_capital"][at] + (sheet["reserves"][at] or 0), 2)
    else:
        raise NotRead(f"net worth for {latest} is not shown on page {sheet['page']}")
    borrow = sum((sheet.get(k, {}).get(at) or 0) for k in ("long_borrowings", "short_borrowings"))
    revenue, pat = pl["revenue"], pl["pat"]
    for y in years:
        if not revenue.get(y) or revenue[y] <= 0 or pat.get(y) is None or pat[y] >= revenue[y]:
            raise NotRead(f"{y}: revenue {revenue.get(y)} and profit {pat.get(y)} do not make sense together")
    shares = per_share(pages, date(2000 + int(latest[2:]), 3, 31))
    if "eps_latest" not in shares or "nav_latest" not in shares:
        raise NotRead("EPS or NAV of the latest year was not found under 'Basis for Issue Price'")
    by_profit = pat[latest] * 1e5 / shares["eps_latest"] if shares["eps_latest"] else 0
    by_worth = worth * 1e5 / shares["nav_latest"] if shares["nav_latest"] else 0
    if not by_profit or not by_worth or abs(by_profit / by_worth - 1) > 0.12:
        raise NotRead(f"check failed: profit / EPS gives {by_profit:,.0f} shares but net worth / NAV gives "
                      f"{by_worth:,.0f}; the figures may be from different tables")
    out = {**doc, "link": link,
           "copied": f"Read by code (ipo_analysis/sme_reader.py) on {read_on}. Checks passed: one figure per period, "
                     "profit below revenue, profit/EPS and net worth/NAV give the same share count.",
           "pages": {"profit and loss": pl["page"], "assets and liabilities": sheet["page"],
                     "EPS": shares["eps_latest_page"], "NAV": shares["nav_latest_page"]},
           "years": years, "revenue": {y: revenue[y] for y in years}, "pat": {y: pat[y] for y in years},
           "net_worth": worth, "borrowings": round(borrow, 2),
           "eps_latest": shares["eps_latest"], "nav_latest": shares["nav_latest"], **issue_shares(pages)}
    for part in ("pbt", "finance_cost", "depreciation", "other_income"):
        if part in pl:
            out[part] = {y: (pl[part].get(y) or 0.0) for y in years}
    stub = [c for c in pl["columns"] if c.startswith("part ")]
    if stub and pl["revenue"].get(stub[0]) and pl["pat"].get(stub[0]) is not None:
        out["part"] = {"period": stub[0].removeprefix("part "), "revenue": pl["revenue"][stub[0]], "pat": pl["pat"][stub[0]]}
    uses = uses_of_money(pages)
    if uses:
        out["uses"] = uses
    found = risks(pages)
    if found:
        out["risks"] = found
    return out


def pdf_pages(path: Path) -> list[str]:
    """Each page's text, kept beside the PDF (offer_document.pages.json) so a long document is read once."""
    cache = path.with_suffix(".pages.json")
    if cache.is_file() and cache.stat().st_mtime >= path.stat().st_mtime:
        return json.loads(cache.read_text(encoding="utf-8"))
    from pypdf import PdfReader
    pages = [(pg.extract_text() or "") for pg in PdfReader(str(path)).pages]
    cache.write_text(json.dumps(pages), encoding="utf-8")
    return pages
