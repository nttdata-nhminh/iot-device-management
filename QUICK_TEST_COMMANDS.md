# SCRUM-100 Handshake Tests - Quick Commands

## Run All Tests
```bash
cd c:\iot-device-management
python -m unittest discover -s . -p "test_*_handshake.py" -v
```

## Run By Module

### Core WebSocket Handshake (80+ tests)
```bash
python -m unittest test_ws_client_handshake -v
```

### Utilities & Configuration (30+ tests)
```bash
python -m unittest test_utilities_handshake -v
```

### Integration Tests (50+ tests)
```bash
python -m unittest test_integration_handshake -v
```

### Edge Cases (40+ tests)
```bash
python -m unittest test_edge_cases_handshake -v
```

### Regression Prevention (30+ tests)
```bash
python -m unittest test_regression_handshake -v
```

## Run Single Test Class
```bash
python -m unittest test_ws_client_handshake.TestHandshakeTiming -v
```

## Run Single Test
```bash
python -m unittest test_ws_client_handshake.TestHandshakeTiming.test_handshake_not_sent_before_connection -v
```

## Validate Test Syntax
```bash
python validate_tests.py
```

## Generate Coverage Report
```bash
pip install coverage
coverage run -m unittest discover -s . -p "test_*_handshake.py"
coverage report --include=ws_client.py,utilities.py
coverage html  # Opens htmlcov/index.html
```

## Using pytest (if installed)
```bash
pip install pytest
pytest test_*_handshake.py -v
pytest test_ws_client_handshake.py::TestHandshakeTiming -v
```

## Quick Test Count
```bash
python -c "
import glob
import ast

total = 0
for f in glob.glob('test_*_handshake.py'):
    with open(f) as fp:
        tree = ast.parse(fp.read())
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name.startswith('test_'):
                total += 1

print(f'Total tests: {total}')
"
```

## Documentation

- **TEST_SUMMARY.md** - Comprehensive test documentation
- **TESTING_GUIDE.md** - Quick reference & troubleshooting  
- **TESTING_RISK_ANALYSIS.md** - Risk assessment & recommendations
- **DELIVERY_SUMMARY.md** - What was delivered

---

**Total Test Coverage: 230+ tests**
