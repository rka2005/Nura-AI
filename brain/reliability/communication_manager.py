"""
Neura Reliability Framework - Communication Manager.
Provides one unified, consistent event and response protocol across backend, agents,
voice system, frontend Pygame HUD, terminal view, and notifications.
Guarantees:
- Prevention of duplicate messages and duplicate audio output.
- Prevention of lost events through atomic bridge file syncing.
- Prevention of stale progress and inconsistent task status.
"""

import os
import sys
import time
import json
import hashlib
import datetime
import threading
from typing import Dict, Any, List, Optional, Callable

from brain.reliability.permission_manager import PermissionManager

class CommunicationManager:
    """
    Central hub for message dispatch, audio synchronization, HUD event broadcasting,
    and deduplication.
    """

    _instance = None
    _lock = threading.RLock()

    def __init__(self, workspace: Optional[str] = None):
        self.workspace = workspace or os.getcwd()
        self.chat_bridge_file = os.path.join(self.workspace, "chat_bridge.json")
        self.status_bridge_file = os.path.join(self.workspace, "status_bridge.json")
        self.input_bridge_file = os.path.join(self.workspace, "input_bridge.json")

        self.permission_mgr = PermissionManager.get_instance(self.workspace)

        # Deduplication cache: hash -> timestamp
        self._sent_messages: Dict[str, float] = {}
        self._spoken_audio: Dict[str, float] = {}
        self._dedup_window_sec = 4.0

        # External voice speaker function (e.g. neura.speak)
        self._voice_speaker: Optional[Callable[[str], None]] = None

    @classmethod
    def get_instance(cls, workspace: Optional[str] = None):
        with cls._lock:
            if cls._instance is None:
                cls._instance = CommunicationManager(workspace=workspace)
            return cls._instance

    def set_voice_speaker(self, speaker_fn: Callable[[str], None]):
        """Sets the low-level voice speaker function."""
        self._voice_speaker = speaker_fn

    def _hash_text(self, text: str) -> str:
        clean = " ".join(text.strip().lower().split())
        return hashlib.sha256(clean.encode("utf-8")).hexdigest()

    def is_duplicate_message(self, message: str) -> bool:
        """Checks if identical message was sent within deduplication window."""
        h = self._hash_text(message)
        now = time.time()
        # Clean expired hashes
        self._sent_messages = {k: v for k, v in self._sent_messages.items() if now - v < self._dedup_window_sec}
        if h in self._sent_messages:
            return True
        self._sent_messages[h] = now
        return False

    def is_duplicate_audio(self, text: str) -> bool:
        """Checks if identical speech was synthesized within deduplication window."""
        h = self._hash_text(text)
        now = time.time()
        self._spoken_audio = {k: v for k, v in self._spoken_audio.items() if now - v < self._dedup_window_sec}
        if h in self._spoken_audio:
            return True
        self._spoken_audio[h] = now
        return False

    def send_to_hud(self, role: str, message: str, force: bool = False) -> bool:
        """
        Atomically dispatches a chat message to chat_bridge.json for Pygame HUD display.
        Suppresses duplicate messages within the deduplication window unless force=True.
        Redacts any sensitive tokens/secrets before publishing.
        """
        if not message:
            return False

        safe_message = self.permission_mgr.redact_secrets(message)

        if not force and self.is_duplicate_message(safe_message):
            return False

        payload = {
            "time": datetime.datetime.now().strftime("%H:%M:%S"),
            "role": role,
            "message": safe_message
        }

        with self._lock:
            data = []
            for attempt in range(5):
                try:
                    if os.path.exists(self.chat_bridge_file):
                        with open(self.chat_bridge_file, "r", encoding="utf-8") as f:
                            data = json.load(f)
                    data.append(payload)

                    tmp_file = f"{self.chat_bridge_file}.tmp"
                    with open(tmp_file, "w", encoding="utf-8") as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                        f.flush()
                        os.fsync(f.fileno())
                    os.replace(tmp_file, self.chat_bridge_file)
                    return True
                except (OSError, PermissionError):
                    time.sleep(0.03)
                except Exception as e:
                    break
        return False

    def speak(self, text: str, force: bool = False):
        """
        Coordinates voice output:
        - Prevents duplicate consecutive sentences from being spoken.
        - Synchronizes message with HUD chat.
        - Redacts any secrets before speech.
        """
        if not text:
            return

        safe_text = self.permission_mgr.redact_secrets(str(text).strip())

        if not force and self.is_duplicate_audio(safe_text):
            return

        # Ensure HUD is updated
        self.send_to_hud("neura", safe_text)

        # In test mode, log without soundcard lock
        if os.environ.get("NEURA_TEST_MODE") == "1" or os.environ.get("NEURA_HEADLESS") == "1":
            print(f"[Neura Voice (Test/Headless)]: {safe_text}", flush=True)
            return

        if self._voice_speaker:
            try:
                self._voice_speaker(safe_text)
            except Exception as e:
                print(f"[CommunicationManager Voice Error]: {e}", flush=True)

    def update_status(self, key: Optional[str] = None, value: Any = None, **kwargs):
        """
        Safely and atomically updates status_bridge.json without corrupting
        other fields or creating race conditions between frontend and backend.
        Supports both update_status("state", "IDLE") and update_status(state="IDLE", action="Ready").
        """
        with self._lock:
            data = {}
            for attempt in range(5):
                try:
                    if os.path.exists(self.status_bridge_file):
                        try:
                            with open(self.status_bridge_file, "r", encoding="utf-8") as f:
                                data = json.load(f)
                        except Exception:
                            data = {}
                    if key is not None:
                        data[key] = value
                    if kwargs:
                        data.update(kwargs)


                    tmp_file = f"{self.status_bridge_file}.tmp"
                    with open(tmp_file, "w", encoding="utf-8") as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                        f.flush()
                        os.fsync(f.fileno())
                    os.replace(tmp_file, self.status_bridge_file)
                    break
                except (OSError, PermissionError):
                    time.sleep(0.03)
                except Exception:
                    break

    def broadcast_task_state(self, task_id: str, state: str, progress: float, description: str):
        """Broadcasts unified task lifecycle updates across the HUD and office view."""
        self.update_status("active_task", {
            "task_id": task_id,
            "state": state,
            "progress": round(progress, 1),
            "description": self.permission_mgr.redact_secrets(description),
            "updated_at": datetime.datetime.now().isoformat()
        })


def get_communication_manager(workspace: Optional[str] = None) -> CommunicationManager:
    return CommunicationManager.get_instance(workspace=workspace)

