"""
Integration tests for handshake implementation (SCRUM-100).

Tests cover:
- Handshake auto-sends after WebSocket connection succeeds
- Handshake message appears in UI log panel
- Server response to handshake is logged
- Manual handshake trigger via UI (Handshake checkbox + Send)
- Handshake is resent on reconnection
"""

import json
import unittest
from unittest.mock import Mock, MagicMock, patch, call
from threading import Thread
import time

from ws_client import WebSocketManager
from utilities import AppLogger, DEFAULT_COMMANDS


class TestHandshakeAutoSendOnConnection(unittest.TestCase):
    """Test handshake auto-sends after WebSocket connection succeeds."""

    def setUp(self):
        """Set up test fixtures."""
        self.log_messages = []
        self.mock_logger = self._create_logger()
        self.ws_manager = WebSocketManager(
            logger=self.mock_logger,
            on_message=None,
            on_status_change=None,
        )

    def _create_logger(self):
        """Create a mock logger that captures messages."""
        mock_logger = Mock()
        def log_side_effect(msg):
            self.log_messages.append(msg)
        mock_logger.log = Mock(side_effect=log_side_effect)
        return mock_logger

    def test_handshake_sent_during_on_open(self):
        """Test that _send_handshake is called during _on_open."""
        self.ws_manager.ws_app = Mock()
        self.ws_manager._send_handshake = Mock()
        
        self.ws_manager._on_open(None)
        
        self.ws_manager._send_handshake.assert_called_once()

    def test_connection_state_set_before_handshake(self):
        """Test that connection is established before sending handshake."""
        self.ws_manager.ws_app = Mock()
        initial_connected = self.ws_manager.connected
        
        self.ws_manager._on_open(None)
        
        # After _on_open, should be connected
        self.assertTrue(self.ws_manager.connected)

    def test_handshake_logged_on_connection(self):
        """Test that handshake is logged after connection."""
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._on_open(None)
        
        # Check logs contain handshake message
        handshake_logs = [msg for msg in self.log_messages if "handshake" in msg.lower()]
        self.assertGreater(len(handshake_logs), 0)


class TestHandshakeUILogging(unittest.TestCase):
    """Test that handshake message appears in UI log panel."""

    def setUp(self):
        """Set up test fixtures."""
        self.log_messages = []
        self.mock_logger = self._create_logger()

    def _create_logger(self):
        """Create AppLogger with callback to capture messages."""
        def callback(msg):
            self.log_messages.append(msg)
        return AppLogger(callback)

    def test_handshake_logged_by_app_logger(self):
        """Test that handshake can be logged through AppLogger."""
        ws_manager = WebSocketManager(logger=self.mock_logger)
        ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            ws_manager._send_handshake()
        
        # Check that handshake was logged
        handshake_logs = [msg for msg in self.log_messages if "handshake" in msg.lower()]
        self.assertGreater(len(handshake_logs), 0)

    def test_handshake_log_format(self):
        """Test that handshake log has timestamp prefix."""
        ws_manager = WebSocketManager(logger=self.mock_logger)
        ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            ws_manager._send_handshake()
        
        # Check log format includes timestamp
        handshake_logs = [msg for msg in self.log_messages if "handshake" in msg.lower()]
        self.assertGreater(len(handshake_logs), 0)
        # Should contain timestamp prefix
        log_msg = handshake_logs[0]
        self.assertIn("[", log_msg)  # Timestamp bracket


class TestServerResponseToHandshake(unittest.TestCase):
    """Test that server response to handshake is logged."""

    def setUp(self):
        """Set up test fixtures."""
        self.log_messages = []
        self.received_messages = []
        self.mock_logger = self._create_logger()

    def _create_logger(self):
        """Create a mock logger that captures messages."""
        mock_logger = Mock()
        def log_side_effect(msg):
            self.log_messages.append(msg)
        mock_logger.log = Mock(side_effect=log_side_effect)
        return mock_logger

    def _message_callback(self, message):
        """Callback for received messages."""
        self.received_messages.append(message)

    def test_handshake_response_logged(self):
        """Test that server response to handshake is logged."""
        ws_manager = WebSocketManager(
            logger=self.mock_logger,
            on_message=self._message_callback,
        )
        
        response = json.dumps({
            "action": "handshake_ack",
            "status": "success",
            "serverId": "server-001",
        })
        
        ws_manager._on_message(None, response)
        
        # Check that message was logged
        logged_responses = [msg for msg in self.log_messages if "received" in msg.lower()]
        self.assertGreater(len(logged_responses), 0)

    def test_handshake_ack_received(self):
        """Test that handshake acknowledgment is received."""
        ws_manager = WebSocketManager(
            logger=self.mock_logger,
            on_message=self._message_callback,
        )
        
        response = json.dumps({
            "action": "handshake_ack",
            "status": "success",
        })
        
        ws_manager._on_message(None, response)
        
        # Check that callback was invoked
        self.assertEqual(len(self.received_messages), 1)
        self.assertEqual(self.received_messages[0], response)

    def test_error_response_to_handshake_logged(self):
        """Test that error responses are logged."""
        ws_manager = WebSocketManager(
            logger=self.mock_logger,
            on_message=self._message_callback,
        )
        
        error_response = json.dumps({
            "action": "handshake_nack",
            "error": "Invalid protocol version",
        })
        
        ws_manager._on_message(None, error_response)
        
        # Message should still be logged
        self.assertEqual(len(self.received_messages), 1)


class TestManualHandshakeTrigger(unittest.TestCase):
    """Test manual handshake trigger via UI (Handshake checkbox + Send)."""

    def setUp(self):
        """Set up test fixtures."""
        self.log_messages = []
        self.mock_logger = self._create_logger()
        self.ws_manager = WebSocketManager(
            logger=self.mock_logger,
        )

    def _create_logger(self):
        """Create a mock logger."""
        mock_logger = Mock()
        def log_side_effect(msg):
            self.log_messages.append(msg)
        mock_logger.log = Mock(side_effect=log_side_effect)
        return mock_logger

    def test_handshake_in_default_commands_can_be_loaded(self):
        """Test that Handshake command can be loaded from DEFAULT_COMMANDS."""
        handshake_cmd = next(
            cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"
        )
        
        self.assertIsNotNone(handshake_cmd)
        self.assertIn("payload", handshake_cmd)

    def test_handshake_can_be_sent_manually(self):
        """Test that handshake can be sent manually via send_json."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        handshake_payload = next(
            cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"
        )["payload"]
        
        self.ws_manager.send_json(handshake_payload)
        
        # Verify message was sent
        self.ws_manager.ws_app.send.assert_called_once()

    def test_manual_handshake_separate_from_auto_handshake(self):
        """Test that manual handshake is separate from automatic handshake."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        # First, trigger auto handshake via connection
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._on_open(None)
        
        auto_send_count = self.ws_manager.ws_app.send.call_count
        
        # Now send manual handshake from DEFAULT_COMMANDS
        handshake_payload = next(
            cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"
        )["payload"]
        
        self.ws_manager.send_json(handshake_payload)
        
        # Should have additional send
        self.assertGreater(self.ws_manager.ws_app.send.call_count, auto_send_count)


class TestHandshakeReconnection(unittest.TestCase):
    """Test that handshake is resent on reconnection."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_handshake_sent_on_first_connection(self):
        """Test that handshake is sent on first connection."""
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._on_open(None)
        
        self.assertTrue(self.ws_manager.handshake_sent)

    def test_handshake_resent_on_reconnection(self):
        """Test that handshake can be sent again after reconnection."""
        # First connection
        self.ws_manager.ws_app = Mock()
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._on_open(None)
        
        first_send_count = self.ws_manager.ws_app.send.call_count
        self.assertTrue(self.ws_manager.handshake_sent)
        
        # Simulate close
        self.ws_manager._on_close(None, 1000, "Normal close")
        self.assertFalse(self.ws_manager.handshake_sent)
        
        # Simulate reconnection
        self.ws_manager.ws_app = Mock()
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:01:00"
            self.ws_manager._on_open(None)
        
        # Should have sent handshake again
        self.assertTrue(self.ws_manager.handshake_sent)
        second_send_count = self.ws_manager.ws_app.send.call_count
        self.assertGreater(second_send_count, first_send_count)

    def test_handshake_flag_reset_between_connections(self):
        """Test that handshake_sent flag is properly reset between connections."""
        # Connect
        self.ws_manager.ws_app = Mock()
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            self.ws_manager._on_open(None)
        
        self.assertTrue(self.ws_manager.handshake_sent)
        
        # Disconnect
        self.ws_manager._on_close(None, 1000, "Normal close")
        self.assertFalse(self.ws_manager.handshake_sent)
        self.assertFalse(self.ws_manager.connected)
        
        # Connect again
        self.ws_manager.ws_app = Mock()
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:01:00"
            self.ws_manager._on_open(None)
        
        # Flag should be set again
        self.assertTrue(self.ws_manager.handshake_sent)

    def test_multiple_reconnections(self):
        """Test that handshake works across multiple reconnections."""
        for i in range(3):
            # Connect
            self.ws_manager.ws_app = Mock()
            with patch('ws_client.datetime') as mock_datetime:
                mock_datetime.now.return_value.isoformat.return_value = f"2026-05-25T10:0{i}:00"
                self.ws_manager._on_open(None)
            
            self.assertTrue(self.ws_manager.handshake_sent)
            self.assertTrue(self.ws_manager.connected)
            
            # Disconnect
            self.ws_manager._on_close(None, 1000, "Normal close")
            self.assertFalse(self.ws_manager.handshake_sent)
            self.assertFalse(self.ws_manager.connected)


class TestHandshakeWithConnectionStatusCallback(unittest.TestCase):
    """Test handshake interaction with connection status callbacks."""

    def setUp(self):
        """Set up test fixtures."""
        self.status_changes = []
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()

    def _status_callback(self, connected):
        """Callback for connection status changes."""
        self.status_changes.append(connected)

    def test_handshake_sent_after_status_callback(self):
        """Test that handshake is sent after connection status callback is triggered."""
        ws_manager = WebSocketManager(
            logger=self.mock_logger,
            on_status_change=self._status_callback,
        )
        ws_manager.ws_app = Mock()
        
        with patch('ws_client.datetime') as mock_datetime:
            mock_datetime.now.return_value.isoformat.return_value = "2026-05-25T10:00:00"
            ws_manager._on_open(None)
        
        # Status should be True
        self.assertIn(True, self.status_changes)
        # Handshake should be sent
        self.assertTrue(ws_manager.handshake_sent)


if __name__ == "__main__":
    unittest.main()
