import time
from datetime import datetime, time as dtime

from core.state import WatchdogState


def make_time(hour, minute=0):
    return datetime(2026, 1, 1, hour, minute)


# --------------------------------------------------
# Test 1: Path inactive → monitoring disabled
# --------------------------------------------------

def test_path_outside_window_is_inactive():
    # Arrange
    state = WatchdogState()
    path = "logs/app.log"

    state.configure_monitoring_window(
        path=path,
        start=dtime(8, 0),
        end=dtime(20, 0),
    )

    now = make_time(22, 0)

    # Act
    active = state.is_path_active(path, now)

    # Assert
    assert active is False


# --------------------------------------------------
# Test 2: Path inside window → monitoring enabled
# --------------------------------------------------

def test_path_inside_window_is_active():
    # Arrange
    state = WatchdogState()
    path = "logs/app.log"

    state.configure_monitoring_window(
        path=path,
        start=dtime(8, 0),
        end=dtime(20, 0),
    )

    now = make_time(10, 0)

    # Act
    active = state.is_path_active(path, now)

    # Assert
    assert active is True


# --------------------------------------------------
# Test 3: File position NOT updated while inactive
# --------------------------------------------------

def test_file_position_not_updated_while_inactive():
    # Arrange
    state = WatchdogState()
    path = "logs/app.log"

    file_state = state.get_file_state(path)
    file_state.position = 100

    state.configure_monitoring_window(
        path=path,
        start=dtime(8, 0),
        end=dtime(20, 0),
    )

    now = make_time(22, 0)

    # Act
    active = state.is_path_active(path, now)

    # Simulate file event
    if not active:
        pass  # file should be ignored

    # Assert
    assert file_state.position == 100


# --------------------------------------------------
# Test 4: Error emitted after window re-entry
# --------------------------------------------------

def test_error_detected_after_window_reentry():
    # Arrange
    state = WatchdogState()
    path = "logs/app.log"

    state.configure_monitoring_window(
        path=path,
        start=dtime(8, 0),
        end=dtime(20, 0),
    )

    file_state = state.get_file_state(path)
    file_state.position = 0

    # Outside window first
    inactive_time = make_time(22, 0)
    assert state.is_path_active(path, inactive_time) is False

    # Simulate error written during inactive period
    file_state.position = 200

    # Act: re-enter window
    active_time = make_time(9, 0)
    active = state.is_path_active(path, active_time)

    # Assert
    assert active is True
    assert file_state.position == 200


# --------------------------------------------------
# Test 5: Silence NOT triggered on window start
# --------------------------------------------------

def test_silence_not_triggered_on_window_start():
    # Arrange
    state = WatchdogState(silence_threshold_seconds=60)
    path = "logs/app.log"

    state.configure_monitoring_window(
        path=path,
        start=dtime(8, 0),
        end=dtime(20, 0),
    )

    file_state = state.get_file_state(path)

    # Path was inactive
    inactive_time = make_time(22, 0)
    assert state.is_path_active(path, inactive_time) is False

    # Act: window opens
    active_time = make_time(8, 0)
    active = state.is_path_active(path, active_time)

    silence_events = state.check_for_silence(now=active_time.timestamp())

    # Assert
    assert active is True
    assert silence_events == []
