"""Automated test suite for PRODIGY_CS_04 (Consent-Based Keylogger Demo)."""

import json
from pathlib import Path

import pytest

from keylogger_demo import (
    ALLOWED_SOURCE_ELEMENT,
    ConsentKeystrokeSessionManager,
    KeyloggerDemoError,
    sanitize_key_identifier,
)
from main import create_app


class TestKeyloggerCore:
    def test_requires_explicit_consent_to_start(self, tmp_path: Path):
        mgr = ConsentKeystrokeSessionManager(tmp_path / "logs")
        with pytest.raises(KeyloggerDemoError):
            mgr.start_session(consent_confirmed=False)
        assert mgr.active is False

        status = mgr.start_session(consent_confirmed=True)
        assert status["active"] is True
        assert status["consent_granted"] is True
        assert status["session_id"] is not None

    def test_rejects_events_outside_dedicated_input_area(self, tmp_path: Path):
        mgr = ConsentKeystrokeSessionManager(tmp_path / "logs")
        mgr.start_session(consent_confirmed=True)

        with pytest.raises(KeyloggerDemoError):
            mgr.record_event(
                key_code="KeyA",
                source_element_id="outsideControlInput",
            )
        with pytest.raises(KeyloggerDemoError):
            mgr.record_event(
                key_code="KeyA",
                source_element_id="document",
            )
        assert len(mgr.events) == 0

    def test_rejects_events_after_stop(self, tmp_path: Path):
        mgr = ConsentKeystrokeSessionManager(tmp_path / "logs")
        mgr.start_session(consent_confirmed=True)
        mgr.record_event(key_code="KeyH", source_element_id=ALLOWED_SOURCE_ELEMENT)
        mgr.stop_session()

        with pytest.raises(KeyloggerDemoError):
            mgr.record_event(key_code="KeyI", source_element_id=ALLOWED_SOURCE_ELEMENT)
        assert len(mgr.events) == 1

    def test_does_not_record_actual_typed_content(self, tmp_path: Path):
        assert sanitize_key_identifier("KeyA") == "KeyA"
        assert sanitize_key_identifier("a") == "AlphaKey"
        assert sanitize_key_identifier("7") == "DigitKey"
        assert sanitize_key_identifier("secret_password_text") == "OtherKey"

        mgr = ConsentKeystrokeSessionManager(tmp_path / "logs")
        mgr.start_session(consent_confirmed=True)
        ev = mgr.record_event(key_code="s", source_element_id=ALLOWED_SOURCE_ELEMENT)
        assert ev["key_identifier"] == "AlphaKey"
        assert ev["content_recorded"] is False

    def test_save_and_clear_logs(self, tmp_path: Path):
        log_dir = tmp_path / "logs"
        mgr = ConsentKeystrokeSessionManager(log_dir)
        mgr.start_session(consent_confirmed=True)
        mgr.record_event(key_code="KeyC", source_element_id=ALLOWED_SOURCE_ELEMENT)
        saved_path = mgr.save_log_file()
        assert saved_path.exists()

        loaded = json.loads(saved_path.read_text(encoding="utf-8"))
        assert len(loaded["events"]) == 1

        removed = mgr.clear_logs()
        assert removed == 1
        assert len(mgr.events) == 0
        assert not saved_path.exists()


class TestKeyloggerWebApp:
    @pytest.fixture
    def client(self, tmp_path: Path):
        app = create_app(log_dir=tmp_path / "logs")
        app.config["TESTING"] = True
        with app.test_client() as c:
            yield c

    def test_full_consent_record_stop_export_clear_workflow(self, client):
        # Cannot start without consent
        no_consent = client.post("/api/start", json={"consent": False})
        assert no_consent.status_code == 400

        # Cannot log before starting
        pre_ev = client.post(
            "/api/event",
            json={"key_code": "KeyA", "source_element_id": ALLOWED_SOURCE_ELEMENT},
        )
        assert pre_ev.status_code == 403

        # Start with explicit consent
        start = client.post("/api/start", json={"consent": True})
        assert start.status_code == 200
        assert start.get_json()["status"]["active"] is True

        # Outside element blocked
        outside = client.post(
            "/api/event",
            json={"key_code": "KeyA", "source_element_id": "outsideControlInput"},
        )
        assert outside.status_code == 403

        # Dedicated input allowed
        ok_ev = client.post(
            "/api/event",
            json={"key_code": "KeyP", "source_element_id": ALLOWED_SOURCE_ELEMENT},
        )
        assert ok_ev.status_code == 200
        assert ok_ev.get_json()["event"]["key_identifier"] == "KeyP"

        # Save and export
        save_resp = client.post("/api/save")
        assert save_resp.status_code == 200
        exp_resp = client.get("/api/export")
        assert exp_resp.status_code == 200
        exported = json.loads(exp_resp.data)
        assert len(exported["events"]) == 1

        # Stop recording
        stop_resp = client.post("/api/stop")
        assert stop_resp.status_code == 200
        assert stop_resp.get_json()["status"]["active"] is False

        # Clear logs
        clr_resp = client.post("/api/clear")
        assert clr_resp.status_code == 200
        assert clr_resp.get_json()["status"]["event_count"] == 0
