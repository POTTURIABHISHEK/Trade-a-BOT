"""
single_instance.py

WHAT IT DOES : Lets only one copy of the tool run on this computer with the same runtime folder.
WHY NEEDED   : Two copies could send the same order twice.
CHANGE IT    : when you want to change how copies are blocked.
BUILD STAGE  : 2 (Foundation)
STATUS       : BUILT (stage 2). Tested on Windows only; the Linux path is untested.
               It cannot see a copy on ANOTHER computer or using another folder.
"""
import os
from pathlib import Path


class AlreadyRunning(Exception):
    pass


class SingleInstance:
    """The operating system releases the lock by itself if the program crashes."""

    def __init__(self, runtime_dir: Path):
        self.path = Path(runtime_dir) / "running.lock"
        self._file = None

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        handle = open(self.path, "a+b")
        try:
            if os.name == "nt":
                import msvcrt
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            handle.close()
            raise AlreadyRunning(f"another copy is already running ({self.path})") from error
        self._file = handle
        return self

    def __exit__(self, *exc):
        if self._file:
            if os.name == "nt":
                import msvcrt
                self._file.seek(0)
                msvcrt.locking(self._file.fileno(), msvcrt.LK_UNLCK, 1)
            self._file.close()
            self._file = None
