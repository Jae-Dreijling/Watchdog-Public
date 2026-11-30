
import time
from typing import Iterable

class Notifier:
    """
    High-level notification orchestrator.
    Consumes domain events and delegates delivery to channel-specific clients.
    """


    def __init__(self, client, throttle_limit: int = 5, throttle_window: int = 60):
        self.client = client
        self.throttle_limit = throttle_limit
        self.throttle_window = throttle_window
        self._sent_timestamps: list[float] = []


    def notify(self, event) -> None:
        now = time.time()
        self._sent_timestamps = [
            t for t in self._sent_timestamps if now - t < self.throttle_window
        ]


        if len(self._sent_timestamps) >= self.throttle_limit:
            # Throttling: skip sending
            return


        self.client.send(event)
        self._sent_timestamps.append(now)