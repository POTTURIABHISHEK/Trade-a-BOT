"""
analyse_ipo.py

WHAT IT DOES : Runs the IPO analysis: get the prospectus, point to the pages, make the figure sheet, write the report.
WHY NEEDED   : One simple place for the owner to start each step.
CHANGE IT    : when a step is added, or the dashboard takes over from this window.
BUILD STAGE  : 6 (Market sections)
STATUS       : BUILT, tested with a made-up PDF and made-up figures. Not yet tried on a real prospectus.
RUN          : double-click "IPO Analysis.bat", or: python -I ipo_analysis/analyse_ipo.py

It gives APPLY or DENY by the written checks, not yet tested on past IPOs. It never applies for an IPO itself.
"""
import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

import fetch_prospectus as fetch                                          # noqa: E402
import ipo_checks                                                         # noqa: E402
import ipo_scorecard                                                      # noqa: E402

IPO_DATA = ROOT / "data" / "ipo"
NOT_COVERED = ("Management quality, industry outlook, honesty of the accounts, dealings with related companies, "
               "pledged shares, subscription figures, market mood, and anything not in the prospectus.")


def figure_sheet(company: str) -> str:
    out = [f"# Figures for {company}. Fill each one from the prospectus, with the PDF page number.",
           "# Leave a figure as it is if you cannot find it: it then counts as UNKNOWN.",
           "# Use one money unit everywhere (for example Rs crore). Do not use commas inside a number.",
           "# Three-year figures look like:  value = [120.5, 150, 181.2]", "",
           "lender = false   # true for a bank or lending company", ""]
    for key, (kind, text) in ipo_checks.FIELDS.items():
        empty = {"three": "[]", "number": '""', "word": '""'}[kind]
        out += [f"# {text}", f"[{key}]", f"value = {empty}", "page = 0", ""]
    return "\n".join(out)


def report_page(company: str, source: dict, entries: dict, lender: bool) -> str:
    checks = ipo_checks.run_checks(entries, lender)
    result, reason = ipo_checks.result_of(checks, lender)
    decision = ipo_checks.decision_of(result)
    why = {"Serious concerns": "a serious fault was found", "Mostly negative": "too many concerns",
           "Mixed": "not clearly good enough",
           "Not enough information": "it cannot be judged yet; this does not show the company is bad"}
    out = [f"# IPO analysis: {company}", "", f"## Decision: **{decision}**", "",
           f"Result on the checks: **{result}**" + (f" ({why[result]})" if result in why else "") + ". "
           + reason[0].upper() + reason[1:] + ".", "",
           "**This decision rule has not been tested on past IPOs.** It does not predict allotment, listing price or "
           "profit. The figures were entered by the owner; the tool did not check them against the pages.", ""]
    if lender:
        out += ["**This company is marked as a lender.** The extra checks a lender needs are not built.", ""]
    for title, marks in (("Serious and concerns", (ipo_checks.SERIOUS, ipo_checks.CONCERN)),
                         ("Good points", (ipo_checks.GOOD,)), ("Points to watch", (ipo_checks.WATCH,)),
                         ("Unknown or not applicable", (ipo_checks.UNKNOWN, ipo_checks.NOT_APPLY))):
        out += [f"## {title}", ""]
        out += [f"- **{c.name}** ({c.mark}): {c.why}" + (f" [PDF page {c.pages}]" if c.pages else "")
                for c in checks if c.mark in marks] or ["- none"]
        out.append("")
    out += ["## Not covered", "", NOT_COVERED, "", "## Source", "",
            f"{source.get('came_from', 'unknown')} (saved {source.get('saved_at', 'unknown')})"]
    return "\n".join(out) + "\n"


def add(company: str, where: str, base: Path = IPO_DATA, say=print) -> Path:
    folder = base / fetch.folder_name(company)
    if where.lower().startswith("http"):
        path = fetch.from_link(folder, where)
    else:
        path = fetch.from_file(folder, Path(where.strip('"')))
    say(f"Saved: {path}")
    say("Reading the pages. A long prospectus can take several minutes ...")
    import read_prospectus                                    # loaded only when a PDF is read
    found = read_prospectus.study(read_prospectus.pages_of(path))
    (folder / "where_to_look.md").write_text(read_prospectus.leads_page(company, found), encoding="utf-8")
    sheet = folder / "figures.toml"
    if not sheet.exists():                                    # entered figures are never overwritten
        sheet.write_text(figure_sheet(company), encoding="utf-8")
    say(f"Pages read: {found['pages']}; without readable text: {len(found['unread'])}")
    say(f"Now open:\n  {folder / 'where_to_look.md'}\n  {sheet}")
    return folder


def report(company: str, base: Path = IPO_DATA, say=print) -> Path:
    folder = base / fetch.folder_name(company)
    try:
        entries = tomllib.loads((folder / "figures.toml").read_text(encoding="utf-8-sig"))
        source = json.loads((folder / "source.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise fetch.ProspectusError("add the prospectus first (step 1)") from None
    except tomllib.TOMLDecodeError as problem:
        raise fetch.ProspectusError(f"the figure sheet has a typing mistake: {problem}") from None
    page = report_page(company, source, entries, entries.get("lender") is True)
    target = folder / "analysis_report.md"
    target.write_text(page, encoding="utf-8")
    say(page)
    say(f"Saved: {target}")
    return target


def scorecard(company: str, base: Path = IPO_DATA, say=print) -> Path:
    """Makes an empty 100-point scorecard the first time; after that, rates every scorecard for the dashboard."""
    folder = base / fetch.folder_name(company)
    card = folder / "scorecard.toml"
    if not card.exists():
        folder.mkdir(parents=True, exist_ok=True)
        card.write_text(ipo_scorecard.blank_card(company), encoding="utf-8")
        say(f"Made an empty scorecard. Fill it, then choose 3 again:\n  {card}")
        return card
    return ipo_scorecard.build(base, say=say)


def main(ask=input, say=print) -> int:
    say("IPO ANALYSIS (APPLY or DENY by written checks; not yet tested on past IPOs)\n")
    say("1  Add a prospectus (download from a SEBI, NSE or BSE link, or use a saved file)")
    say("2  Make the analysis report from the figures you entered")
    say("3  100-point scorecard: make an empty one, or rate the filled ones for the dashboard")
    choice = ask("Type 1, 2 or 3: ").strip()
    if choice not in ("1", "2", "3"):
        say("Nothing done.")
        return 1
    company = ask("Company name: ").strip()
    try:
        if choice == "3":
            scorecard(company, say=say)
        elif choice == "1":
            add(company, ask("Paste the https link, or the full path of the saved file: ").strip(), say=say)
        else:
            report(company, say=say)
    except (fetch.ProspectusError, ValueError, OSError) as problem:
        say(f"STOPPED: {problem}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
