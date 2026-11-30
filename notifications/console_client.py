class ConsoleClient:
    """
    Temporary notification client that logs notifications to the console.
    Used when external webhook access is unavailable.
    """

    def send(self, event) -> None:
        print(f"[NOTIFICATION SENT] {event}")
