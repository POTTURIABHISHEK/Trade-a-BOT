"""Keeps the project organised: every code file explains itself, the guide matches, and no secrets are stored."""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from make_file_guide import FIELDS, ROOT as GUIDE_ROOT, build_guide, code_files, describe, state   # noqa: E402


def test_every_code_file_explains_itself():
    wrong = {}
    for path in code_files():
        info = describe(path)
        missing = [f for f in FIELDS if not info.get(f)]
        if missing or state(info.get("STATUS", "")) == "Unclear":
            wrong[path.relative_to(GUIDE_ROOT).as_posix()] = missing or ["unclear STATUS"]
    assert wrong == {}


def test_file_names_say_what_they_do():
    bad_words = re.compile(r"(^|_)(v\d+|new|old2|final|temp|tmp|misc|stuff|copy\d)(_|$)")
    names = [p.stem for p in code_files()]
    python_names = [p.stem for p in code_files() if p.suffix == ".py"]
    assert [n for n in names if bad_words.search(n)] == []
    assert [n for n in python_names if not re.fullmatch(r"[a-z][a-z0-9_]+", n)] == []
    # React's usual style: a screen or part starts with a capital letter, other files with a small one
    assert [p.name for p in code_files() if p.suffix != ".py" and not re.fullmatch(r"[A-Za-z]+(\.test)?", p.stem)] == []


def test_every_code_folder_has_a_short_guide_or_is_tools():
    folders = {p.parent for p in code_files() if p.parent.name != "tools"}
    assert [str(f.relative_to(GUIDE_ROOT)) for f in folders if not (f / "README.md").is_file()] == []


def test_the_file_guide_is_up_to_date():
    saved = (ROOT / "docs" / "FILE_GUIDE.md").read_text(encoding="utf-8")
    assert saved == build_guide(), "run: python -I tools/make_file_guide.py"


def test_no_secret_files_are_in_the_project():
    risky = re.compile(r"(^\.env|\.pem$|\.key$|\.dat$|cookie|credential)", re.I)
    skip = {"data", "runtime", ".pytest_cache", "__pycache__", "node_modules", "dist"}
    found = []
    for folder, folders, files in os.walk(ROOT):
        folders[:] = [f for f in folders if f not in skip]        # does not even look inside them
        found += [str(Path(folder, f).relative_to(ROOT)) for f in files if risky.search(f)]
    # the one exception, asked for by the owner: the .env file holding the dashboard password, never committed
    assert [f for f in found if f != ".env"] == []


def test_git_is_told_to_ignore_the_env_file():
    assert ".env" in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
