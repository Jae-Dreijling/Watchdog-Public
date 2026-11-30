from core.events import ErrorEvent, SilenceEvent


def test_error_event_creation():
    # Arrange
    timestamp = 123456.0

    # Act
    event = ErrorEvent(
        timestamp=timestamp,
        path="/logs/app.log",
        line="ERROR something failed",
        keyword="ERROR",
    )

    # Assert
    assert event.timestamp == timestamp
    assert event.path == "/logs/app.log"
    assert event.keyword == "ERROR"
    assert "failed" in event.line


def test_silence_event_creation():
    # Arrange
    timestamp = 999.0

    # Act
    event = SilenceEvent(
        timestamp=timestamp,
        path="/logs/app.log",
        silence_threshold=300,
    )

    # Assert
    assert event.timestamp == timestamp
    assert event.path == "/logs/app.log"
    assert event.silence_threshold == 300
