from core.events import ErrorEvent, WarningEvent
from core.monitor import LogFileHandler
from core.state import WatchdogState


def test_emit_warning_event_adds_warning_event():
    # Arrange
    state = WatchdogState()
    path = "/logs/app.log"

    # Act
    state.emit_warning_event(path, "WARNING disk almost full", "WARNING")

    # Assert
    assert len(state.events) == 1
    event = state.events[0]
    assert isinstance(event, WarningEvent)
    assert event.keyword == "WARNING"


def test_monitor_reports_warnings_separately_from_errors(tmp_path):
    # Arrange
    log_file = tmp_path / "app.log"
    log_file.write_text(
        "INFO all good\n"
        "WARNING queue is getting long\n"
        "ERROR request failed\n",
        encoding="utf-8",
    )
    state = WatchdogState()
    handler = LogFileHandler(
        state=state,
        keywords=["ERROR"],
        warning_keywords=["WARNING"],
    )

    # Act
    handler.process_file(str(log_file))

    # Assert
    assert [type(e) for e in state.events] == [WarningEvent, ErrorEvent]
    assert "queue" in state.events[0].line
