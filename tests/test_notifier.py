from notifications.notifier import Notifier
from core.events import ErrorEvent
import time


class FakeClient:
    def __init__(self):
        self.sent_events = []

    def send(self, event):
        self.sent_events.append(event)


def test_notifier_sends_event_when_under_limit():
    # Arrange
    client = FakeClient()
    notifier = Notifier(client, throttle_limit=5, throttle_window=60)

    event = ErrorEvent(
        timestamp=time.time(),
        path="logs/app.log",
        line="ERROR something broke",
        keyword="ERROR",
    )

    # Act
    notifier.notify(event)

    # Assert
    assert len(client.sent_events) == 1

def test_notifier_throttles_when_limit_reached():
    # Arrange
    client = FakeClient()
    notifier = Notifier(client, throttle_limit=2, throttle_window=60)

    event = ErrorEvent(
        timestamp=time.time(),
        path="logs/app.log",
        line="ERROR something broke",
        keyword="ERROR",
    )

    # Act
    notifier.notify(event)
    notifier.notify(event)
    notifier.notify(event)  # should be throttled

    # Assert
    assert len(client.sent_events) == 2

def test_notifier_allows_notifications_after_window():
    # Arrange
    client = FakeClient()
    notifier = Notifier(client, throttle_limit=1, throttle_window=1)

    event = ErrorEvent(
        timestamp=time.time(),
        path="logs/app.log",
        line="ERROR something broke",
        keyword="ERROR",
    )

    # Act
    notifier.notify(event)
    time.sleep(1.1)
    notifier.notify(event)

    # Assert
    assert len(client.sent_events) == 2

from notifications.console_client import ConsoleClient

def test_console_client_does_not_fail():
    # Arrange
    client = ConsoleClient()
    event = ErrorEvent(
        timestamp=time.time(),
        path="logs/app.log",
        line="ERROR test",
        keyword="ERROR",
    )

    # Act / Assert
    client.send(event)  # should not raise
