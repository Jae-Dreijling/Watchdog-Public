import requests
import time
from datetime import datetime



class TeamsClient:
    """
    Sends notifications to a Microsoft Teams Workflow webhook.
    """

    def __init__(self, webhook_url: str, max_retries: int = 3):
        self.webhook_url = webhook_url
        self.max_retries = max_retries

    def send(self, event) -> None:
        payload = {
            "title": (
                event.event_type.value
                if hasattr(event, "event_type")
                else event.__class__.__name__
            ),
            "timestamp": datetime.fromtimestamp(event.timestamp).strftime(
                "%Y-%m-%d %H:%M:%S"
            ),

        }

        # Event-specific formatting
        if hasattr(event, "path") and event.path:
            payload["path"] = event.path

        if hasattr(event, "line"):
            payload["message"] = event.line
        elif hasattr(event, "message"):
            payload["message"] = event.message
        else:
            payload["message"] = "Event occurred"

        delay = 5

        for _ in range(self.max_retries):
            response = requests.post(self.webhook_url, json=payload)

            if response.status_code in (200, 202):
                return

            time.sleep(delay)
            delay *= 2
