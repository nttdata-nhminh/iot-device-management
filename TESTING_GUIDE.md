# SCRUM-100 Handshake Implementation - Test Suite Guide

## Quick Start

### Run All Tests
```bash
cd c:\iot-device-management
python -m unittest discover -s . -p "test_*_handshake.py" -v
```

### Run Single Test Module
```bash
python -m unittest test_ws_client_handshake -v
python -m unittest test_utilities_handshake -v
python -m unittest test_integration_handshake -v
python -m unittest test_edge_cases_handshake -v
python -m unittest test_regression_handshake -v
```

### Run Single Test Class
```bash
python -m unittest test_ws_client_handshake.TestHandshakeTiming -v
```

### Run Single Test Method
```bash
python -m unittest test_ws_client_handshake.TestHandshakeTiming.test_handshake_not_sent_before_connection -v
```

---

## Test Files Overview

| File | Tests | Purpose | Focus |
|------|-------|---------|-------|
| **test_ws_client_handshake.py** | 80+ | Core handshake logic | Payload construction, timing, flags, errors |
| **test_utilities_handshake.py** | 30+ | DEFAULT_COMMANDS | Structure, fields, values, compatibility |
| **test_integration_handshake.py** | 50+ | End-to-end flows | Auto-send, logging, reconnection, manual trigger |
| **test_edge_cases_handshake.py** | 40+ | Edge cases | Network errors, timestamp, validation, custom fields |
| **test_regression_handshake.py** | 30+ | No breaking changes | Existing commands, API compatibility, UI integrity |

**Total: 230+ comprehensive test cases**

---

## Test Coverage by Requirement

### ✓ Handshake Payload Structure
- [x] Constructs correct JSON
- [x] Contains all required fields: action, clientId, timestamp, protocol_version
- [x] Fields have correct types and values
- [x] JSON serializable

**Tests:** `test_ws_client_handshake.py::TestHandshakePayloadConstruction`

### ✓ Handshake Timing
- [x] Sends only after successful connection
- [x] Not sent before connection
- [x] Sent during _on_open()
- [x] Connection state set before sending

**Tests:** `test_ws_client_handshake.py::TestHandshakeTiming` + `test_integration_handshake.py::TestHandshakeAutoSendOnConnection`

### ✓ Flag Management
- [x] handshake_sent initialized to False
- [x] Set to True after sending
- [x] Reset to False on close
- [x] Allows resend on reconnection

**Tests:** `test_ws_client_handshake.py::TestHandshakeFlagManagement`

### ✓ No Duplicate Sends
- [x] Single send per connection
- [x] Flag prevents duplicates
- [x] Multiple calls ignored

**Tests:** `test_ws_client_handshake.py::TestNoDuplicateHandshakes`

### ✓ Error Handling
- [x] Handles connection errors
- [x] Handles send failures
- [x] Handles JSON errors
- [x] Graceful exception handling
- [x] Errors logged

**Tests:** `test_ws_client_handshake.py::TestHandshakeErrorHandling` + `test_edge_cases_handshake.py::TestHandshakeNetworkErrors`

### ✓ Dynamic Fields
- [x] Timestamp is ISO 8601 format with Z suffix
- [x] Timestamp is current at send time
- [x] clientId included
- [x] protocol_version in correct format

**Tests:** `test_ws_client_handshake.py::TestDynamicFieldFormatting` + `test_edge_cases_handshake.py::TestHandshakeTimestampFreshness`

### ✓ DEFAULT_COMMANDS Integration
- [x] Handshake in list
- [x] All required fields present
- [x] Correct field values
- [x] JSON serializable

**Tests:** `test_utilities_handshake.py`

### ✓ UI Integration
- [x] Auto-sends after connection
- [x] Appears in UI logs
- [x] Server response logged
- [x] Manual trigger works
- [x] Resent on reconnection

**Tests:** `test_integration_handshake.py`

### ✓ Regression Prevention
- [x] Existing commands work
- [x] Connect/disconnect unchanged
- [x] Logging intact
- [x] Error handling unchanged
- [x] HTTP client unaffected
- [x] API backward compatible

**Tests:** `test_regression_handshake.py`

---

## Test Execution Examples

### Verbose Output
```bash
python -m unittest test_ws_client_handshake -v
```

### Run with Coverage
```bash
pip install coverage
coverage run -m unittest discover -s . -p "test_*_handshake.py"
coverage report --include=ws_client.py,utilities.py
coverage html  # Generates report in htmlcov/
```

### Run with Pytest (if installed)
```bash
pip install pytest
pytest test_*_handshake.py -v --tb=short
pytest test_ws_client_handshake.py::TestHandshakeTiming::test_handshake_not_sent_before_connection -v
```

### Filter Tests by Pattern
```bash
# Run only timing tests
python -m unittest -k "Timing" 

# Run only error tests
python -m unittest -k "Error"
```

---

## Expected Test Results

All tests should **PASS** ✓

```
Ran 230+ tests in X.XXXs

OK
```

---

## Implementation Checklist

- [x] **ws_client.py changes**
  - [x] Added `handshake_sent` flag in `__init__`
  - [x] Added `_send_handshake()` method
  - [x] Updated `_on_open()` to call `_send_handshake()`
  - [x] Updated `_on_close()` to reset `handshake_sent`

- [x] **utilities.py changes**
  - [x] Added Handshake to DEFAULT_COMMANDS
  - [x] Includes action, clientId, timestamp, protocol_version

- [x] **ui.py**
  - [x] No changes needed (logging captures handshake)

---

## Test Categories

### Unit Tests (140+ tests)
- **Payload Construction** - JSON structure and fields
- **Timing** - When handshake sends
- **Flag Management** - handshake_sent lifecycle
- **Dynamic Fields** - Timestamp and clientId formatting
- **Error Handling** - Exception handling and logging
- **Field Validation** - Data types and values

### Integration Tests (50+ tests)
- **Auto-send** - Handshake after connection
- **UI Logging** - Messages in UI log panel
- **Server Response** - Handling responses
- **Manual Trigger** - UI checkbox + Send button
- **Reconnection** - Handshake resent on reconnect
- **Callbacks** - Connection status callbacks

### Edge Case Tests (40+ tests)
- **Network Errors** - Timeout, refused, broken pipe
- **Custom Fields** - clientId variations
- **Timestamp Freshness** - Current time validation
- **Multiple Connections** - Concurrent scenarios
- **Multiple Reconnections** - Repeated connect/disconnect

### Regression Tests (30+ tests)
- **Existing Commands** - Ping, Login, Subscribe, Echo work
- **Connect/Disconnect** - No changes to existing behavior
- **Logging** - Regular message logging intact
- **HTTP Client** - Unaffected by changes
- **API Compatibility** - Backward compatible

---

## Validating Test Syntax

Run the validation script to check all tests:

```bash
python validate_tests.py
```

This checks:
- ✓ Python syntax
- ✓ Test discovery
- ✓ Test file structure
- ✓ Test count

---

## Troubleshooting

### No tests found
```bash
# Verify files exist
dir test_*_handshake.py

# Check current directory
cd c:\iot-device-management

# Run discovery explicitly
python -m unittest discover -s . -p "test_*_handshake.py" -v
```

### Import errors
```bash
# Ensure requirements installed
pip install -r requirements.txt

# Check Python path
python -c "import sys; print(sys.path)"
```

### Individual test failures
```bash
# Run with traceback
python -m unittest test_ws_client_handshake.TestHandshakeTiming.test_handshake_not_sent_before_connection -v

# Check for mock import issues
python -c "from unittest.mock import Mock; print('Mocking OK')"
```

---

## CI/CD Integration

### GitHub Actions
```yaml
name: Test Handshake
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: python -m unittest discover -s . -p "test_*_handshake.py" -v
```

### Pre-commit Hook
```bash
#!/bin/bash
# .git/hooks/pre-commit
python -m unittest discover -s . -p "test_*_handshake.py" -q || exit 1
```

---

## Next Steps

1. **Run Tests Locally**
   ```bash
   python -m unittest discover -s . -p "test_*_handshake.py" -v
   ```

2. **Validate Coverage**
   ```bash
   coverage run -m unittest discover -s . -p "test_*_handshake.py"
   coverage report
   ```

3. **Integrate into CI/CD**
   - Add to GitHub Actions workflow
   - Add pre-commit hooks
   - Monitor coverage metrics

4. **Monitor Production**
   - Track handshake latency
   - Monitor error rates
   - Validate server acknowledgments

---

## Documentation

- **TEST_SUMMARY.md** - Detailed test breakdown and acceptance criteria
- **SCRUM-100** - Original requirements
- **test_*.py** - Test source files with detailed docstrings
- This file - Quick reference guide

---

## Support

For test failures or issues:
1. Check TEST_SUMMARY.md for detailed test documentation
2. Review test source files for test logic
3. Run individual tests with `-v` flag for verbose output
4. Check implementation files for code logic

---

**Status:** ✓ Test Suite Ready
**Coverage:** 230+ comprehensive tests
**Target:** 95%+ code coverage for handshake implementation
