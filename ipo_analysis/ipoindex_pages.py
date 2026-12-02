"""
ipoindex_pages.py

WHAT IT DOES : Reads ipoindex.in pages that the owner saved from the browser: the list pages (home, mainboard, SME,
               upcoming) give each IPO's status, dates, price band, lot, issue size, subscription and GMP; an IPO's own
               page gives its business, financial figures, ratios, valuation, subscription by category, use of the
               money, and the site's strengths and risks.
WHY NEEDED   : The New IPOs panel needs live facts. ipoindex's terms forbid automated scraping without written
               permission, so the owner saves the pages (personal reading, allowed) and this file only reads them.
CHANGE IT    : when ipoindex changes its page layout (a figure then comes back as not found, never as a guess).
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT (2 Dec 2026), checked on pages saved that day. No network use here.

Everything read here is untrusted text from a web page: values are parsed into numbers or short strings only.
"""
import html as html_lib
import json
import re
from datetime import date

MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov",
                                      "dec"), start=1)}
STATUS_WORDS = {"open": "Open", "closing today": "Open", "closing-today": "Open", "upcoming": "Upcoming",
                "closed": "Closed", "allotted": "Closed", "allotment": "Closed", "listed": "Listed"}
NUMBER = r"(-?[\d,]+(?:\.\d+)?)"


def number(text) -> float | None:
    """'₹1,112.60 Cr' -> 1112.6. None when there is no number."""
    if text is None:
        return None
    found = re.search(NUMBER, str(text).replace("−", "-"))
    if not found:
        return None
    try:
        return float(found.group(1).replace(",", ""))
    except ValueError:
        return None


def plain_lines(page: str) -> list:
    page = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S | re.I)
    text = html_lib.unescape(re.sub(r"<[^>]+>", "\n", page))
    return [line.strip() for line in text.splitlines() if line.strip()]


def _short(text, most=300) -> str:
    return re.sub(r"\s+", " ", str(text)).strip()[:most]


def day_of(text: str, today: date) -> str:
    """'3 Dec' or 'December 3, 2026' -> '2026-12-03'. The year is guessed from today when missing."""
    text = text.strip().lower()
    long_form = re.search(r"([a-z]{3})[a-z]*\.?\s+(\d{1,2}),?\s+(\d{4})", text)
    short_form = re.search(r"(\d{1,2})\s+([a-z]{3})[a-z]*(?:\s+(\d{4}))?", text)
    if long_form and long_form.group(1) in MONTHS:
        month, day_number, year = MONTHS[long_form.group(1)], int(long_form.group(2)), int(long_form.group(3))
    elif short_form and short_form.group(2) in MONTHS:
        month, day_number = MONTHS[short_form.group(2)], int(short_form.group(1))
        year = int(short_form.group(3)) if short_form.group(3) else today.year
        if not short_form.group(3) and month - today.month > 6:
            year -= 1                                       # "28 Dec" seen in January
        elif not short_form.group(3) and today.month - month > 6:
            year += 1                                       # "3 Jan" seen in December
    else:
        return ""
    try:
        return date(year, month, day_number).isoformat()
    except ValueError:
        return ""


def status_of(text: str) -> str:
    return STATUS_WORDS.get(text.strip().lower(), "")


def slug_of(link: str) -> str:
    found = re.search(r"ipoindex\.in/ipo/([a-z0-9-]+)/?", link or "")
    return found.group(1) if found else ""


# ---------------------------------------------------------------- list pages
def _class_text(block: str, name: str) -> str:
    found = re.search(rf'class="[^"]*\b{name}\b[^"]*"[^>]*>(.*?)</(?:div|span|a)>', block, flags=re.S)
    return _short(html_lib.unescape(re.sub(r"<[^>]+>", " ", found.group(1)))) if found else ""


def parse_list_page(page: str, today: date) -> list:
    """Every IPO card on a saved list page."""
    found = []
    for match in re.finditer(r'<article class="hmcardsep-card[^"]*"([^>]*)>(.*?)</article>', page, flags=re.S):
        head, block = match.group(1), match.group(2)
        attribute = lambda name: html_lib.unescape(m.group(1)) if (m := re.search(rf'{name}="([^"]*)"', head)) else ""
        link = re.search(r'<h3><a href="([^"]+)"[^>]*>(.*?)</a>', block, flags=re.S)
        if not link:
            continue
        name = _short(html_lib.unescape(re.sub(r"<[^>]+>", "", link.group(2))), 120)
        period = re.findall(r'hmcardsep-timeline-value">(.*?)</div>', block, flags=re.S)
        start, _, end = (period[0] if period else "").partition("-")
        status = status_of(attribute("data-status").replace("-", " "))
        if not name or not status:
            continue
        found.append({
            "company": name, "slug": slug_of(link.group(1)), "link": link.group(1)[:300],
            "board": "SME" if attribute("data-type").lower() == "sme" else "Mainboard",
            "status": status, "sector": _class_text(block, "hmcardsep-sector"),
            "price_band": _class_text(block, "hmcardsep-price-band").replace("₹", "Rs "),
            "issue_size_crore": number(_class_text(block, "hmcardsep-issue")),
            "lot": int(number(_class_text(block, "hmcardsep-lot")) or 0),
            "subscription_times": number(_class_text(block, "hmcardsep-sub-value")),
            "gmp_percent": number(attribute("data-gmp-percent")),
            "open_date": day_of(start, today), "close_date": day_of(end, today),
            "listing_date": day_of(period[1], today) if len(period) > 1 else "",
        })
    return found


# ---------------------------------------------------------------- an IPO's own page
def _after(lines: list, label: str, start: int = 0, exact: bool = True) -> str:
    for i in range(start, len(lines) - 1):
        if (lines[i] == label) if exact else lines[i].startswith(label):
            return lines[i + 1]
    return ""


def _between(lines: list, first: str, last_words: tuple, most: int = 12) -> list:
    try:
        i = lines.index(first)
    except ValueError:
        return []
    out = []
    for line in lines[i + 1:]:
        if any(word in line for word in last_words):
            break
        out.append(_short(line))
    return out[:most]


def _years_in(paragraph: str, words: tuple) -> dict:
    """{'FY24': 392.14, ...} for 'Rs N crore in FYxx' found after one of the words in the paragraph."""
    out = {}
    for part in re.split(r"(?<=\.)\s+", paragraph):
        lowered = part.lower()
        if not any(word in lowered for word in words):
            continue
        for amount, year in re.findall(r"₹\s?" + NUMBER + r"\s*(?:crore|cr)\b[^₹]*?\b(FY\d{2})", part, flags=re.I):
            out.setdefault(year.upper(), float(amount.replace(",", "")))
    return out


def _financial_json(page: str) -> list:
    found = re.search(r'data-financials="(\[.*?\])"', page, flags=re.S)
    try:
        rows = json.loads(html_lib.unescape(found.group(1))) if found else []
    except ValueError:
        return []
    return [r for r in rows if isinstance(r, dict) and isinstance(r.get("year"), str)]


def parse_ipo_page(page: str, today: date) -> dict:
    """The facts on one IPO's page. A figure not found is left out, never guessed."""
    lines = plain_lines(page)
    text = " ".join(lines)
    facts = {}
    heading = re.search(r"<h1[^>]*>(.*?)</h1>", page, flags=re.S)
    title = _short(html_lib.unescape(re.sub(r"<[^>]+>", "", heading.group(1))), 120) if heading else ""
    if title not in lines:
        title = ""
    canonical = re.search(r'<link rel="canonical" href="([^"]+)"', page)
    facts["link"] = canonical.group(1)[:300] if canonical else ""
    facts["slug"] = slug_of(facts["link"])
    if title:
        facts["company"] = re.sub(r"\s+IPO$", "", title).strip()
        i = lines.index(title)
        head = lines[i + 1:i + 6]
        facts["board"] = "SME" if "SME" in head else "Mainboard"
        facts["status"] = next((status_of(l) for l in head if status_of(l)), "")
        facts["sector"] = next((l for l in head[2:] if not status_of(l) and l not in ("Book Build", "Fixed Price")
                                and "BSE" not in l and "NSE" not in l), "")
    for label, key in (("OPEN", "open_date"), ("CLOSE", "close_date"), ("LISTING", "listing_date")):
        if value := _after(lines, label):
            facts[key] = day_of(value, today)
    facts["price_band"] = _after(lines, "Price Band").replace("₹", "Rs ")
    facts["issue_size_crore"] = number(_after(lines, "Issue Size"))
    facts["lot"] = int(number(_after(lines, "Lot Size")) or 0)
    fresh, ofs = number(_after(lines, "Fresh Issue")), _after(lines, "Offer for Sale")
    total = number(_after(lines, "Total Issue")) or facts["issue_size_crore"]
    if total:
        facts["ofs_percent"] = 0.0 if ofs.strip().upper() in ("NA", "-", "–", "NIL") else \
            (round(100 * number(ofs) / total, 1) if number(ofs) is not None else None)
        if fresh is not None and facts["ofs_percent"] is None:
            facts["ofs_percent"] = round(100 * max(0.0, total - fresh) / total, 1)

    # subscription, times subscribed by category
    for label, key in (("QIB", "qib_times"), ("NII", "nii_times"), ("Retail (RII)", "retail_times")):
        start = lines.index("Subscription Breakdown") if "Subscription Breakdown" in lines else len(lines)
        value = _after(lines, label, start)
        if value.endswith("x"):
            facts[key] = number(value)
    if overall := re.search(r"Overall\s+" + NUMBER + r"x", text):
        facts["subscription_times"] = float(overall.group(1).replace(",", ""))
    if "Day-wise bidding status (BSE, NSE)" in lines:
        facts["subscription_as_of"] = _after(lines, "Day-wise bidding status (BSE, NSE)")[:40]

    # GMP (unofficial)
    gmp_today = re.search(r"Today’s GMP\s+₹\s?" + NUMBER + r"\s+([+-]?[\d.]+)%", text)
    gmp_high = re.search(r"Highest GMP\s+₹\s?" + NUMBER + r"\s+([+-]?[\d.]+)%", text)
    if gmp_today:
        facts["gmp_percent"] = float(gmp_today.group(2))
    if gmp_high:
        facts["gmp_high_percent"] = float(gmp_high.group(2))

    # financial figures: the written view first (it covers the latest year), the chart data as a fallback
    view = _between(lines, "IPOIndex Financial View", ("Total Income (", "Company Financials"), most=200)
    paragraph = " ".join(view)
    facts["income_by_year"] = _years_in(paragraph, ("total income", "revenue"))
    facts["pat_by_year"] = _years_in(paragraph, ("profit after tax", "pat ", "net profit"))
    rows = [r for r in _financial_json(page) if (r.get("totalIncome") or 0) > 0]
    for r in rows:
        facts["income_by_year"].setdefault(r["year"], r["totalIncome"])
        if r.get("pat"):
            facts["pat_by_year"].setdefault(r["year"], r["pat"])
    facts["ebitda_margin_by_year"] = {r["year"]: round(r["ebitdaMargin"], 2) for r in rows if r.get("ebitdaMargin")}
    if margin := re.search(r"EBITDA margin[^.%]*?" + NUMBER + r"%\s+in\s+(FY\d{2})", paragraph, flags=re.I):
        facts["ebitda_margin_by_year"][margin.group(2)] = float(margin.group(1))
    if quarter := re.search(r"For (Q\d|H\d|\d+M|nine months|six months) (FY\d{2}), total income was ₹\s?" + NUMBER +
                            r" crore with a net (?:profit|loss) of ₹\s?" + NUMBER, paragraph, flags=re.I):
        facts["part_year"] = {"period": f"{quarter.group(1)} {quarter.group(2)}",
                              "income": float(quarter.group(3).replace(",", "")),
                              "pat": float(quarter.group(4).replace(",", ""))
                              * (-1 if "net loss" in quarter.group(0).lower() else 1)}
    latest = rows[-1] if rows else {}
    if latest:
        facts["debt_equity"] = latest.get("debtEquity")
        facts["net_worth_crore"] = latest.get("netWorth")
    for key, pattern in (("roe", r"\bROE (?:at |of )?" + NUMBER + "%"), ("roce", r"\bROCE (?:at |of )?" + NUMBER + "%")):
        found = re.search(pattern, text)
        facts[key] = float(found.group(1)) if found else (latest.get(key) or None)
    if pe := re.search(r"P/E of\s+" + NUMBER + r"x", text):
        facts["pe"] = float(pe.group(1).replace(",", ""))
    if pb := re.search(r"P/B multiple of\s+" + NUMBER + r"x", text):
        facts["pb"] = float(pb.group(1).replace(",", ""))

    # customers, as written in the risks
    if top10 := re.search(r"top (?:ten|10) (?:clients|customers)[^.%]*?" + NUMBER + "%", text, flags=re.I):
        facts["top10_percent"] = float(top10.group(1))
    if one := re.search(r"(?:single|one|largest)[- ](?:client|customer)[^.]*?" + NUMBER + "%", text, flags=re.I):
        facts["largest_customer_percent"] = float(one.group(1))
    elif one := re.search(r"contributing " + NUMBER + r"% of (?:FY\d{2} )?revenue", text, flags=re.I):
        facts["largest_customer_percent"] = float(one.group(1))

    # use of the money
    uses = []
    if "Where Will the IPO Money Go?" in lines:
        i = lines.index("Where Will the IPO Money Go?")
        block = lines[i + 2:]
        end = next((k for k, l in enumerate(block) if l.startswith("Total Fund Requirement")), 0)
        k = 0
        while k + 3 < end + 1:
            name, amount = block[k], block[k + 1]
            if amount.startswith("₹") and k + 3 <= end:
                uses.append({"use": _short(name, 80), "crore": number(amount), "what": _short(block[k + 3], 160)})
                k += 4
            else:
                k += 1
    facts["uses"] = uses[:10]

    facts["strengths"] = _between(lines, "Strengths", ("Weaknesses", "Risks"))
    facts["risks"] = next((_between(lines, l, ("Company Details",)) for l in lines if l.startswith("Weaknesses")), [])
    about = next((lines[k + 1] for k, l in enumerate(lines) if l.endswith("Company Details")), "")
    facts["about"] = _short(about, 600)
    if manager := re.search(r"([A-Z][A-Za-z&' ]{2,80}?(?:Private Limited|Limited|Ltd|LLP))\.? (?:is|are) the "
                            r"(?:sole )?book[- ]running lead manager", text):
        facts["lead_manager"] = _short(manager.group(1), 100)
    if promoters := re.search(r"is promoted by ([^.]{3,200})\.", text):
        facts["promoters"] = _short(promoters.group(1), 200)
    return {k: v for k, v in facts.items() if v not in (None, "", [], {})}


def kind_of(page: str) -> str:
    if 'data-financials="' in page or "IPO Highlights & Issue Structure" in page:
        return "ipo"
    if '<article class="hmcardsep-card' in page:
        return "list"
    return ""
