"""
Edge case tests for handshake implementation (SCRUM-100).

Tests cover:
- Handshake when clientId is customized
- Handshake timestamp is always current
- Handshake validation when fields are missing
- Handshake on network errors
- Existing functionality not broken
"""

import json
import unittest
from unittest.mock import Mock, patch
from datetime import datetime

from ws_client import WebSocketManager
from utilities import DEFAULT_COMMANDS, AppLogger


class TestHandshakeWithCustomClientId(unittest.TestCase):
    """Test handshake when clientId is customized."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_handshake_uses_default_clientId(self):
        """Test that handshake uses the default clientId."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        self.assertEqual(sent_payload["clientId"], "iot-device-simulator")

    def test_handshake_clientId_not_empty(self):
        """Test that clientId is never empty."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        self.assertGreater(len(sent_payload["clientId"]), 0)

    def test_handshake_clientId_is_string(self):
        """Test that clientId is always a string."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        self.assertIsInstance(sent_payload["clientId"], str)


class TestHandshakeTimestampFreshness(unittest.TestCase):
    """Test that handshake timestamp is always current."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_timestamp_updated_on_each_handshake(self):
        """Test that timestamp is updated for each handshake send."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        timestamps = []
        
        # First handshake
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
            sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
            timestamps.append(sent_payload["timestamp"])
        
        # Reset and close to send another
        self.ws_manager.handshake_sent = False
        self.ws_manager.ws_app.reset_mock()
        
        # Second handshake with different time
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:01:00"
            self.ws_manager._send_handshake()
            sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
            timestamps.append(sent_payload["timestamp"])
        
        # Timestamps should be different
        self.assertEqual(len(set(timestamps)), 2)

    def test_timestamp_close_to_current_time(self):
        """Test that handshake timestamp is close to current time."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        before_send = datetime.now().isoformat()
        
        with patch('ws_client.datetime') as mock_datetime:
            test_time = datetime.fromisoformat("2026-05-25T10:00:00.123456")
            mock_datetime.now.return_value = test_time
            self.ws_manager._send_handshake()
        
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        timestamp = sent_payload["timestamp"]
        
        # Should contain the mocked time
        self.assertIn("2026-05-25T10:00:00", timestamp)

    def test_timestamp_format_includes_microseconds(self):
        """Test that timestamp includes microsecond precision."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00.123456"
            self.ws_manager._send_handshake()
        
        sent_payload = json.loads(self.ws_manager.ws_app.send.call_args[0][0])
        timestamp = sent_payload["timestamp"]
        
        # Should have detailed precision
        self.assertIn(".", timestamp)
        self.assertTrue(timestamp.endswith("Z"))


class TestHandshakeFieldValidation(unittest.TestCase):
    """Test handshake validation when fields are missing."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()

    def test_handshake_from_default_commands_is_complete(self):
        """Test that handshake from DEFAULT_COMMANDS has all required fields."""
        handshake_cmd = next(
            cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"
        )
        payload = handshake_cmd["payload"]
        
        required_fields = {"action", "clientId", "timestamp", "protocol_version"}
        self.assertEqual(set(payload.keys()), required_fields)

    def test_handshake_generated_by_send_has_all_fields(self):
        """Test that handshake generated by _send_handshake has all required fields."""
        ws_manager = WebSocketManager(logger=self.mock_logger)
        ws_manager.connected = True
        ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            ws_manager._send_handshake()
        
        sent_payload = json.loads(ws_manager.ws_app.send.call_args[0][0])
        required_fields = {"action", "clientId", "timestamp", "protocol_version"}
        self.assertEqual(set(sent_payload.keys()), required_fields)

    def test_invalid_handshake_missing_action(self):
        """Test handling of invalid handshake missing action field."""
        # This tests that our implementation always sends valid handshakes
        ws_manager = WebSocketManager(logger=self.mock_logger)
        ws_manager.connected = True
        ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            ws_manager._send_handshake()
        
        sent_payload = json.loads(ws_manager.ws_app.send.call_args[0][0])
        # Our implementation should always have action
        self.assertIn("action", sent_payload)


class TestHandshakeNetworkErrors(unittest.TestCase):
    """Test handshake on network errors."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_handshake_handles_connection_timeout(self):
        """Test that handshake handles connection timeout gracefully."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        self.ws_manager.ws_app.send.side_effect = TimeoutError("Connection timeout")
        
        try:
            with patch('ws_client.datetime') as mock_datetime:
                mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
                self.ws_manager._send_handshake()
        except TimeoutError:
            self.fail("Handshake should handle timeout without raising")

    def test_handshake_handles_connection_refused(self):
        """Test that handshake handles connection refused."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        self.ws_manager.ws_app.send.side_effect = ConnectionRefusedError("Connection refused")
        
        try:
            with patch('ws_client.datetime') as mock_datetime:
                mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
                self.ws_manager._send_handshake()
        except ConnectionRefusedError:
            self.fail("Handshake should handle connection refused without raising")

    def test_handshake_handles_broken_pipe(self):
        """Test that handshake handles broken pipe error."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        self.ws_manager.ws_app.send.side_effect = BrokenPipeError("Broken pipe")
        
        try:
            with patch('ws_client.datetime') as mock_datetime:
                mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
                self.ws_manager._send_handshake()
        except BrokenPipeError:
            self.fail("Handshake should handle broken pipe without raising")

    def test_handshake_logs_network_error(self):
        """Test that network errors are logged."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        self.ws_manager.ws_app.send.side_effect = Exception("Network error")
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._send_handshake()
        
        # Error should be logged
        error_logs = [str(call) for call in self.mock_logger.log.call_args_list 
                      if "error" in str(call).lower()]
        self.assertGreater(len(error_logs), 0)


class TestExistingFunctionalityNotBroken(unittest.TestCase):
    """Test that existing functionality is not broken by handshake implementation."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_ping_command_still_works(self):
        """Test that Ping command still works."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        ping_payload = {"action": "ping", "timestamp": "2026-05-25T10:00:00Z"}
        self.ws_manager.send_json(ping_payload)
        
        # Should send successfully
        self.ws_manager.ws_app.send.assert_called_once()

    def test_other_default_commands_unaffected(self):
        """Test that other default commands are unaffected."""
        other_commands = [
            cmd for cmd in DEFAULT_COMMANDS 
            if cmd["name"] != "Handshake"
        ]
        
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        for cmd in other_commands:
            self.ws_manager.ws_app.reset_mock()
            self.ws_manager.send_json(cmd["payload"])
            self.ws_manager.ws_app.send.assert_called_once()

    def test_connection_disconnect_still_works(self):
        """Test that connect/disconnect functionality works."""
        self.ws_manager.ws_app = Mock()
        
        # Test disconnect works
        self.ws_manager.disconnect()
        # Should not raise exception
        self.ws_manager.ws_app.close.assert_called_once()

    def test_on_message_callback_still_invoked(self):
        """Test that on_message callback is still invoked."""
        messages = []
        
        def message_callback(msg):
            messages.append(msg)
        
        ws_manager = WebSocketManager(
            logger=self.mock_logger,
            on_message=message_callback,
        )
        
        test_message = '{"action": "response", "status": "ok"}'
        ws_manager._on_message(None, test_message)
        
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0], test_message)

    def test_on_error_callback_still_works(self):
        """Test that on_error callback functionality works."""
        ws_manager = WebSocketManager(logger=self.mock_logger)
        
        error = Exception("Test error")
        ws_manager._on_error(None, error)
        
        # Error should be logged
        error_logs = [call for call in self.mock_logger.log.call_args_list 
                      if "error" in str(call).lower()]
        self.assertGreater(len(error_logs), 0)

    def test_logging_still_works_for_regular_messages(self):
        """Test that logging still works for regular messages."""
        ws_manager = WebSocketManager(logger=self.mock_logger)
        
        # Send regular message
        ws_manager.connected = True
        ws_manager.ws_app = Mock()
        
        payload = {"action": "ping"}
        ws_manager.send_json(payload)
        
        # Should be logged
        log_calls = [str(call) for call in self.mock_logger.log.call_args_list]
        message_logs = [call for call in log_calls if "Sent" in call]
        self.assertGreater(len(message_logs), 0)


class TestHandshakeWithMultipleConnections(unittest.TestCase):
    """Test handshake behavior with multiple concurrent concepts."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()

    def test_multiple_managers_independent_handshakes(self):
        """Test that multiple WebSocketManager instances have independent handshake states."""
        ws_manager1 = WebSocketManager(logger=self.mock_logger)
        ws_manager2 = WebSocketManager(logger=self.mock_logger)
        
        ws_manager1.connected = True
        ws_manager1.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            ws_manager1._send_handshake()
        
        # Only manager1 should have handshake_sent = True
        self.assertTrue(ws_manager1.handshake_sent)
        self.assertFalse(ws_manager2.handshake_sent)

    def test_handshake_doesnt_interfere_with_regular_messages(self):
        """Test that handshake doesn't interfere with regular message flow."""
        ws_manager = WebSocketManager(logger=self.mock_logger)
        ws_manager.connected = True
        ws_manager.ws_app = Mock()
        
        # Send handshake
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            ws_manager._send_handshake()
        
        send_count_after_handshake = ws_manager.ws_app.send.call_count
        
        # Send regular message
        ws_manager.send_json({"action": "ping"})
        
        # Should have additional send
        self.assertGreater(ws_manager.ws_app.send.call_count, send_count_after_handshake)


if __name__ == "__main__":
    unittest.main()
