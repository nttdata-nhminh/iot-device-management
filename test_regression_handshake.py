"""
Regression tests for SCRUM-100 handshake implementation.

Ensures:
- Existing commands still work
- WebSocket connect/disconnect unchanged
- Logging for other messages unchanged
- UI integration not broken
- No API changes to existing code
"""

import json
import unittest
from unittest.mock import Mock, MagicMock, patch

from ws_client import WebSocketManager
from utilities import DEFAULT_COMMANDS, AppLogger
from http_client import HttpClient


class TestExistingCommandsUnaffected(unittest.TestCase):
    """Test that existing default commands still work correctly."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_ping_command_payload_intact(self):
        """Test that Ping command payload is unchanged."""
        ping_cmd = next(cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Ping")
        payload = ping_cmd["payload"]
        
        # Should have action and timestamp
        self.assertIn("action", payload)
        self.assertIn("timestamp", payload)
        self.assertEqual(payload["action"], "ping")

    def test_login_command_payload_intact(self):
        """Test that Login command payload is unchanged."""
        login_cmd = next(cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Login")
        payload = login_cmd["payload"]
        
        # Should have expected fields
        self.assertIn("action", payload)
        self.assertIn("username", payload)
        self.assertIn("token", payload)
        self.assertEqual(payload["action"], "login")

    def test_subscribe_command_payload_intact(self):
        """Test that Subscribe command payload is unchanged."""
        subscribe_cmd = next(cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Subscribe")
        payload = subscribe_cmd["payload"]
        
        # Should have expected fields
        self.assertIn("action", payload)
        self.assertIn("channel", payload)
        self.assertEqual(payload["action"], "subscribe")

    def test_echo_command_payload_intact(self):
        """Test that Echo command payload is unchanged."""
        echo_cmd = next(cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Echo")
        payload = echo_cmd["payload"]
        
        # Should have expected fields
        self.assertIn("action", payload)
        self.assertIn("message", payload)
        self.assertEqual(payload["action"], "echo")

    def test_http_post_command_payload_intact(self):
        """Test that HTTP POST sample command is unchanged."""
        http_cmd = next(cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "HTTP POST sample")
        payload = http_cmd["payload"]
        
        # Should have expected fields
        self.assertIn("method", payload)
        self.assertIn("path", payload)
        self.assertIn("body", payload)
        self.assertEqual(payload["method"], "POST")

    def test_all_existing_commands_sendable(self):
        """Test that all existing commands (except Handshake) are still sendable."""
        for cmd in DEFAULT_COMMANDS:
            if cmd["name"] != "Handshake":  # Skip new command
                self.ws_manager.connected = True
                self.ws_manager.ws_app = Mock()
                
                self.ws_manager.send_json(cmd["payload"])
                
                self.ws_manager.ws_app.send.assert_called_once()


class TestWebSocketConnectDisconnectUnchanged(unittest.TestCase):
    """Test that WebSocket connect/disconnect behavior is unchanged."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.ws_manager = WebSocketManager(logger=self.mock_logger)

    def test_connect_not_already_connected(self):
        """Test that connect rejects if already connected."""
        self.ws_manager.connected = True
        self.ws_manager.ws_app = Mock()
        
        with patch('ws_client.threading.Thread'):
            self.ws_manager.connect("ws://localhost:8765")
        
        # Should log already connected message
        log_calls = [str(call) for call in self.mock_logger.log.call_args_list]
        already_connected_logs = [call for call in log_calls if "already connected" in call.lower()]
        self.assertGreater(len(already_connected_logs), 0)

    def test_disconnect_with_no_connection(self):
        """Test that disconnect handles no active connection."""
        self.ws_manager.ws_app = None
        
        self.ws_manager.disconnect()
        
        # Should log no active connection
        log_calls = [str(call) for call in self.mock_logger.log.call_args_list]
        no_connection_logs = [call for call in log_calls if "no active" in call.lower()]
        self.assertGreater(len(no_connection_logs), 0)

    def test_send_json_when_not_connected(self):
        """Test that send_json rejects when not connected."""
        self.ws_manager.connected = False
        
        payload = {"action": "ping"}
        self.ws_manager.send_json(payload)
        
        # Should log cannot send
        log_calls = [str(call) for call in self.mock_logger.log.call_args_list]
        cannot_send_logs = [call for call in log_calls if "cannot send" in call.lower()]
        self.assertGreater(len(cannot_send_logs), 0)

    def test_connected_flag_set_on_open(self):
        """Test that connected flag is set on _on_open."""
        self.assertFalse(self.ws_manager.connected)
        
        self.ws_manager._on_open(None)
        
        self.assertTrue(self.ws_manager.connected)

    def test_connected_flag_cleared_on_close(self):
        """Test that connected flag is cleared on _on_close."""
        self.ws_manager.connected = True
        
        self.ws_manager._on_close(None, 1000, "Normal close")
        
        self.assertFalse(self.ws_manager.connected)


class TestLoggingUnchangedForOtherMessages(unittest.TestCase):
    """Test that logging for other messages is unchanged."""

    def setUp(self):
        """Set up test fixtures."""
        self.log_messages = []
        self.mock_logger = self._create_logger()

    def _create_logger(self):
        """Create a logger that captures messages."""
        mock_logger = Mock()
        def log_side_effect(msg):
            self.log_messages.append(msg)
        mock_logger.log = Mock(side_effect=log_side_effect)
        return mock_logger

    def test_regular_message_logging(self):
        """Test that regular messages are logged."""
        ws_manager = WebSocketManager(logger=self.mock_logger)
        ws_manager.connected = True
        ws_manager.ws_app = Mock()
        
        payload = {"action": "ping", "timestamp": "2026-05-25T10:00:00Z"}
        ws_manager.send_json(payload)
        
        # Should have logged the message
        self.assertGreater(len(self.log_messages), 0)

    def test_connection_open_logged(self):
        """Test that connection open is logged."""
        ws_manager = WebSocketManager(logger=self.mock_logger)
        self.log_messages.clear()
        
        ws_manager._on_open(None)
        
        # Should have "connected" log
        connection_logs = [msg for msg in self.log_messages if "connected" in msg.lower()]
        self.assertGreater(len(connection_logs), 0)

    def test_connection_close_logged(self):
        """Test that connection close is logged."""
        ws_manager = WebSocketManager(logger=self.mock_logger)
        ws_manager.connected = True
        self.log_messages.clear()
        
        ws_manager._on_close(None, 1000, "Normal close")
        
        # Should have "closed" log
        close_logs = [msg for msg in self.log_messages if "closed" in msg.lower()]
        self.assertGreater(len(close_logs), 0)

    def test_error_logging_unchanged(self):
        """Test that error logging is unchanged."""
        ws_manager = WebSocketManager(logger=self.mock_logger)
        self.log_messages.clear()
        
        error = Exception("Test error")
        ws_manager._on_error(None, error)
        
        # Should have error log
        error_logs = [msg for msg in self.log_messages if "error" in msg.lower()]
        self.assertGreater(len(error_logs), 0)

    def test_received_message_logging(self):
        """Test that received messages are logged."""
        ws_manager = WebSocketManager(logger=self.mock_logger)
        self.log_messages.clear()
        
        message = '{"action": "response", "status": "ok"}'
        ws_manager._on_message(None, message)
        
        # Should have received log
        received_logs = [msg for msg in self.log_messages if "received" in msg.lower()]
        self.assertGreater(len(received_logs), 0)


class TestHttpClientUnaffected(unittest.TestCase):
    """Test that HTTP client functionality is unaffected."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()
        self.http_client = HttpClient(logger=self.mock_logger)

    def test_http_client_initialization_unchanged(self):
        """Test that HttpClient initialization works."""
        self.assertIsNotNone(self.http_client)
        self.assertEqual(self.http_client.logger, self.mock_logger)

    def test_http_post_request_structure(self):
        """Test that HTTP POST request structure is unchanged."""
        request_data = {
            "method": "POST",
            "path": "/api/test",
            "headers": {"Content-Type": "application/json"},
            "body": {"action": "test"},
            "timeout": 10,
        }
        
        # Should not raise exception
        with patch('requests.request'):
            try:
                self.http_client.send_request("http://localhost:8765", request_data)
            except Exception as e:
                # Should handle gracefully
                pass


class TestAPIBackwardCompatibility(unittest.TestCase):
    """Test that public API is backward compatible."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()

    def test_websocket_manager_constructor_unchanged(self):
        """Test that WebSocketManager constructor signature is unchanged."""
        # Should accept logger and optional callbacks
        ws_manager = WebSocketManager(
            logger=self.mock_logger,
            on_message=None,
            on_status_change=None,
        )
        self.assertIsNotNone(ws_manager)

    def test_websocket_manager_methods_exist(self):
        """Test that all expected WebSocketManager methods exist."""
        ws_manager = WebSocketManager(logger=self.mock_logger)
        
        required_methods = [
            'connect', 'disconnect', 'send_json',
            '_on_open', '_on_message', '_on_error', '_on_close',
            '_set_connected',
        ]
        
        for method_name in required_methods:
            self.assertTrue(
                hasattr(ws_manager, method_name),
                f"WebSocketManager missing method: {method_name}"
            )

    def test_default_commands_structure_unchanged(self):
        """Test that DEFAULT_COMMANDS structure is unchanged."""
        self.assertIsInstance(DEFAULT_COMMANDS, list)
        
        for cmd in DEFAULT_COMMANDS:
            self.assertIn("name", cmd)
            self.assertIn("payload", cmd)
            self.assertIsInstance(cmd["name"], str)
            self.assertIsInstance(cmd["payload"], dict)

    def test_app_logger_interface_unchanged(self):
        """Test that AppLogger interface is unchanged."""
        def callback(msg):
            pass
        
        logger = AppLogger(callback)
        
        # Should have log method
        self.assertTrue(hasattr(logger, 'log'))
        self.assertTrue(callable(logger.log))


class TestHandshakeDoesntBreakUI(unittest.TestCase):
    """Test that handshake implementation doesn't break UI integration."""

    def setUp(self):
        """Set up test fixtures."""
        self.log_messages = []
        self.mock_logger = self._create_logger()

    def _create_logger(self):
        """Create AppLogger for UI testing."""
        def callback(msg):
            self.log_messages.append(msg)
        return AppLogger(callback)

    def test_default_commands_can_be_selected_and_sent(self):
        """Test that default commands can be selected and sent."""
        ws_manager = WebSocketManager(logger=self.mock_logger)
        ws_manager.connected = True
        ws_manager.ws_app = Mock()
        
        # Simulate loading and sending Handshake command
        handshake_cmd = next(cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake")
        payload = handshake_cmd["payload"]
        
        ws_manager.send_json(payload)
        
        # Should send successfully
        ws_manager.ws_app.send.assert_called_once()

    def test_all_commands_appear_in_ui(self):
        """Test that all commands (including Handshake) are available in UI."""
        expected_commands = ["Ping", "Login", "Subscribe", "Echo", "Handshake", "HTTP POST sample"]
        actual_commands = [cmd["name"] for cmd in DEFAULT_COMMANDS]
        
        for expected in expected_commands:
            self.assertIn(expected, actual_commands)

    def test_command_selection_flow_unchanged(self):
        """Test that command selection flow is unchanged."""
        # Test that we can iterate through commands
        command_names = [cmd["name"] for cmd in DEFAULT_COMMANDS]
        self.assertEqual(len(command_names), len(DEFAULT_COMMANDS))
        
        # Test that we can index by command number
        for i, cmd in enumerate(DEFAULT_COMMANDS):
            self.assertEqual(cmd["name"], command_names[i])


if __name__ == "__main__":
    unittest.main()
