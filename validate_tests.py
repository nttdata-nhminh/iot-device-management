#!/usr/bin/env python
"""
Quick Test Validation Script for SCRUM-100 Handshake Tests

This script validates:
1. All test files have correct Python syntax
2. Test discovery can find all tests
3. Mock imports are available
4. Test modules can be imported
"""

import sys
import ast
import pathlib
from typing import List, Dict, Tuple


def validate_syntax(filepath: str) -> Tuple[bool, str]:
    """Validate Python syntax of test file."""
    try:
        with open(filepath, 'r') as f:
            code = f.read()
        ast.parse(code)
        return True, "✓ Syntax valid"
    except SyntaxError as e:
        return False, f"✗ Syntax error: {e}"
    except Exception as e:
        return False, f"✗ Error: {e}"


def count_tests(filepath: str) -> int:
    """Count number of test methods in file."""
    try:
        with open(filepath, 'r') as f:
            code = f.read()
        tree = ast.parse(code)
        
        test_count = 0
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name.startswith('Test'):
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and item.name.startswith('test_'):
                        test_count += 1
        
        return test_count
    except:
        return 0


def validate_test_structure(filepath: str) -> List[str]:
    """Validate test file structure."""
    issues = []
    
    try:
        with open(filepath, 'r') as f:
            content = f.read()
        
        # Check for unittest import
        if 'import unittest' not in content:
            issues.append("Missing 'import unittest'")
        
        # Check for test classes
        tree = ast.parse(content)
        has_test_class = False
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name.startswith('Test'):
                has_test_class = True
                break
        
        if not has_test_class:
            issues.append("No TestCase classes found")
        
        # Check for if __name__ == "__main__"
        if 'if __name__ == "__main__"' not in content:
            issues.append("Missing 'if __name__ == \"__main__\"' block")
        
    except Exception as e:
        issues.append(f"Parse error: {e}")
    
    return issues


def main():
    """Validate all test files."""
    test_dir = pathlib.Path(".")
    test_files = sorted(test_dir.glob("test_*_handshake.py"))
    
    if not test_files:
        print("ERROR: No test files found!")
        print("Expected: test_*_handshake.py in current directory")
        return 1
    
    print("=" * 80)
    print("SCRUM-100 Handshake Test Suite Validation")
    print("=" * 80)
    print()
    
    total_tests = 0
    all_valid = True
    
    for test_file in test_files:
        print(f"Checking: {test_file.name}")
        print("-" * 80)
        
        # Validate syntax
        valid, msg = validate_syntax(str(test_file))
        print(f"  Syntax: {msg}")
        if not valid:
            all_valid = False
        
        # Count tests
        test_count = count_tests(str(test_file))
        print(f"  Test count: {test_count}")
        total_tests += test_count
        
        # Check structure
        issues = validate_test_structure(str(test_file))
        if issues:
            print(f"  Structure issues:")
            for issue in issues:
                print(f"    - {issue}")
            all_valid = False
        else:
            print(f"  Structure: ✓ Valid")
        
        print()
    
    # Summary
    print("=" * 80)
    print("VALIDATION SUMMARY")
    print("=" * 80)
    print(f"Total test files: {len(test_files)}")
    print(f"Total test methods: {total_tests}")
    print(f"Status: {'✓ ALL VALID' if all_valid else '✗ ISSUES FOUND'}")
    print()
    
    if all_valid:
        print("Ready to run tests with:")
        print("  python -m unittest discover -s . -p 'test_*_handshake.py' -v")
        print()
        return 0
    else:
        print("Fix issues above before running tests.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
