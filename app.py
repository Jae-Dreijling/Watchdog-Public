import os
import time
import yaml
from pathlib import Path
from dotenv import load_dotenv
from watchdog.observers import Observer
from core.events import SystemEvent
from notifications import teams_client
from persistence.database import Database
from persistence.repositories import SQLiteEventRepository
from persistence.repositories import SQLiteFileStateRepository
from notifications.notifier import Notifier
from notifications.teams_client import TeamsClient
from notifications.console_client import ConsoleClient
from core.monitor import LogFileHandler
from core.state import WatchdogState
from core.events import SystemEvent, SystemEventType
from core.events import ErrorEvent, SilenceEvent

from datetime import datetime, time as dtime

BASE_DIR = Path(__file__).resolve().parent

# Read secrets such as TEAMS_WEBHOOK_URL from a local .env file (if present)
load_dotenv(BASE_DIR / ".env")

def load_config():
    config_path = BASE_DIR / "config" / "config.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
    
def parse_time(value: str) -> dtime:
    hour, minute = map(int, value.split(":"))
    return dtime(hour, minute)


def flush_events(state, event_repo, notifier):
    while state.events:
        event = state.events.pop(0)

        # Only persist path-bound events
        if hasattr(event, "path") and event.path is not None:
            event_repo.save_event(event)

        # Always notify
        notifier.notify(event)

        # Console visibility for system events
        if isinstance(event, SystemEvent):
            print(f"[{event.event_type.value}] {event.message}", flush=True)


def main():
    # load configuration
    config = load_config()

    # Core runtime state
    state = WatchdogState()

    # configure monitoring windows
    for entry in config["monitored_paths"]:
        path = entry["path"]

        window = entry.get("active_window")
        if window:
            state.configure_monitoring_window(
                path=path,
                start=parse_time(window["start"]),
                end=parse_time(window["end"]),
            )


    # Setup persistence
    db = Database("watchdog.db")
    event_repo = SQLiteEventRepository(db)
    file_state_repo = SQLiteFileStateRepository(db)

    # Notification setup
    teams_webhook_url = os.environ.get("TEAMS_WEBHOOK_URL")
    if teams_webhook_url:
        teams_client = TeamsClient(
            webhook_url=teams_webhook_url
        )
        notifier = Notifier(
            client=teams_client,
            throttle_limit=5,
            throttle_window=60,
        )
    else:
        notifier = Notifier(
            client=ConsoleClient(),
            throttle_limit=5,
            throttle_window=60,
        )

    # 🔑 Emit + flush STARTUP event
    state.events.append(
        SystemEvent(
            timestamp=time.time(),
            event_type=SystemEventType.STARTUP,
            message="Watchdog service started"
        )
    )

    flush_events(state, event_repo, notifier)


    # Restore file positions from database
    with db.get_connection() as conn:
        rows = conn.execute(
            "SELECT path, position, last_activity FROM file_state"
        ).fetchall()

        for path, position, last_activity in rows:
            file_state = state.get_file_state(path)
            file_state.position = position
            file_state.last_activity = last_activity

    # Create file event handler
    event_handler = LogFileHandler(
        state=state,
        keywords=config["error_keywords"],
        warning_keywords=config.get("warning_keywords", []),
    )

    # File system observer
    observer = Observer()

    for entry in config["monitored_paths"]:
        path = entry["path"]
        observer.schedule(event_handler, path, recursive=True)
        print(f"Monitoring: {path}")


    observer.start()

    try:
        while True:
            state.check_for_silence()

            while state.events:
                event = state.events.pop(0)
                if isinstance(event, (ErrorEvent, SilenceEvent)):
                    # New problem → deactivate previous active events
                    if hasattr(event, "path") and event.path:
                        event_repo.deactivate_events_for_path(event.path)


                event_repo.save_event(event)
                notifier.notify(event)

                if event.__class__.__name__ == "ErrorEvent":
                    print(f"[ERROR DETECTED] {event.path}: {event.line}")

                if event.__class__.__name__ == "WarningEvent":
                    print(f"[WARNING DETECTED] {event.path}: {event.line}")

                if event.__class__.__name__ == "SilenceEvent":
                    print(
                        f"[SILENCE DETECTED] {event.path} "
                        f"(>{event.silence_threshold}s)"
                    )

            for path, file_state in state.files.items():
                file_state_repo.save(
                    path=path,
                    position=file_state.position,
                    last_activity=file_state.last_activity,
                )

            time.sleep(1)

    except Exception as e:
        state.events.append(
            SystemEvent(
                timestamp=time.time(),
                event_type=SystemEventType.CRASH,
                message=f"Watchdog crashed: {e}"
            )
        )

        flush_events(state, event_repo, notifier)

        raise

    except KeyboardInterrupt:
        state.events.append(
            SystemEvent(
                timestamp=time.time(),
                event_type=SystemEventType.SHUTDOWN,
                message="Watchdog service stopped manually (KeyboardInterrupt)"
            )
        )

        flush_events(state, event_repo, notifier)

        observer.stop()

    finally:
        observer.join()

if __name__ == "__main__":
    main()
