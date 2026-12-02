"""
read_prospectus.py

WHAT IT DOES : Takes the text out of a prospectus page by page and finds important parts, figures and warning words.
WHY NEEDED   : A prospectus is hundreds of pages; the owner needs to be sent to the right page.
CHANGE IT    : when prospectuses use other headings or words.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT, tested with a made-up PDF. Not yet tried on a real prospectus.

It only points to pages and copies lines. It never turns a line into a figure and never judges a warning word.
"""
import re
from pathlib import Path

from pypdf import PdfReader

PARTS = {
    "Risk factors": "risk factors",
    "What the money is for": "objects of the (offer|issue)",
    "Basis for the price": "basis for (the )?(offer|issue) price",
    "Business": "our business",
    "Restated accounts": "restated (consolidated )?(financial (information|statements)|summary)",
    "Legal cases": "outstanding litigation",
    "Promoters": "our promoters? and promoter group",
    "Management's discussion": "management.?s discussion and analysis",
    "Capital structure": "capital structure",
}
FIGURES = {
    "revenue": r"revenue from operations",
    "profit_after_tax": r"(restated )?(profit|loss)( / \(?loss\)?)? (after tax|for the (year|period))",
    "operating_cash_flow": r"cash (flows? )?(generated )?(from|used in) operating activities",
    "borrowings": r"total borrowings",
    "net_worth": r"net ?worth",
    "return_on_net_worth": r"return on net ?worth|ronw",
    "price_to_earnings": r"p ?/ ?e ratio|price.to.earnings|industry p ?/ ?e",
    "offer_for_sale": r"offer for sale",
    "promoter_holding": r"(post.offer|post.issue).{0,60}(share ?holding|capital)",
    "general_purposes": r"general corporate purposes",
    "top_ten_customers": r"top (10|ten) customers",
    "legal_cases": r"(aggregate )?amount involved",
}
WARNINGS = {
    "Auditor's opinion": r"qualified opinion|adverse opinion|disclaimer of opinion|emphasis of matter",
    "Can the business continue": r"going concern",
    "Defaulter or barred": r"wil+ful defaulter|fraudulent borrower|debarred",
    "Criminal matters": r"criminal (proceeding|case|complaint)",
    "Pledged shares": r"pledge",
    "Delays or defaults": r"defaults? in (re)?payment|delay(s|ed)? in (the )?payment of statutory",
    "Cash flow": r"negative cash flows?",
}
LINES_KEPT = 8
LINE_LENGTH = 220


def pages_of(path: Path):
    """Yields (page number as the file counts it, text). One page at a time, to save memory."""
    reader = PdfReader(str(path))
    if reader.is_encrypted and not reader.decrypt(""):
        raise ValueError("the PDF is locked with a password")
    for number, page in enumerate(reader.pages, start=1):
        try:
            yield number, page.extract_text() or ""
        except Exception:                      # one damaged page must not lose the others; it is counted as unread
            yield number, ""


def study(pages) -> dict:
    """pages: (number, text) pairs. Returns what was found, always with page numbers."""
    found = {"pages": 0, "unread": [], "parts": {name: [] for name in PARTS},
             "figures": {name: [] for name in FIGURES}, "warnings": {name: [] for name in WARNINGS}}
    for number, text in pages:
        found["pages"] += 1
        if len(text.strip()) < 20:
            found["unread"].append(number)
            continue
        lines = [" ".join(line.split()) for line in text.splitlines() if line.strip()]
        contents_page = sum(bool(re.search(r"\.{5,}\s*\d+$", line)) for line in lines) >= 5
        for line in lines:
            low = line.lower()
            if not contents_page and len(line) < 140:
                for name, pattern in PARTS.items():
                    # a heading is a short line in capitals that holds the words
                    if line.isupper() and re.search(pattern, low) and number not in found["parts"][name]:
                        found["parts"][name].append(number)
            for name, pattern in FIGURES.items():
                # keep lines that also carry a number: those are the useful ones
                if re.search(pattern, low) and re.search(r"\d[\d,]*\.?\d*", low):
                    found["figures"][name].append((number, line[:LINE_LENGTH]))
            for name, pattern in WARNINGS.items():
                if re.search(pattern, low):
                    found["warnings"][name].append((number, line[:LINE_LENGTH]))
    for name, hits in found["figures"].items():
        # lines with the most numbers are most likely table rows
        best = sorted(hits, key=lambda h: (-len(re.findall(r"\d[\d,]*\.?\d*", h[1])), h[0]))
        found["figures"][name] = best[:LINES_KEPT]
    return found


def leads_page(company: str, found: dict) -> str:
    out = [f"# {company}: where to look in the prospectus", "",
           "Lines copied from the PDF. **They are pointers, not checked figures.** Open the page and read it. Page "
           "numbers are the PDF file's own count.", "",
           f"Pages: {found['pages']}. Pages with no readable text (possibly pictures or scans): {len(found['unread'])}"
           + (f", for example {', '.join(map(str, found['unread'][:15]))}." if found["unread"] else "."), "",
           "## Important parts", "", "| Part | Heading seen on pages |", "|---|---|"]
    out += [f"| {n} | {', '.join(map(str, p[:12])) or 'not found'} |" for n, p in found["parts"].items()]
    for title, group in (("Likely lines for the figures", "figures"), ("Warning words", "warnings")):
        out += ["", f"## {title}"]
        if group == "warnings":
            out += ["", "A warning word is not a warning by itself: the line may say the problem does not exist."]
        for name, hits in found[group].items():
            shown = hits[:LINES_KEPT]
            out += ["", f"### {name.replace('_', ' ')} ({len(hits)} line{'s' if len(hits) != 1 else ''}"
                    f"{', first ' + str(LINES_KEPT) if len(hits) > LINES_KEPT else ''})"]
            out += [f"- p. {page}: `{line.replace('`', chr(39))}`" for page, line in shown] or ["- nothing found"]
    return "\n".join(out) + "\n"
