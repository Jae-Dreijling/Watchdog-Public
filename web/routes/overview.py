from flask import Blueprint, current_app, jsonify

overview_bp = Blueprint("overview", __name__, url_prefix="/api/overview")

@overview_bp.route("", methods=["GET"])
def overview():
    event_repo = current_app.config["event_repo"]
    file_state_repo = current_app.config["file_state_repo"]

    events = event_repo.list_events()
    with file_state_repo.db.get_connection() as conn:
        files = conn.execute(
            "SELECT COUNT(*) FROM file_state"
        ).fetchone()[0]


    error_count = sum(1 for e in events if e[2].upper() == "ERROREVENT")
    silence_count = sum(1 for e in events if e[2].upper() == "SILENCEEVENT")
    warning_count = sum(1 for e in events if e[2].upper() == "WARNINGEVENT")

    return jsonify({
        "monitored_paths": files,
        "error_events": error_count,
        "silence_events": silence_count,
        "warning_events": warning_count,
        "total_events": len(events),
    })
