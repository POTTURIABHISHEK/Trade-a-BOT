"""
database.py

WHAT IT DOES : Connects to the database: a single file (SQLite) for development, PostgreSQL on the server.
WHY NEEDED   : One place for all storage access.
CHANGE IT    : when you want to change the database.
BUILD STAGE  : 2 (Foundation)
STATUS       : BUILT (stage 2). SQLite is tested. THE POSTGRESQL PATH HAS NEVER BEEN RUN: no PostgreSQL
               was available. Run the journal tests against PostgreSQL before using it.
"""
import sqlite3
from contextlib import contextmanager
from pathlib import Path


class Database:
    def __init__(self, connection, kind: str):
        self._connection, self.kind = connection, kind

    def run(self, sql: str, values: tuple = ()) -> list[tuple]:
        """Write SQL with ? for values. Values are always passed separately, never pasted into the text."""
        if self.kind == "postgresql":
            sql = sql.replace("?", "%s")
        cursor = self._connection.execute(sql, values)
        return cursor.fetchall() if cursor.description else []

    @contextmanager
    def transaction(self):
        """Everything inside is saved together, or not at all."""
        if self.kind == "postgresql":
            with self._connection.transaction():
                yield
            return
        self._connection.execute("BEGIN IMMEDIATE")
        try:
            yield
        except BaseException:
            self._connection.execute("ROLLBACK")
            raise
        self._connection.execute("COMMIT")

    def close(self) -> None:
        self._connection.close()


def open_database(target) -> Database:
    """target is a file path (SQLite) or a postgresql:// address."""
    text = str(target)
    if text.startswith(("postgresql://", "postgres://")):
        import psycopg
        return Database(psycopg.connect(text, autocommit=True), "postgresql")
    Path(text).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(text, isolation_level=None, timeout=5)
    connection.execute("PRAGMA journal_mode=WAL")
    connection.execute("PRAGMA synchronous=FULL")     # a saved record must survive a power cut
    connection.execute("PRAGMA foreign_keys=ON")
    return Database(connection, "sqlite")
