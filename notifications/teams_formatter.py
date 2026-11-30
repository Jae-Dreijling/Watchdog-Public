from core.events import ErrorEvent, WarningEvent, SilenceEvent

def format_event(event) -> dict:
    """
    Format a domain event into a Microsoft Teams MessageCard payload.
    """

    if isinstance(event, ErrorEvent):
        title = "Watchdog Error Detected"
        text = f"**Source:** {event.path}\n\n**Message:** {event.line}"


    elif isinstance(event, WarningEvent):
        title = "Watchdog Warning Detected"
        text = f"**Source:** {event.path}\n\n**Message:** {event.line}"


    elif isinstance(event, SilenceEvent):
        title = "Watchdog Silence Detected"
        text = (
        f"**Source:** {event.path}\n\n"
        f"No log activity for more than {event.silence_threshold} seconds."
        )


    else:
        return {}


    return {
        "@type": "MessageCard",
        "@context": "http://schema.org/extensions",
        "summary": title,
        "themeColor": "FF0000",
        "title": title,
        "text": text,
    }