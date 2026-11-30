import sqlite3
from contextlib import contextmanager

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp REAL NOT NULL,
    event_type TEXT NOT NULL,
    path TEXT,
    message TEXT,
    keyword TEXT,
    active INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS file_state (
    path TEXT PRIMARY KEY,
    position INTEGER NOT NULL,
    last_activity REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS monitored_paths (
    path TEXT PRIMARY KEY,
    enabled INTEGER NOT NULL,
    silence_threshold INTEGER NOT NULL
);
"""


class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        with self.get_connection() as conn:
            conn.executescript(SCHEMA_SQL)

    @contextmanager
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()
