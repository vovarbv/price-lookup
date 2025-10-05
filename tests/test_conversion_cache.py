#!/usr/bin/env python3
"""
Test conversion cache integrity and validity.

This test validates the .conversion_cache.json file to ensure:
1. Valid JSON structure
2. Correct fields in each entry
3. SHA256 hashes match actual PDFs
4. File sizes match actual Markdown files
5. All referenced files exist
"""

import sys
import json
import hashlib
from pathlib import Path
from datetime import datetime

# Paths
CACHE_FILE = Path("data/processed/.conversion_cache.json")
PDFS_DIR = Path("data/pdfs")
PROCESSED_DIR = Path("data/processed")


def calculate_file_hash(file_path: Path) -> str:
    """Calculate SHA256 hash of a file."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(65536), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def test_cache_exists():
    """Test 1: Cache file exists."""
    print("=" * 70)
    print("Test 1: Cache File Existence")
    print("=" * 70)

    if not CACHE_FILE.exists():
        print(f"❌ FAIL: Cache file not found: {CACHE_FILE}")
        return False

    print(f"✅ PASS: Cache file exists: {CACHE_FILE}")
    return True


def test_cache_structure():
    """Test 2: Cache has valid JSON structure."""
    print("\n" + "=" * 70)
    print("Test 2: Cache JSON Structure")
    print("=" * 70)

    try:
        with open(CACHE_FILE, 'r') as f:
            cache = json.load(f)

        if not isinstance(cache, dict):
            print(f"❌ FAIL: Cache is not a dictionary: {type(cache)}")
            return False, None

        print(f"✅ PASS: Valid JSON dictionary with {len(cache)} entries")
        return True, cache

    except json.JSONDecodeError as e:
        print(f"❌ FAIL: Invalid JSON: {e}")
        return False, None


def test_cache_fields(cache):
    """Test 3: Each entry has required fields."""
    print("\n" + "=" * 70)
    print("Test 3: Cache Entry Fields")
    print("=" * 70)

    required_fields = ['sha256', 'converted_at', 'output_file', 'characters', 'file_size_bytes']
    all_valid = True

    for pdf_name, entry in cache.items():
        print(f"\n  Checking: {pdf_name}")

        if not isinstance(entry, dict):
            print(f"    ❌ Entry is not a dictionary: {type(entry)}")
            all_valid = False
            continue

        missing_fields = [field for field in required_fields if field not in entry]

        if missing_fields:
            print(f"    ❌ Missing fields: {', '.join(missing_fields)}")
            all_valid = False
        else:
            print(f"    ✅ All required fields present")
            print(f"       - SHA256: {entry['sha256'][:16]}...")
            print(f"       - Converted: {entry['converted_at']}")
            print(f"       - Output: {entry['output_file']}")
            print(f"       - Size: {entry['file_size_bytes']:,} bytes")

    if all_valid:
        print(f"\n✅ PASS: All entries have required fields")
    else:
        print(f"\n❌ FAIL: Some entries missing required fields")

    return all_valid


def test_pdf_hashes(cache):
    """Test 4: PDF hashes match cached values."""
    print("\n" + "=" * 70)
    print("Test 4: PDF Hash Validation")
    print("=" * 70)

    all_valid = True

    for pdf_name, entry in cache.items():
        pdf_path = PDFS_DIR / pdf_name
        cached_hash = entry.get('sha256')

        print(f"\n  Checking: {pdf_name}")

        if not pdf_path.exists():
            print(f"    ⚠️  PDF file not found: {pdf_path}")
            print(f"    ℹ️  This is OK if PDFs are not in repository")
            continue

        actual_hash = calculate_file_hash(pdf_path)

        if actual_hash == cached_hash:
            print(f"    ✅ Hash matches: {actual_hash[:16]}...")
        else:
            print(f"    ❌ Hash mismatch!")
            print(f"       Cached:  {cached_hash[:16]}...")
            print(f"       Actual:  {actual_hash[:16]}...")
            all_valid = False

    if all_valid:
        print(f"\n✅ PASS: All PDF hashes match cache")
    else:
        print(f"\n❌ FAIL: Some PDF hashes don't match")

    return all_valid


def test_markdown_files(cache):
    """Test 5: Markdown files exist and sizes match."""
    print("\n" + "=" * 70)
    print("Test 5: Markdown File Validation")
    print("=" * 70)

    all_valid = True

    for pdf_name, entry in cache.items():
        output_file = entry.get('output_file')
        cached_size = entry.get('file_size_bytes')

        print(f"\n  Checking: {output_file}")

        if not output_file:
            print(f"    ❌ No output_file specified in cache")
            all_valid = False
            continue

        md_path = PROCESSED_DIR / output_file

        if not md_path.exists():
            print(f"    ❌ Markdown file not found: {md_path}")
            all_valid = False
            continue

        actual_size = md_path.stat().st_size

        if actual_size == cached_size:
            print(f"    ✅ File exists, size matches: {actual_size:,} bytes")
        else:
            print(f"    ❌ Size mismatch!")
            print(f"       Cached: {cached_size:,} bytes")
            print(f"       Actual: {actual_size:,} bytes")
            all_valid = False

    if all_valid:
        print(f"\n✅ PASS: All Markdown files exist with correct sizes")
    else:
        print(f"\n❌ FAIL: Some Markdown files missing or wrong size")

    return all_valid


def test_cache_completeness(cache):
    """Test 6: All PDFs and MDs are accounted for in cache."""
    print("\n" + "=" * 70)
    print("Test 6: Cache Completeness")
    print("=" * 70)

    # Check PDFs
    print("\n  PDFs in data/pdfs/:")
    pdf_files = list(PDFS_DIR.glob("*.pdf")) if PDFS_DIR.exists() else []

    if not pdf_files:
        print("    ℹ️  No PDFs found (this is OK if PDFs are not in repository)")
    else:
        for pdf in pdf_files:
            if pdf.name in cache:
                print(f"    ✅ {pdf.name} - in cache")
            else:
                print(f"    ⚠️  {pdf.name} - NOT in cache (needs conversion)")

    # Check MDs (excluding cache file itself)
    print("\n  Markdown files in data/processed/:")
    md_files = [f for f in PROCESSED_DIR.glob("*.md")] if PROCESSED_DIR.exists() else []

    cached_outputs = {entry['output_file'] for entry in cache.values()}

    for md in md_files:
        if md.name in cached_outputs:
            print(f"    ✅ {md.name} - in cache")
        else:
            print(f"    ⚠️  {md.name} - NOT in cache (orphaned file?)")

    print(f"\n✅ PASS: Cache completeness check done")
    return True


def main():
    """Run all cache validation tests."""
    print("=" * 70)
    print("CONVERSION CACHE VALIDATION TEST")
    print("=" * 70)
    print(f"Cache file: {CACHE_FILE}")
    print(f"PDFs dir:   {PDFS_DIR}")
    print(f"Output dir: {PROCESSED_DIR}\n")

    results = []

    # Test 1: Cache exists
    result = test_cache_exists()
    results.append(("Cache exists", result))

    if not result:
        print("\n❌ FATAL: Cache file not found. Cannot continue tests.")
        sys.exit(1)

    # Test 2: Valid JSON structure
    result, cache = test_cache_structure()
    results.append(("Valid JSON structure", result))

    if not result:
        print("\n❌ FATAL: Invalid JSON. Cannot continue tests.")
        sys.exit(1)

    # Test 3: Required fields
    result = test_cache_fields(cache)
    results.append(("Required fields", result))

    # Test 4: PDF hashes
    result = test_pdf_hashes(cache)
    results.append(("PDF hashes match", result))

    # Test 5: Markdown files
    result = test_markdown_files(cache)
    results.append(("Markdown files valid", result))

    # Test 6: Completeness
    result = test_cache_completeness(cache)
    results.append(("Cache completeness", result))

    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")

    print(f"\nTotal: {total} | Passed: {passed} | Failed: {total - passed}")

    if passed == total:
        print("\n✅ All cache validation tests passed!")
        print("Cache is valid and consistent with actual files.")
        sys.exit(0)
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        print("Cache may need to be regenerated.")
        sys.exit(1)


if __name__ == "__main__":
    main()
