from flask import Flask
import yaml
from pathlib import Path
from datetime import time as dtime
from flask_cors import CORS
from core.state import WatchdogState
from persistence.database import Database
from persistence.repositories import SQLiteEventRepository
from persistence.repositories import SQLiteFileStateRepository

BASE_DIR = Path(__file__).resolve().parents[1]

def parse_time(value: str) -> dtime:
    hour, minute = map(int, value.split(":"))
    return dtime(hour, minute)


def create_app(state: WatchdogState,db_path: str = "watchdog.db") -> Flask:
    app = Flask(__name__)
    CORS(app)

    # Database & repositories
    db = Database(db_path)
    event_repo = SQLiteEventRepository(db)
    file_state_repo = SQLiteFileStateRepository(db)

    # Inject repositories into app context
    app.config["event_repo"] = event_repo
    app.config["file_state_repo"] = file_state_repo
    app.config["state"] = state


    # Routes (to be added next)
    from web.routes.overview import overview_bp
    from web.routes.applications import applications_bp
    from web.routes.events import events_bp

    app.register_blueprint(overview_bp)
    app.register_blueprint(applications_bp)
    app.register_blueprint(events_bp)

    return app


if __name__ == "__main__":
    state = WatchdogState()
    with open(BASE_DIR / "config" / "config.yaml", "r") as f:
        config = yaml.safe_load(f)

    for entry in config["monitored_paths"]:
        window = entry.get("active_window")
        if window:
            state.configure_monitoring_window(
                path=entry["path"],
                start=parse_time(window["start"]),
                end=parse_time(window["end"]),
            )

    app = create_app(state)
    app.run(debug=True)
