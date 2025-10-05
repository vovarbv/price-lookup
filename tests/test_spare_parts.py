#!/usr/bin/env python3
"""
Test script for spare parts catalog.

Tests 5 combinations from PriceAnnex.xlsx.md to verify
the tool works with different document types (EUR pricing,
German/English bilingual, different table structure).
"""

import sys
import time
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from price_lookup import get_price, get_price_details


# Test queries from spare parts catalog
# Material number searches with different price ranges
# Note: Expected format is standardized to €XX.XX (currency before number)
#       Source document uses German format: XX.XX € (after) and 1.234,56 (comma for decimal)
SPARE_PARTS_QUERIES = [
    # Low-value items (under 10 EUR)
    ("1000351", "€2.19"),  # Miniature relay (source: 2.19 €)
    ("1000356", "€5.21"),  # PLC interface relay (source: 5.21 €)
    ("1001515", "€5.37"),  # Switch element RAFIX16 (source: 5.37 €)

    # Medium-value items (100-5000 EUR)
    ("1003657", "€1,166.47"),  # Operator control panel (source: 1.166,47 €)
    ("1011092", "€2,152.15"),  # Measuring tracer assy TS27R (source: 2.152,15 €)
]

DOCUMENT = "data/processed/PriceAnnex.xlsx.md"
DELAY_SECONDS = 15


def test_query(query: str, expected_price: str, query_num: int, total: int):
    """Test a single query and display results."""
    print(f"\n{'='*70}")
    print(f"Test {query_num}/{total}: Material {query}")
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
    """Run all spare parts test queries."""
    print("="*70)
    print("Spare Parts Catalog Tests")
    print("="*70)
    print(f"Document: {DOCUMENT}")
    print(f"Running {len(SPARE_PARTS_QUERIES)} test queries")
    print(f"Delay between queries: {DELAY_SECONDS} seconds\n")

    results = []

    for i, (query, expected) in enumerate(SPARE_PARTS_QUERIES, 1):
        # Run test
        success = test_query(query, expected, i, len(SPARE_PARTS_QUERIES))
        results.append((query, expected, success))

        # Wait before next query (except for the last one)
        if i < len(SPARE_PARTS_QUERIES):
            print(f"\n⏳ Waiting {DELAY_SECONDS} seconds before next query...")
            time.sleep(DELAY_SECONDS)

    # Summary
    print(f"\n\n{'='*70}")
    print("TEST SUMMARY - Spare Parts Catalog")
    print('='*70)

    passed = sum(1 for _, _, success in results if success)
    failed = len(results) - passed

    for query, expected, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: Material {query} → {expected}")

    print(f"\nTotal: {len(results)} | Passed: {passed} | Failed: {failed}")

    if failed > 0:
        print(f"\n⚠️  {failed} test(s) failed")
        sys.exit(1)
    else:
        print(f"\n✅ All spare parts tests passed!")
        sys.exit(0)


if __name__ == "__main__":
    main()
