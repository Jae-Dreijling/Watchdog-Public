from flask import Blueprint, current_app, jsonify, request
from datetime import datetime


events_bp = Blueprint(
    "events",
    __name__,
    url_prefix="/api/events"
)

@events_bp.route("/reset", methods=["POST"])
def reset_events():
    data = request.json
    path = data.get("path")

    if not path:
        return jsonify({"error": "path is required"}), 400

    event_repo = current_app.config["event_repo"]
    event_repo.deactivate_events_for_path(f"{path}%")

    return jsonify({"status": "ok"})


@events_bp.route("", methods=["GET"])
def list_events():
    event_repo = current_app.config["event_repo"]

    rows = event_repo.list_events()

    rows.sort(key=lambda r: r[1], reverse=True)

    events = []

    for row in rows:
        events.append({
            "id": row[0],
            "timestamp": datetime.fromtimestamp(row[1]).strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "event_type": row[2],
            "path": row[3],
            "message": row[4],
            "keyword": row[5],
            "active": bool(row[6]),
        })

    return jsonify(events)
