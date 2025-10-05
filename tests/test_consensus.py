#!/usr/bin/env python3
"""
Test script for consensus validation feature.

This demonstrates the consensus validation mechanism that:
1. Makes 2 API calls initially
2. If results match → returns immediately (optimistic case)
3. If different → continues up to 5 calls total
4. Returns when 2+ results match (majority consensus)
5. Raises error if no consensus after 5 attempts
"""

import os
import sys
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from price_lookup import get_price_details, ConsensusValidationError


def test_consensus_disabled():
    """Test with consensus validation disabled (default behavior)."""
    print("=" * 60)
    print("TEST 1: Consensus Validation DISABLED")
    print("=" * 60)

    # Ensure consensus is disabled
    os.environ['ENABLE_CONSENSUS_VALIDATION'] = 'false'

    try:
        result = get_price_details(
            query="FedEx 2Day, Zone 5, 3 lb",
            document_path="data/processed/FedEx_Standard_List_Rates_2025.md"
        )
        print(f"✓ Price: {result.price}")
        print(f"  Details: {result.details}")
        print(f"  Reference: {result.reference}")
        print(f"  [Made 1 API call]")
    except Exception as e:
        print(f"✗ Error: {e}")

    print()


def test_consensus_enabled():
    """Test with consensus validation enabled."""
    print("=" * 60)
    print("TEST 2: Consensus Validation ENABLED")
    print("=" * 60)
    print("This will make 2-5 API calls with 2-second delays...")
    print()

    # Enable consensus validation
    os.environ['ENABLE_CONSENSUS_VALIDATION'] = 'true'
    os.environ['CONSENSUS_MAX_ATTEMPTS'] = '5'
    os.environ['CONSENSUS_DELAY_SECONDS'] = '2'

    try:
        import time
        start = time.time()

        result = get_price_details(
            query="FedEx 2Day, Zone 5, 3 lb",
            document_path="data/processed/FedEx_Standard_List_Rates_2025.md"
        )

        elapsed = time.time() - start

        print(f"✓ Consensus reached!")
        print(f"  Price: {result.price}")
        print(f"  Details: {result.details}")
        print(f"  Reference: {result.reference}")
        print(f"  Time elapsed: {elapsed:.1f}s")

        # Estimate number of calls based on time
        # Each call ~1-3s + delays of 2s between calls
        # 2 calls: ~2-6s + 2s delay = 4-8s
        # 3 calls: ~3-9s + 4s delay = 7-13s
        if elapsed < 8:
            print(f"  [Likely 2 calls - optimistic case!]")
        elif elapsed < 14:
            print(f"  [Likely 3 calls - needed tiebreaker]")
        else:
            print(f"  [Likely 4+ calls]")

    except ConsensusValidationError as e:
        print(f"✗ Consensus failed: {e}")
        print(f"  All results: {[r[1].price for r in e.results]}")
    except Exception as e:
        print(f"✗ Error: {e}")

    print()


def test_consensus_fast():
    """Test with consensus validation but faster delays (for demo)."""
    print("=" * 60)
    print("TEST 3: Consensus Validation with SHORT delays (demo)")
    print("=" * 60)
    print("Using 1-second delays for faster testing...")
    print()

    # Enable consensus with shorter delay
    os.environ['ENABLE_CONSENSUS_VALIDATION'] = 'true'
    os.environ['CONSENSUS_MAX_ATTEMPTS'] = '3'
    os.environ['CONSENSUS_DELAY_SECONDS'] = '1'

    try:
        import time
        start = time.time()

        result = get_price_details(
            query="Standard Overnight, Zone 2, 10 lb",
            document_path="data/processed/FedEx_Standard_List_Rates_2025.md"
        )

        elapsed = time.time() - start

        print(f"✓ Consensus reached!")
        print(f"  Price: {result.price}")
        print(f"  Time elapsed: {elapsed:.1f}s")

    except ConsensusValidationError as e:
        print(f"✗ Consensus failed after {len(e.results)} attempts")
        print(f"  Different prices found:")
        for norm_price, response in e.results:
            print(f"    - {response.price}")
    except Exception as e:
        print(f"✗ Error: {e}")

    print()


if __name__ == '__main__':
    load_dotenv()

    # Check for API key
    if not os.getenv('OPENROUTER_API_KEY'):
        print("Error: OPENROUTER_API_KEY not found in .env")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("CONSENSUS VALIDATION TEST SUITE")
    print("=" * 60)
    print()

    # Run tests
    test_consensus_disabled()

    # Ask user if they want to run consensus tests (they cost more API credits)
    response = input("Run consensus validation tests? This will make multiple API calls (y/N): ")

    if response.lower() == 'y':
        test_consensus_enabled()
        test_consensus_fast()

        print("=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print("✓ Consensus validation is implemented!")
        print()
        print("To enable in production:")
        print("  1. Set ENABLE_CONSENSUS_VALIDATION=true in .env")
        print("  2. Optionally adjust CONSENSUS_MAX_ATTEMPTS (default: 5)")
        print("  3. Optionally adjust CONSENSUS_DELAY_SECONDS (default: 2)")
        print()
    else:
        print("Skipped consensus tests. Test complete!")
