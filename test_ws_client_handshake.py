"""
Unit tests for WebSocketManager handshake functionality (SCRUM-100).

Tests cover:
- Handshake payload construction with required fields
- Handshake timing (after connection, not before)
- Handshake flag management
- No duplicate handshakes
- Error handling
- Dynamic field formatting
"""

import json
import unittest
from datetime import datetime
from unittest.mock import Mock, MagicMock, patch, call

from ws_client import WebSocketManager


class TestHandshakePayloadConstruction(unittest.TestCase):
    """Test _send_handshake() constructs correct JSON with all required fields."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_handshake_has_action_field(self):
        """Test that handshake payload contains 'action' field with value 'handshake'."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        # Extract payload from send call
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        self.assertEqual(sent_payload["action"], "handshake")

    def test_handshake_has_clientId_field(self):
        """Test that handshake payload contains 'clientId' field."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        self.assertIn("clientId", sent_payload)
        self.assertEqual(sent_payload["clientId"], "iot-device-simulator")

    def test_handshake_has_timestamp_field(self):
        """Test that handshake payload contains 'timestamp' field."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        self.assertIn("timestamp", sent_payload)

    def test_handshake_has_protocol_version_field(self):
        """Test that handshake payload contains 'protocol_version' field."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        self.assertIn("protocol_version", sent_payload)
        self.assertEqual(sent_payload["protocol_version"], "1.0")

    def test_handshake_all_required_fields_present(self):
        """Test that handshake contains all required fields."""
        required_fields = {"action", "clientId", "timestamp", "protocol_version"}
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        actual_fields = set(sent_payload.keys())
        self.assertEqual(actual_fields, required_fields)


class TestHandshakeTiming(unittest.TestCase):
    """Test that handshake sends only after successful connection."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_handshake_not_sent_before_connection(self):
        """Test handshake is not sent if not connected."""
        self.ws_manager.connected = False
        self.ws_manager.ws_app = Mock()
        
        self.ws_manager._send_handshake()
        
        # Handshake should not be sent
        self.ws_manager.ws_app.send.assert_not_called()

    def test_handshake_sent_when_connected(self):
        """Test handshake is sent when connected."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        # Handshake should be sent
        self.ws_manager.ws_app.send.assert_called_once()

    def test_handshake_called_in_on_open(self):
        """Test that _send_handshake() is called during _on_open()."""
        self.ws_manager._send_handshake = Mock()
        
        self.ws_manager._on_open(None)
        
        self.ws_manager._send_handshake.assert_called_once()

    def test_handshake_after_connection_state_change(self):
        """Test handshake is sent after connection state is set to True."""
        self.ws_manager.ws_app = Mock()
        self.ws_manager._send_handshake = Mock()
        
        self.ws_manager._on_open(None)
        
        # Check that connected is set before _send_handshake is called
        self.assertTrue(self.ws_manager.connected)
        self.ws_manager._send_handshake.assert_called_once()


class TestHandshakeFlagManagement(unittest.TestCase):
    """Test handshake_sent flag is managed correctly."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_handshake_sent_initialized_false(self):
        """Test that handshake_sent flag is initialized to False."""
        self.assertFalse(self.ws_manager.handshake_sent)

    def test_handshake_sent_set_true_after_sending(self):
        """Test that handshake_sent is set to True after successful send."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        self.assertFalse(self.ws_manager.handshake_sent)
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        self.assertTrue(self.ws_manager.handshake_sent)

    def test_handshake_sent_reset_on_close(self):
        """Test that handshake_sent is reset to False on connection close."""
        self.ws_manager.handshake_sent = True
        self.ws_manager.connected = True
        
        self.ws_manager._on_close(None, 1000, "Normal close")
        
        self.assertFalse(self.ws_manager.handshake_sent)
        self.assertFalse(self.ws_manager.connected)

    def test_handshake_sent_reset_on_reconnect(self):
        """Test that reconnection allows handshake to be sent again."""
        self.ws_manager.handshake_sent = True
        self.ws_manager.connected = True
        
        # Simulate close
        self.ws_manager._on_close(None, 1000, "Normal close")
        self.assertFalse(self.ws_manager.handshake_sent)
        
        # Simulate new connection
        self.ws_manager.ws_app = Mock()
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._on_open(None)
        
        # Handshake should be sent again
        self.assertTrue(self.ws_manager.handshake_sent)


class TestNoDuplicateHandshakes(unittest.TestCase):
    """Test that handshake is not sent twice on same connection."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_handshake_sent_only_once_per_connection(self):
        """Test that _send_handshake() can only be called once per connection."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            # First call should send
            self.ws_manager._send_handshake()
            first_call_count = self.ws_manager.ws_app.send.call_count
            
            # Second call should not send
            self.ws_manager._send_handshake()
            second_call_count = self.ws_manager.ws_app.send.call_count
        
        self.assertEqual(first_call_count, 1)
        self.assertEqual(second_call_count, 1)  # No additional call

    def test_handshake_flag_prevents_duplicate_sends(self):
        """Test that handshake_sent flag prevents duplicate sends."""
        self.ws_manager.connected = True
        self.ws_manager.handshake_sent = True
        self.ws_manager.ws_app = Mock()
        
        self.ws_manager._send_handshake()
        
        # Should not attempt to send
        self.ws_manager.ws_app.send.assert_not_called()


class TestHandshakeErrorHandling(unittest.TestCase):
    """Test that handshake handles connection errors gracefully."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_handshake_with_send_exception(self):
        """Test that handshake handles exceptions when sending."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        self.ws_manager.ws_app.send.side_effect = Exception("Send failed")
        
        # Should not raise exception
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            try:
                self.ws_manager._send_handshake()
            except Exception as e:
                self.fail(f"Handshake raised exception: {e}")
        
        # Should log error
        self.mock_logger.log.assert_called()
        error_logs = [call for call in self.mock_logger.log.call_args_list 
                      if "error" in str(call).lower()]
        self.assertGreater(len(error_logs), 0)

    def test_handshake_with_null_ws_app(self):
        """Test that handshake handles null ws_app gracefully."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = None
        
        self.ws_manager._send_handshake()
        
        # Should return early and not attempt to send
        self.mock_logger.log.assert_not_called()

    def test_handshake_with_json_serialization_error(self):
        """Test that handshake handles JSON serialization errors."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        # This shouldn't normally happen, but test robustness
        
        with patch('ws_client.json.dumps', side_effect=TypeError("JSON error")):
            try:
                self.ws_manager._send_handshake()
            except Exception as e:
                self.fail(f"Handshake raised exception: {e}")


class TestDynamicFieldFormatting(unittest.TestCase):
    """Test dynamic fields (clientId, timestamp) are included and formatted correctly."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_timestamp_is_iso_format_with_z_suffix(self):
        """Test that timestamp is in ISO 8601 format with Z suffix."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:30:45.123456"
            self.ws_manager._send_handshake()
        
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        timestamp = sent_payload["timestamp"]
        
        # Should end with Z
        self.assertTrue(timestamp.endswith("Z"))
        # Should be ISO format before Z
        self.assertIn("T", timestamp)

    def test_timestamp_is_current_at_send_time(self):
        """Test that timestamp is set to current time when handshake is sent."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        expected_time = "2026-05-25T10:30:45.123456"
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = expected_time
            self.ws_manager._send_handshake()
        
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        timestamp = sent_payload["timestamp"]
        
        self.assertEqual(timestamp, expected_time + "Z")

    def test_clientId_is_included(self):
        """Test that clientId is included in handshake."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        self.assertEqual(sent_payload["clientId"], "iot-device-simulator")

    def test_protocol_version_format(self):
        """Test that protocol_version is in correct format."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        protocol_version = sent_payload["protocol_version"]
        
        # Should be a string in format "X.Y"
        self.assertIsInstance(protocol_version, str)
        self.assertRegex(protocol_version, r'^\d+\.\d+$')


class TestHandshakeLogging(unittest.TestCase):
    """Test that handshake events are logged correctly."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_handshake_success_logged(self):
        """Test that successful handshake is logged."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        # Check that handshake was logged
        log_calls = [str(call) for call in self.mock_logger.log.call_args_list]
        handshake_logs = [log for log in log_calls if "handshake" in log.lower()]
        self.assertGreater(len(handshake_logs), 0)

    def test_handshake_error_logged(self):
        """Test that handshake errors are logged."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        self.ws_manager.ws_app.send.side_effect = Exception("Network error")
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        # Check that error was logged
        log_calls = [str(call) for call in self.mock_logger.log.call_args_list]
        error_logs = [log for log in log_calls if "error" in log.lower()]
        self.assertGreater(len(error_logs), 0)


if __name__ == "__main__":
    unittest.main()
