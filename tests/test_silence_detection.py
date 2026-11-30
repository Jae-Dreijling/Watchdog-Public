import time
from core.state import WatchdogState


def test_silence_detected_after_threshold():
    # Arrange
    state = WatchdogState(silence_threshold_seconds=1)
    path = "/logs/app.log"
    file_state = state.get_file_state(path)

    file_state.last_activity = time.time() - 2
    file_state.seen_since_startup = True

    # Act
    silent_paths = state.check_for_silence()

    # Assert
    assert path in silent_paths


def test_silence_triggers_only_once():
    # Arrange
    state = WatchdogState(silence_threshold_seconds=1)
    path = "/logs/app.log"
    file_state = state.get_file_state(path)

    file_state.last_activity = time.time() - 2
    file_state.seen_since_startup = True

    # Act
    first_check = state.check_for_silence()
    second_check = state.check_for_silence()

    # Assert
    assert path in first_check
    assert path not in second_check


def test_activity_resets_silence():
    # Arrange
    state = WatchdogState(silence_threshold_seconds=1)
    path = "/logs/app.log"
    state.get_file_state(path)
    state.files[path].last_activity = time.time() - 2
    state.check_for_silence()

    # Act
    state.update_activity(path)
    silent_paths = state.check_for_silence()

    # Assert
    assert path not in silent_paths


def test_no_silence_when_recent_activity():
    # Arrange
    state = WatchdogState(silence_threshold_seconds=5)
    path = "/logs/app.log"
    state.get_file_state(path)

    # Act
    silent_paths = state.check_for_silence()

    # Assert
    assert silent_paths == []

def test_silence_not_detected_before_activity_seen():
    # Arrange
    state = WatchdogState(silence_threshold_seconds=1)
    path = "/logs/app.log"
    file_state = state.get_file_state(path)

    file_state.last_activity = time.time() - 10
    file_state.seen_since_startup = False

    # Act
    silent_paths = state.check_for_silence()

    # Assert
    assert silent_paths == []
