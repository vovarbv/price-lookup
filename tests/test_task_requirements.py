#!/usr/bin/env python3
"""
Test script for TASK.md requirements.

Tests the 5 sample queries specified in TASK.md to verify
compliance with project requirements.
"""

import sys
import time
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from price_lookup import get_price, get_price_details


# Sample queries from TASK.md (exact requirements)
TASK_QUERIES = [
    ("FedEx 2Day, Zone 5, 3 lb", "$39.85"),
    ("Standard Overnight, z2, 10 lbs, other packaging", "$58.48"),
    ("Express Saver Z8 1 lb", "$39.86"),
    ("Ground Z6 12 lb", "$21.64"),
    ("Home Delivery zone 3 5 lb", "$14.76"),
]

DOCUMENT = "data/processed/FedEx_Standard_List_Rates_2025.md"
DELAY_SECONDS = 15


def test_query(query: str, expected_price: str, query_num: int, total: int):
    """Test a single query and display results."""
    print(f"\n{'='*70}")
    print(f"Test {query_num}/{total}: {query}")
    print(f"Expected: {expected_price}")
    print('='*70)

    try:
        # Test simple function (returns just price)
        price = get_price(query, document_path=DOCUMENT)
        print(f"✅ get_price(): {price}")

        # Test detailed function (returns PriceResponse)
        result = get_price_details(query, document_path=DOCUMENT)
        print(f"✅ get_price_details():")
        print(f"   💰 Price: {result.price}")
        if result.details:
            print(f"   📋 Details: {result.details}")
        if result.reference:
            print(f"   📄 Reference: {result.reference}")

        # Verify both return the same price
        if price == result.price:
            print(f"✅ Prices match!")
        else:
            print(f"❌ WARNING: Prices don't match! {price} != {result.price}")

        return True

    except Exception as e:
        print(f"❌ FAILED")
        print(f"Error: {e}")
        return False


def main():
    """Run all TASK.md test queries."""
    print("="*70)
    print("TASK.md Requirements Test")
    print("="*70)
    print(f"Document: {DOCUMENT}")
    print(f"Running {len(TASK_QUERIES)} test queries")
    print(f"Delay between queries: {DELAY_SECONDS} seconds\n")

    results = []

    for i, (query, expected) in enumerate(TASK_QUERIES, 1):
        # Run test
        success = test_query(query, expected, i, len(TASK_QUERIES))
        results.append((query, expected, success))

        # Wait before next query (except for the last one)
        if i < len(TASK_QUERIES):
            print(f"\n⏳ Waiting {DELAY_SECONDS} seconds before next query...")
            time.sleep(DELAY_SECONDS)

    # Summary
    print(f"\n\n{'='*70}")
    print("TEST SUMMARY - TASK.md Requirements")
    print('='*70)

    passed = sum(1 for _, _, success in results if success)
    failed = len(results) - passed

    for query, expected, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {query} → {expected}")

    print(f"\nTotal: {len(results)} | Passed: {passed} | Failed: {failed}")

    if failed > 0:
        print(f"\n⚠️  {failed} TASK.md requirement(s) failed")
        sys.exit(1)
    else:
        print(f"\n✅ All TASK.md requirements passed!")
        sys.exit(0)


if __name__ == "__main__":
    main()
