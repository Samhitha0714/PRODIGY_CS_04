"""Consent-based, browser-sandboxed educational keystroke logger module.

Security guarantees:
- No system-wide hooks, no background threads, no stealth or persistence.
- Accepts events ONLY when an active session with explicit consent exists
  and ONLY from the dedicated test input element ID.
- Records key identifiers, timestamps, and session metadata—never full typed
  message content or clipboard/password data.
"""

from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ALLOWED_SOURCE_ELEMENT = "dedicatedTestInput"
_SAFE_CODE_RE = re.compile(r"^[A-Za-z0-9_]{1,32}$")
_NAMED_CONTROL_KEYS = {
    "Enter",
    "Backspace",
    "Tab",
    "Escape",
    "Space",
    "ShiftLeft",
    "ShiftRight",
    "ControlLeft",
    "ControlRight",
    "AltLeft",
    "AltRight",
    "CapsLock",
    "Delete",
    "ArrowUp",
    "ArrowDown",
    "ArrowLeft",
    "ArrowRight",
    "Home",
    "End",
    "PageUp",
    "PageDown",
}


class KeyloggerDemoError(ValueError):
    """Raised when consent, session state, or scope validation fails."""


def sanitize_key_identifier(raw_code: str) -> str:
    """Normalize a key event code into a non-content key identifier.

    Never stores arbitrary typed text strings. Maps standard Web KeyboardEvent
    codes (e.g., 'KeyA', 'Digit1', 'Enter') or safe category labels.
    """
    if not isinstance(raw_code, str) or not raw_code.strip():
        return "UnidentifiedKey"

    cleaned = raw_code.strip()
    if cleaned in _NAMED_CONTROL_KEYS:
        return cleaned
    if _SAFE_CODE_RE.match(cleaned) and (
        cleaned.startswith(("Key", "Digit", "Numpad", "F", "Arrow", "Bracket", "Slash", "Period", "Comma", "Minus", "Equal", "Semicolon", "Quote", "Backquote", "Backslash"))
    ):
        return cleaned
    if len(cleaned) == 1:
        if cleaned.isalpha():
            return "AlphaKey"
        if cleaned.isdigit():
            return "DigitKey"
        if cleaned.isspace():
            return "Space"
        return "SymbolKey"
    return "OtherKey"


class ConsentKeystrokeSessionManager:
    """In-memory session & demonstration log manager with strict consent gating."""

    def __init__(self, log_dir: str | Path) -> None:
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.active: bool = False
        self.consent_granted: bool = False
        self.session_id: str | None = None
        self.started_at: str | None = None
        self.stopped_at: str | None = None
        self.events: list[dict[str, Any]] = []

    def start_session(self, consent_confirmed: bool) -> dict[str, Any]:
        """Start a visible demonstration session only if explicit consent is true."""
        if consent_confirmed is not True:
            raise KeyloggerDemoError(
                "Explicit user consent is required before starting recording."
            )
        self.consent_granted = True
        self.active = True
        self.session_id = f"sess_{uuid.uuid4().hex[:10]}"
        self.started_at = datetime.now(timezone.utc).isoformat()
        self.stopped_at = None
        return self.get_status()

    def stop_session(self) -> dict[str, Any]:
        """Immediately stop recording keystroke demonstration events."""
        self.active = False
        if self.session_id and not self.stopped_at:
            self.stopped_at = datetime.now(timezone.utc).isoformat()
        return self.get_status()

    def record_event(
        self,
        *,
        key_code: str,
        event_type: str = "keydown",
        source_element_id: str,
    ) -> dict[str, Any]:
        """Record a single permitted key identifier event from the dedicated test area."""
        if not self.consent_granted or not self.active or not self.session_id:
            raise KeyloggerDemoError(
                "Recording is not active or consent has not been granted."
            )
        if source_element_id != ALLOWED_SOURCE_ELEMENT:
            raise KeyloggerDemoError(
                "Events outside the dedicated test input area are strictly blocked."
            )

        normalized_type = event_type.strip().lower()
        if normalized_type not in {"keydown", "keyup"}:
            normalized_type = "keydown"

        entry = {
            "index": len(self.events) + 1,
            "session_id": self.session_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": normalized_type,
            "key_identifier": sanitize_key_identifier(key_code),
            "source_area": ALLOWED_SOURCE_ELEMENT,
            "content_recorded": False,
        }
        self.events.append(entry)
        return entry

    def get_status(self) -> dict[str, Any]:
        """Return current recording state and session metadata."""
        return {
            "active": self.active,
            "consent_granted": self.consent_granted,
            "session_id": self.session_id,
            "started_at": self.started_at,
            "stopped_at": self.stopped_at,
            "event_count": len(self.events),
        }

    def build_log_payload(self) -> dict[str, Any]:
        """Construct the structured demonstration log document."""
        return {
            "tool": "PRODIGY_CS_04 Educational Keystroke Demonstration",
            "policy": "Consent-based, dedicated-input-only; actual typed text is not recorded.",
            "session": self.get_status(),
            "events": list(self.events),
        }

    def save_log_file(self, filename: str | None = None) -> Path:
        """Persist demonstration events (non-content metadata) to logs/."""
        self.log_dir.mkdir(parents=True, exist_ok=True)
        target_name = filename or f"demo_log_{self.session_id or uuid.uuid4().hex[:8]}.json"
        safe_name = Path(target_name).name
        if not safe_name.endswith(".json"):
            safe_name += ".json"
        out_path = self.log_dir / safe_name
        out_path.write_text(
            json.dumps(self.build_log_payload(), indent=2),
            encoding="utf-8",
        )
        return out_path

    def clear_logs(self) -> int:
        """Clear in-memory events and delete saved demonstration log files (keeping .gitkeep)."""
        self.events.clear()
        removed = 0
        if self.log_dir.exists():
            for item in self.log_dir.iterdir():
                if item.name == ".gitkeep" or not item.is_file():
                    continue
                try:
                    item.unlink()
                    removed += 1
                except OSError:
                    continue
        return removed
