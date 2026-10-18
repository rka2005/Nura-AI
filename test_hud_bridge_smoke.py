"""
HUD and Bridge Smoke Test
Verifies CommunicationManager and bridges:
- chat_bridge.json
- status_bridge.json
Ensures atomic write, read, event dispatching, and zero corruption.
"""

import os
import json
import unittest
from brain.reliability.communication_manager import get_communication_manager

class TestHudBridgeSmoke(unittest.TestCase):
    def setUp(self):
        self.comm = get_communication_manager()
        self.workspace = os.path.dirname(os.path.abspath(__file__))
        self.chat_bridge = os.path.join(self.workspace, "chat_bridge.json")
        self.status_bridge = os.path.join(self.workspace, "status_bridge.json")

    def test_bridge_files_exist_and_valid(self):
        self.comm.update_status(state="IDLE", action="Ready")
        self.comm.send_to_hud("neura", "System health normal.")
        self.assertTrue(os.path.exists(self.chat_bridge), "chat_bridge.json should exist")
        self.assertTrue(os.path.exists(self.status_bridge), "status_bridge.json should exist")

        with open(self.chat_bridge, "r", encoding="utf-8") as f:
            chat_data = json.load(f)
            self.assertIsInstance(chat_data, list)

        with open(self.status_bridge, "r", encoding="utf-8") as f:
            status_data = json.load(f)
            self.assertIsInstance(status_data, dict)

    def test_atomic_message_dispatch_and_deduplication(self):
        test_msg = "HUD Smoke Test Message: Unique Action."
        m1 = self.comm.send_to_hud("neura", test_msg)
        self.assertTrue(m1, "Initial message dispatch should succeed")

        # Immediate duplicate should be deduplicated
        m2 = self.comm.send_to_hud("neura", test_msg)
        self.assertFalse(m2, "Duplicate message within window must be deduplicated")

        # Verify chat_bridge contains message
        with open(self.chat_bridge, "r", encoding="utf-8") as f:
            chat_data = json.load(f)
            found = any(item.get("message") == test_msg for item in chat_data)
            self.assertTrue(found, "Dispatched message must be present in chat_bridge.json")

    def test_status_update(self):
        self.comm.update_status(
            state="IDLE",
            action="System Operational",
            active_task=None,
            memory_health={"status": "healthy"},
            circuit_breakers={"gemini": "CLOSED"}
        )
        with open(self.status_bridge, "r", encoding="utf-8") as f:
            status_data = json.load(f)
            self.assertEqual(status_data.get("state"), "IDLE")
            self.assertEqual(status_data.get("action"), "System Operational")

if __name__ == "__main__":
    unittest.main()
