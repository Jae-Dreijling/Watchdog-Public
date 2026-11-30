import os
import time
from datetime import datetime, time as dtime

from core.state import WatchdogState


def make_time(hour, minute=0):
    return datetime(2026, 1, 1, hour, minute)


def make_state():
    state = WatchdogState(silence_threshold_seconds=60)
    state.configure_monitoring_window(
        path="./logs",
        start=dtime(8, 0),
        end=dtime(20, 0),
    )
    return state


def test_file_in_configured_folder_uses_folder_window():
    # Arrange
    state = make_state()
    file_path = os.path.join(".", "logs", "orders-service.log")

    # Act / Assert
    assert state.is_path_active(file_path, make_time(22, 0)) is False
    assert state.is_path_active(file_path, make_time(10, 0)) is True


def test_folder_with_similar_name_does_not_match():
    # Arrange
    state = make_state()
    other_path = os.path.join(".", "logs-archive", "old.log")

    # Act / Assert
    assert state.get_monitoring_window(other_path) is None


def test_no_silence_for_quiet_file_after_window_closes():
    # Arrange
    state = make_state()
    file_path = os.path.join(".", "logs", "orders-service.log")

    # File was active during the day
    assert state.is_path_active(file_path, make_time(19, 0)) is True
    state.update_activity(file_path)
    state.files[file_path].last_activity = make_time(19, 0).timestamp()

    # Act: long after the window closed, with no new file events
    silent = state.check_for_silence(now=make_time(23, 0).timestamp())

    # Assert
    assert silent == []


def test_silence_inside_window_for_file_in_folder():
    # Arrange
    state = make_state()
    file_path = os.path.join(".", "logs", "orders-service.log")
    assert state.is_path_active(file_path, make_time(10, 0)) is True
    state.update_activity(file_path)
    state.files[file_path].last_activity = make_time(10, 0).timestamp()

    # Act
    silent = state.check_for_silence(now=make_time(10, 5).timestamp())

    # Assert
    assert silent == [file_path]
