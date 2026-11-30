from core.state import WatchdogState


def test_emit_error_event_adds_event():
    # Arrange
    state = WatchdogState()
    path = "/logs/app.log"

    # Act
    state.emit_error_event(path, "ERROR boom", "ERROR")

    # Assert
    assert len(state.events) == 1
    event = state.events[0]
    assert event.path == path
    assert event.keyword == "ERROR"
