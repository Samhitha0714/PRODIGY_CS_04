"""PRODIGY_CS_04 - Consent-Based Educational Keylogger Demo (Flask App)."""

from __future__ import annotations

import json
from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request

from keylogger_demo import ConsentKeystrokeSessionManager, KeyloggerDemoError

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_LOG_DIR = BASE_DIR / "logs"


def create_app(log_dir: Path | None = None) -> Flask:
    """Create and configure the Flask application for PRODIGY_CS_04."""
    app = Flask(__name__)
    manager = ConsentKeystrokeSessionManager(log_dir or DEFAULT_LOG_DIR)
    app.config["SESSION_MANAGER"] = manager

    @app.route("/", methods=["GET"])
    def index():
        return render_template("index.html")

    @app.route("/api/status", methods=["GET"])
    def api_status():
        return jsonify({"status": manager.get_status(), "events": manager.events})

    @app.route("/api/start", methods=["POST"])
    def api_start():
        payload = request.get_json(silent=True) or {}
        consent = payload.get("consent", False) is True
        try:
            status = manager.start_session(consent_confirmed=consent)
            return jsonify({"message": "Demonstration recording started.", "status": status})
        except KeyloggerDemoError as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/stop", methods=["POST"])
    def api_stop():
        status = manager.stop_session()
        return jsonify({"message": "Recording stopped immediately.", "status": status})

    @app.route("/api/event", methods=["POST"])
    def api_event():
        payload = request.get_json(silent=True) or {}
        try:
            entry = manager.record_event(
                key_code=str(payload.get("key_code", "")),
                event_type=str(payload.get("event_type", "keydown")),
                source_element_id=str(payload.get("source_element_id", "")),
            )
            return jsonify({"event": entry, "status": manager.get_status()})
        except KeyloggerDemoError as exc:
            return jsonify({"error": str(exc)}), 403

    @app.route("/api/save", methods=["POST"])
    def api_save():
        if not manager.events:
            return jsonify({"error": "No demonstration events recorded yet to save."}), 400
        saved_path = manager.save_log_file()
        return jsonify(
            {
                "message": f"Demonstration log saved to {saved_path.name}.",
                "filename": saved_path.name,
            }
        )

    @app.route("/api/export", methods=["GET"])
    def api_export():
        payload = json.dumps(manager.build_log_payload(), indent=2)
        filename = f"keystroke_demo_{manager.session_id or 'session'}.json"
        return Response(
            payload,
            mimetype="application/json",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    @app.route("/api/clear", methods=["POST"])
    def api_clear():
        removed_files = manager.clear_logs()
        return jsonify(
            {
                "message": f"Cleared live log and removed {removed_files} saved log file(s).",
                "status": manager.get_status(),
            }
        )

    return app


def main() -> None:
    """Launch the PRODIGY_CS_04 Consent-Based Keylogger Demo."""
    app = create_app()
    print("Starting PRODIGY_CS_04 Educational Keylogger Demo at http://127.0.0.1:5004")
    app.run(host="127.0.0.1", port=5004, debug=False)


if __name__ == "__main__":
    main()
