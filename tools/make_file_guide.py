"""
make_file_guide.py

WHAT IT DOES : Builds docs/FILE_GUIDE.md from the description at the top of every code file.
WHY NEEDED   : The guide then cannot slowly become different from the files it describes.
CHANGE IT    : when you want the guide to show something else. To change a file's description, edit that file.
BUILD STAGE  : 3 (Sources and data quality)
STATUS       : BUILT (stage 3).
RUN          : python -I tools/make_file_guide.py
"""
import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE_FOLDERS = ["src/abhi_trader", "backtesting", "monitor", "tools"]
FIELDS = ["WHAT IT DOES", "WHY NEEDED", "CHANGE IT", "BUILD STAGE", "STATUS"]


SCREEN_FOLDER = "frontend/src"             # React and TypeScript; their header is the first /* */ comment


def code_files() -> list:
    found = [p for folder in CODE_FOLDERS for p in (ROOT / folder).rglob("*.py")]
    found += [p for p in (ROOT / SCREEN_FOLDER).rglob("*") if p.suffix in (".ts", ".tsx")]
    return sorted(found, key=lambda p: (p.parent.as_posix(), p.name))


def describe(path: Path) -> dict:
    """Reads the header fields. A field may continue on indented lines."""
    source = path.read_text(encoding="utf-8")
    if path.suffix == ".py":
        text = ast.get_docstring(ast.parse(source)) or ""
    else:
        comment = re.match(r"\s*/\*\n(.*?)\*/", source, re.S)
        text = comment.group(1) if comment else ""
    found, current = {}, None
    for line in text.splitlines():
        match = re.match(r"^([A-Z][A-Z ]+?)\s*:\s?(.*)$", line)
        if match:
            current = match.group(1)
            found[current] = match.group(2).strip()
        elif current and line.startswith(" "):
            found[current] += " " + line.strip()
        else:
            current = None
    return found


def state(status: str) -> str:
    for start, word in (("NOT BUILT", "Not built"), ("PARTLY BUILT", "Partly built"), ("BUILT", "Built")):
        if status.startswith(start):
            return word
    return "Unclear"


def build_guide() -> str:
    files = [(p, describe(p)) for p in code_files()]
    counts = {}
    for _, info in files:
        word = state(info.get("STATUS", ""))
        counts[word] = counts.get(word, 0) + 1
    out = ["# File guide: what each file is for", "",
           "**Made by `tools/make_file_guide.py`. Do not edit this page: edit the top of the code file, then run that tool.**", "",
           "Code files: " + ", ".join(f"{word.lower()} {n}" for word, n in sorted(counts.items())) + ". "
           "'Built' does not mean ready for trading: the top of each file states its limits."]
    folder = None
    for path, info in files:
        here = path.parent.relative_to(ROOT).as_posix()
        if here != folder:
            folder = here
            out += ["", f"## `{here}/`", "", "| File | State | What it does | Why it is needed | Change it | Stage |", "|---|---|---|---|---|---|"]
        cells = [f"`{path.name}`", state(info.get("STATUS", "")), info.get("WHAT IT DOES", "?"), info.get("WHY NEEDED", "?"),
                 info.get("CHANGE IT", "?"), info.get("BUILD STAGE", "?").split(" ")[0]]
        out.append("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
    out += ["", "## Settings you can change", "", "| File in `config/` | First line of the file |", "|---|---|"]
    for path in sorted((ROOT / "config").glob("*.toml")):
        out.append(f"| `{path.name}` | {path.read_text(encoding='utf-8').splitlines()[0].lstrip('# ')} |")
    out += ["", "## Other folders", "", "| Folder | What it is for |", "|---|---|",
            "| `frontend/` | The screens (React and TypeScript). Sample data only |",
            "| `docs/` | Plans, status, findings and guides. Start with `PROJECT_STATUS.md` |",
            "| `tests/unit/` | Checks single rules and calculations |",
            "| `tests/failure_drills/` | Practises Stop, crash, restart and other failures |",
            "| `tests/structure/` | Checks that the project stays organised |",
            "| `tests/security/` | Checks that the history downloader cannot leak the token |",
            "| `tests/replay/` | Not written yet |",
            "| `data/` | Copied data and check results. See `data/DATA_CATALOG.md` |",
            "| `deploy/` | AWS release and recovery steps. Nothing is deployed |",
            "| `runtime/` | Records made while running. Today only pretend runs |"]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    (ROOT / "docs" / "FILE_GUIDE.md").write_text(build_guide(), encoding="utf-8", newline="\n")
    print("docs/FILE_GUIDE.md updated")
