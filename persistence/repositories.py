from typing import Iterable, Optional
from persistence.database import Database


class EventRepository:
    def save_event(self, event) -> None:
        raise NotImplementedError

    def list_events(self, active_only: bool = False) -> Iterable:
        raise NotImplementedError


class FileStateRepository:
    def save(self, path: str, position: int, last_activity: float) -> None:
        raise NotImplementedError

    def load(self, path: str) -> Optional[tuple]:
        raise NotImplementedError


class SQLiteEventRepository(EventRepository):
    def __init__(self, db: Database):
        self.db = db

    def save_event(self, event) -> None:
        with self.db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO events (timestamp, event_type, path, message, keyword, active)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    event.timestamp,
                    getattr(event, "event_type", event.__class__.__name__).value
                    if hasattr(event, "event_type")
                    else event.__class__.__name__,
                    getattr(event, "path", None),
                    getattr(event, "line", None),
                    getattr(event, "keyword", None),
                    1,
                ),
            )

    def list_events(self, active_only: bool = False):
        query = "SELECT * FROM events"
        if active_only:
            query += " WHERE active = 1"

        with self.db.get_connection() as conn:
            return conn.execute(query).fetchall()
        
    def deactivate_events_for_path(self, path_prefix: str) -> None:
        with self.db.get_connection() as conn:
            conn.execute(
                """
                UPDATE events
                SET active = 0
                WHERE path LIKE ? AND active = 1
                """,
                (path_prefix,),
            )


class SQLiteFileStateRepository(FileStateRepository):
    def __init__(self, db: Database):
        self.db = db

    def save(self, path: str, position: int, last_activity: float) -> None:
        with self.db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO file_state (path, position, last_activity)
                VALUES (?, ?, ?)
                ON CONFLICT(path)
                DO UPDATE SET position=excluded.position,
                              last_activity=excluded.last_activity
                """,
                (path, position, last_activity),
            )

    def load(self, path: str) -> Optional[tuple]:
        with self.db.get_connection() as conn:
            return conn.execute(
                "SELECT path, position, last_activity FROM file_state WHERE path = ?",
                (path,),
            ).fetchone()
    


