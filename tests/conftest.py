"""
conftest.py

WHAT IT DOES : When the research folder is on this PC (research/, kept apart from the tool, never in git or Docker),
               puts its modules on the path so the few tool tests that also check a research script can run them.
               Where research/ is absent (Docker, a fresh copy from git) those tests skip themselves.
WHY NEEDED   : Owner (3 Dec 2026): research kept separate, but recognised when it is required.
CHANGE IT    : never, unless research/research_paths.py moves.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT (3 Dec 2026).
"""
import sys
from pathlib import Path

RESEARCH = Path(__file__).resolve().parents[1] / "research"
if (RESEARCH / "research_paths.py").is_file():
    sys.path.insert(0, str(RESEARCH))
    import research_paths  # noqa: E402,F401
