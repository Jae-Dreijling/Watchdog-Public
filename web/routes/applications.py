from flask import Blueprint, current_app, jsonify
from datetime import datetime

applications_bp = Blueprint(
    "applications",
    __name__,
    url_prefix="/api/applications"
)


@applications_bp.route("", methods=["GET"])
def list_applications():
    file_state_repo = current_app.config["file_state_repo"]
    event_repo = current_app.config["event_repo"]
    state = current_app.config["state"]

    # Load persisted file state
    with file_state_repo.db.get_connection() as conn:
        file_rows = conn.execute(
            "SELECT path, last_activity FROM file_state"
        ).fetchall()

    # Load all events (DB is the source of truth)
    events = event_repo.list_events()

    applications = []

    for path, last_activity in file_rows:

        # ----------------------------------------
        # Determine monitoring window for this path
        # ----------------------------------------
        window = state.get_monitoring_window(path)

        now = datetime.now()

        is_active = (
            window is None or
            (window[0] <= now.time() <= window[1])
        )

        # ----------------------------------------
        # Determine ACTIVE events for this path
        # ----------------------------------------
        active_events = [
            e for e in events
            if e[3] == path and e[6] == 1  # path + active flag
        ]

        # ----------------------------------------
        # Derive status (DB-backed, unambiguous)
        # ----------------------------------------
        if not is_active:
            status = "INACTIVE"
        elif any(e[2] == "ErrorEvent" for e in active_events):
            status = "ERROR"
        elif any(e[2] == "SilenceEvent" for e in active_events):
            status = "SILENT"
        elif any(e[2] == "WarningEvent" for e in active_events):
            status = "WARNING"
        else:
            status = "OK"

        # ----------------------------------------
        # Build response entry
        # ----------------------------------------
        applications.append({
            "path": path,
            "last_activity": last_activity,
            "status": status,
            "active_window": (
                f"{window[0].strftime('%H:%M')}–{window[1].strftime('%H:%M')}"
                if window else "Always"
            ),
            "monitoring_active": is_active,
        })

    return jsonify(applications)
