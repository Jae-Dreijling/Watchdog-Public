import tempfile
import os
import time

from persistence.database import Database
from persistence.repositories import (
    SQLiteEventRepository,
    SQLiteFileStateRepository,
)
from core.events import ErrorEvent

def test_event_is_persisted_to_database():
    # Arrange
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        db_path = tmp.name

    db = Database(db_path)
    event_repo = SQLiteEventRepository(db)

    event = ErrorEvent(
        timestamp=time.time(),
        path="logs/test.log",
        line="ERROR something broke",
        keyword="ERROR",
    )

    # Act
    event_repo.save_event(event)

    # Assert
    with db.get_connection() as conn:
        rows = conn.execute(
            "SELECT event_type, path, message, keyword FROM events"
        ).fetchall()

    assert len(rows) == 1
    assert rows[0][0] == "ErrorEvent"
    assert rows[0][1] == "logs/test.log"
    assert "broke" in rows[0][2]

    os.remove(db_path)


def test_file_state_is_saved_and_loaded():
    # Arrange
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        db_path = tmp.name

    db = Database(db_path)
    file_state_repo = SQLiteFileStateRepository(db)

    path = "logs/app.log"
    position = 1234
    last_activity = time.time()

    # Act
    file_state_repo.save(path, position, last_activity)
    loaded = file_state_repo.load(path)

    # Assert
    assert loaded is not None
    assert loaded[0] == path
    assert loaded[1] == position
    assert loaded[2] == last_activity

    os.remove(db_path)

def test_file_state_is_updated_on_conflict():
    # Arrange
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        db_path = tmp.name

    db = Database(db_path)
    repo = SQLiteFileStateRepository(db)

    path = "logs/app.log"

    # Act
    repo.save(path, 100, 1.0)
    repo.save(path, 200, 2.0)
    loaded = repo.load(path)

    # Assert
    assert loaded[1] == 200
    assert loaded[2] == 2.0

    os.remove(db_path)
