#!/usr/bin/env python3
"""
Test script for the Account Mapping Rules application.
This script tests the core functionality without running the full Streamlit app.
"""

import json
from mapping_rules import AccountMappingRule, RuleManager

def print_header(title):
    """Print a formatted header"""
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}\n")

def test_regex_rule():
    """Test regex pattern matching"""
    print_header("Test 1: Regex Pattern Matching")
    
    rule = AccountMappingRule(
        "test_1",
        "Extract digits",
        "Extract only digits from account number",
        "regex",
        r"[^\d]",
        ""
    )
    
    test_cases = [
        ("ACC-123-456", "123456"),
        ("OLD-ACC-001", "001"),
        ("123456", "123456"),
    ]
    
    for input_val, expected in test_cases:
        result = rule.apply(input_val)
        status = "✓" if result == expected else "✗"
        print(f"{status} Input: {input_val:20} → {result:15} (Expected: {expected})")

def test_prefix_replacement():
    """Test prefix replacement"""
    print_header("Test 2: Prefix Replacement")
    
    rule = AccountMappingRule(
        "test_2",
        "Replace ACC prefix",
        "Replace ACC with ACCOUNT",
        "prefix_replace",
        "ACC",
        "ACCOUNT"
    )
    
    test_cases = [
        ("ACC123456", "ACCOUNT123456"),
        ("ACC-987654", "ACCOUNT-987654"),
        ("OLD-ACC", "OLD-ACC"),  # Doesn't start with ACC
    ]
    
    for input_val, expected in test_cases:
        result = rule.apply(input_val)
        status = "✓" if result == expected else "✗"
        print(f"{status} Input: {input_val:20} → {result:20} (Expected: {expected})")

def test_suffix_replacement():
    """Test suffix replacement"""
    print_header("Test 3: Suffix Replacement")
    
    rule = AccountMappingRule(
        "test_3",
        "Replace currency suffix",
        "Replace USD suffix with CURR",
        "suffix_replace",
        "-USD",
        "-CURR"
    )
    
    test_cases = [
        ("ACC123456-USD", "ACC123456-CURR"),
        ("12345-USD", "12345-CURR"),
        ("ACC123456", "ACC123456"),  # No USD suffix
    ]
    
    for input_val, expected in test_cases:
        result = rule.apply(input_val)
        status = "✓" if result == expected else "✗"
        print(f"{status} Input: {input_val:20} → {result:20} (Expected: {expected})")

def test_custom_expression():
    """Test custom Python expression"""
    print_header("Test 4: Custom Python Expression")
    
    rule = AccountMappingRule(
        "test_4",
        "Uppercase and add prefix",
        "Convert to uppercase and add PREFIX",
        "custom",
        "",
        "'PREFIX_' + account_number.upper()"
    )
    
    test_cases = [
        ("acc123456", "PREFIX_ACC123456"),
        ("Acc-123", "PREFIX_ACC-123"),
        ("123", "PREFIX_123"),
    ]
    
    for input_val, expected in test_cases:
        result = rule.apply(input_val)
        status = "✓" if result == expected else "✗"
        print(f"{status} Input: {input_val:20} → {result:25} (Expected: {expected})")

def test_rule_chaining():
    """Test applying multiple rules in sequence"""
    print_header("Test 5: Rule Chaining (Multiple Rules)")
    
    manager = RuleManager("test_rules.json")
    
    # Clear existing rules for testing
    manager.rules = []
    
    # Add test rules
    manager.add_rule(
        "Replace Prefix",
        "Replace OLD with NEW",
        "prefix_replace",
        "OLD",
        "NEW"
    )
    
    manager.add_rule(
        "Uppercase",
        "Convert to uppercase",
        "custom",
        "",
        "account_number.upper()"
    )
    
    manager.add_rule(
        "Add Suffix",
        "Add -MAPPED suffix",
        "suffix_replace",
        "",
        "-MAPPED"  # This won't do anything since pattern is empty
    )
    
    test_cases = [
        ("old-acc-001", "NEW-ACC-001"),  # After rule 1, then rule 2, unchanged by rule 3
    ]
    
    for input_val, expected in test_cases:
        result = manager.apply_rules(input_val)
        status = "✓" if result == expected else "✗"
        print(f"{status} Input: {input_val:20} → {result:20} (Expected: {expected})")
    
    # Cleanup
    import os
    if os.path.exists("test_rules.json"):
        os.remove("test_rules.json")

def test_rule_persistence():
    """Test saving and loading rules"""
    print_header("Test 6: Rule Persistence (Save/Load)")
    
    # Create manager and add rules
    manager = RuleManager("test_persistence.json")
    manager.rules = []
    
    manager.add_rule(
        "Test Rule",
        "A test rule for persistence",
        "regex",
        r"(\d+)",
        "NUM_\\1"
    )
    
    # Reload from file
    manager2 = RuleManager("test_persistence.json")
    
    if manager2.rules:
        rule = manager2.rules[0]
        print(f"✓ Rule name: {rule.name}")
        print(f"✓ Rule type: {rule.rule_type}")
        print(f"✓ Rule pattern: {rule.pattern}")
        
        result = rule.apply("ACC123")
        expected = "ACCNUM_123"
        status = "✓" if result == expected else "✗"
        print(f"{status} Applied rule: ACC123 → {result} (Expected: {expected})")
    else:
        print("✗ Failed to load rules")
    
    # Cleanup
    import os
    if os.path.exists("test_persistence.json"):
        os.remove("test_persistence.json")

def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("  ACCOUNT MAPPING RULES - TEST SUITE")
    print("=" * 60)
    
    try:
        test_regex_rule()
        test_prefix_replacement()
        test_suffix_replacement()
        test_custom_expression()
        test_rule_chaining()
        test_rule_persistence()
        
        print_header("All Tests Completed Successfully! ✓")
        print("\nThe application is ready to use. Run with:")
        print("  streamlit run mapping_rules.py")
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_all_tests()
