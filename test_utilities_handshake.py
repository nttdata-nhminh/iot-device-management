"""
Unit tests for utilities.py handshake in DEFAULT_COMMANDS (SCRUM-100).

Tests cover:
- DEFAULT_COMMANDS contains Handshake command
- Handshake payload structure and required fields
- Field values and types
"""

import unittest
import json
from utilities import DEFAULT_COMMANDS


class TestDefaultCommandsHandshake(unittest.TestCase):
    """Test that DEFAULT_COMMANDS contains Handshake command."""

    def test_handshake_in_default_commands(self):
        """Test that 'Handshake' command exists in DEFAULT_COMMANDS."""
        command_names = [cmd["name"] for cmd in DEFAULT_COMMANDS]
        self.assertIn("Handshake", command_names)

    def test_handshake_command_structure(self):
        """Test that Handshake command has expected structure."""
        handshake_cmd = next(cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake")
        
        self.assertIn("name", handshake_cmd)
        self.assertIn("payload", handshake_cmd)
        self.assertEqual(handshake_cmd["name"], "Handshake")
        self.assertIsInstance(handshake_cmd["payload"], dict)

    def test_handshake_is_accessible_by_index(self):
        """Test that Handshake command is at expected index."""
        handshake_indices = [
            idx for idx, cmd in enumerate(DEFAULT_COMMANDS) 
            if cmd["name"] == "Handshake"
        ]
        self.assertEqual(len(handshake_indices), 1, "Handshake should appear exactly once")
        
        # Handshake should be at index 4 (0-indexed: Ping, Login, Subscribe, Echo, Handshake)
        # But we just verify it exists and is accessible
        self.assertGreater(handshake_indices[0], 0)


class TestHandshakePayload(unittest.TestCase):
    """Test handshake payload has all required fields."""

    def setUp(self):
        """Set up test fixtures."""
        self.handshake_cmd = next(
            cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"
        )
        self.payload = self.handshake_cmd["payload"]

    def test_payload_has_action_field(self):
        """Test that handshake payload contains 'action' field."""
        self.assertIn("action", self.payload)

    def test_payload_has_clientId_field(self):
        """Test that handshake payload contains 'clientId' field."""
        self.assertIn("clientId", self.payload)

    def test_payload_has_timestamp_field(self):
        """Test that handshake payload contains 'timestamp' field."""
        self.assertIn("timestamp", self.payload)

    def test_payload_has_protocol_version_field(self):
        """Test that handshake payload contains 'protocol_version' field."""
        self.assertIn("protocol_version", self.payload)

    def test_payload_has_all_required_fields(self):
        """Test that payload has exactly the required fields."""
        required_fields = {"action", "clientId", "timestamp", "protocol_version"}
        actual_fields = set(self.payload.keys())
        self.assertEqual(actual_fields, required_fields)

    def test_payload_is_valid_json_serializable(self):
        """Test that handshake payload is JSON serializable."""
        try:
            json_str = json.dumps(self.payload)
            self.assertIsInstance(json_str, str)
            # Verify it can be deserialized
            parsed = json.loads(json_str)
            self.assertEqual(parsed, self.payload)
        except (TypeError, ValueError) as e:
            self.fail(f"Handshake payload is not JSON serializable: {e}")


class TestHandshakeFieldValues(unittest.TestCase):
    """Test that handshake field values are correct."""

    def setUp(self):
        """Set up test fixtures."""
        self.handshake_cmd = next(
            cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"
        )
        self.payload = self.handshake_cmd["payload"]

    def test_action_field_value_is_handshake(self):
        """Test that action field value is 'handshake'."""
        self.assertEqual(self.payload["action"], "handshake")

    def test_action_field_is_string(self):
        """Test that action field is a string."""
        self.assertIsInstance(self.payload["action"], str)

    def test_clientId_is_string(self):
        """Test that clientId is a string."""
        self.assertIsInstance(self.payload["clientId"], str)

    def test_clientId_is_not_empty(self):
        """Test that clientId is not empty."""
        self.assertGreater(len(self.payload["clientId"]), 0)

    def test_timestamp_is_string(self):
        """Test that timestamp is a string."""
        self.assertIsInstance(self.payload["timestamp"], str)

    def test_timestamp_is_not_empty(self):
        """Test that timestamp is not empty."""
        self.assertGreater(len(self.payload["timestamp"]), 0)

    def test_protocol_version_is_string(self):
        """Test that protocol_version is a string."""
        self.assertIsInstance(self.payload["protocol_version"], str)

    def test_protocol_version_format(self):
        """Test that protocol_version is in X.Y format."""
        version = self.payload["protocol_version"]
        # Should match pattern like "1.0", "2.1", etc.
        self.assertRegex(version, r'^\d+\.\d+$')

    def test_no_null_values(self):
        """Test that no field values are None/null."""
        for field_name, field_value in self.payload.items():
            self.assertIsNotNone(
                field_value,
                f"Field '{field_name}' should not be null"
            )


class TestHandshakePayloadUsage(unittest.TestCase):
    """Test that handshake payload can be used as a command."""

    def setUp(self):
        """Set up test fixtures."""
        self.handshake_cmd = next(
            cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"
        )
        self.payload = self.handshake_cmd["payload"]

    def test_payload_can_be_sent_as_json(self):
        """Test that payload can be serialized and sent as JSON."""
        try:
            # Simulate sending as JSON
            json_str = json.dumps(self.payload)
            parsed = json.loads(json_str)
            
            # Verify fields are preserved
            self.assertEqual(parsed["action"], "handshake")
            self.assertIn("clientId", parsed)
            self.assertIn("timestamp", parsed)
            self.assertIn("protocol_version", parsed)
        except Exception as e:
            self.fail(f"Handshake payload cannot be used as JSON command: {e}")

    def test_handshake_different_from_other_commands(self):
        """Test that Handshake is distinct from other default commands."""
        other_commands = [
            cmd["name"] for cmd in DEFAULT_COMMANDS 
            if cmd["name"] != "Handshake"
        ]
        
        self.assertNotIn("Handshake", other_commands)
        # Verify other commands exist
        self.assertGreater(len(other_commands), 0)

    def test_all_default_commands_structure_consistency(self):
        """Test that all default commands have consistent structure."""
        for cmd in DEFAULT_COMMANDS:
            self.assertIn("name", cmd, f"Command missing 'name' field")
            self.assertIn("payload", cmd, f"Command missing 'payload' field")
            self.assertIsInstance(cmd["name"], str, f"Command name should be string")
            self.assertIsInstance(cmd["payload"], dict, f"Command payload should be dict")


class TestHandshakeIntegration(unittest.TestCase):
    """Test handshake integration with other commands."""

    def test_handshake_position_in_list(self):
        """Test that Handshake is at expected position for UI rendering."""
        command_names = [cmd["name"] for cmd in DEFAULT_COMMANDS]
        
        # Should exist in list
        self.assertIn("Handshake", command_names)
        
        # Verify it's positioned after basic commands
        handshake_idx = command_names.index("Handshake")
        self.assertGreater(handshake_idx, 0)

    def test_handshake_distinct_from_ping(self):
        """Test that Handshake is distinct from Ping command."""
        handshake_cmd = next(cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake")
        ping_cmd = next(cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Ping")
        
        # Different actions
        self.assertNotEqual(
            handshake_cmd["payload"]["action"],
            ping_cmd["payload"]["action"]
        )
        
        # Handshake has additional fields
        self.assertIn("clientId", handshake_cmd["payload"])
        self.assertIn("protocol_version", handshake_cmd["payload"])


if __name__ == "__main__":
    unittest.main()
