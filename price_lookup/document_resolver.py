"""
Document resolution and auto-conversion utilities.

This module provides smart document resolution that:
- Resolves PDF names to processed Markdown files
- Checks conversion cache to avoid redundant conversions
- Auto-converts PDFs when needed
"""

import os
import sys
import json
import hashlib
import subprocess
from pathlib import Path
from typing import Dict, Optional, Tuple


# Directory constants
PDFS_DIR = Path("data/pdfs")
PROCESSED_DIR = Path("data/processed")
CACHE_FILE = PROCESSED_DIR / ".conversion_cache.json"


def calculate_file_hash(file_path: Path) -> str:
    """
    Calculate SHA256 hash of a file.

    Args:
        file_path: Path to file

    Returns:
        Hex string of SHA256 hash
    """
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        # Read in 64kb chunks for efficiency
        for byte_block in iter(lambda: f.read(65536), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def load_conversion_cache() -> Dict:
    """
    Load conversion cache from JSON file.

    Returns:
        Dictionary with PDF names as keys and conversion metadata as values
    """
    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}
    return {}


def save_conversion_cache(cache: Dict):
    """
    Save conversion cache to JSON file.

    Args:
        cache: Dictionary with conversion metadata
    """
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE_FILE, 'w') as f:
        json.dump(cache, f, indent=2)


def should_convert(pdf_path: Path, md_path: Path, cache: Dict) -> Tuple[bool, str]:
    """
    Determine if PDF should be converted based on cache and file state.

    Args:
        pdf_path: Source PDF file
        md_path: Target markdown file
        cache: Conversion cache dict

    Returns:
        Tuple of (should_convert: bool, reason: str)
    """
    # If MD doesn't exist, must convert
    if not md_path.exists():
        return True, "MD file doesn't exist"

    # Check cache
    pdf_name = pdf_path.name
    if pdf_name not in cache:
        return True, "No cache entry found"

    # Calculate current hash
    current_hash = calculate_file_hash(pdf_path)
    cached_hash = cache[pdf_name].get('sha256')

    # Compare hashes
    if current_hash != cached_hash:
        return True, f"PDF changed (hash mismatch)"

    # Cache hit - no conversion needed
    return False, f"Cache hit - MD up-to-date"


def resolve_document(doc_identifier: str, auto_convert: bool = True, verbose: bool = True) -> str:
    """
    Resolve document identifier to processed Markdown file path.
    Auto-converts PDF if needed and auto_convert=True.

    This is the main entry point for smart document resolution.

    Args:
        doc_identifier: Document identifier - can be:
            - PDF name: "PriceAnnex.xlsx.pdf"
            - Base name: "PriceAnnex.xlsx"
            - Full path: "data/processed/file.md"
        auto_convert: If True, automatically convert PDF when needed
        verbose: If True, print conversion progress messages (for CLI)

    Returns:
        Path to processed Markdown file

    Raises:
        FileNotFoundError: If document cannot be found or converted
        RuntimeError: If conversion fails

    Examples:
        >>> resolve_document("PriceAnnex.xlsx.pdf")
        "data/processed/PriceAnnex.xlsx.md"

        >>> resolve_document("FedEx_Standard_List_Rates_2025")
        "data/processed/FedEx_Standard_List_Rates_2025.md"
    """
    # If contains path separator, assume it's a full path
    if "/" in doc_identifier or "\\" in doc_identifier:
        path = Path(doc_identifier)
        if not path.exists():
            raise FileNotFoundError(f"Document not found: {doc_identifier}")
        return str(path)

    # Determine MD and PDF paths based on identifier
    if doc_identifier.endswith(".pdf"):
        # PDF name provided
        pdf_name = doc_identifier
        base_name = doc_identifier[:-4]  # Remove .pdf
        md_path = PROCESSED_DIR / f"{base_name}.md"
        pdf_path = PDFS_DIR / pdf_name
    elif doc_identifier.endswith(".md"):
        # MD name provided
        md_path = PROCESSED_DIR / doc_identifier
        pdf_path = None  # Don't look for PDF
    else:
        # Base name or other extension
        md_path = PROCESSED_DIR / f"{doc_identifier}.md"
        pdf_path = PDFS_DIR / f"{doc_identifier}.pdf"

    # Check if MD exists
    if md_path.exists():
        # MD exists - check if it's up-to-date with PDF
        if pdf_path and pdf_path.exists() and auto_convert:
            cache = load_conversion_cache()
            needs_convert, reason = should_convert(pdf_path, md_path, cache)

            if needs_convert:
                if verbose:
                    print(f"⚠️  MD exists but outdated: {reason}")
                    print(f"🔄 Re-converting PDF to Markdown...")
                _run_conversion(pdf_path.name)
                if verbose:
                    print(f"✅ Conversion complete")

        return str(md_path)

    # MD doesn't exist - try to convert from PDF
    if not auto_convert:
        raise FileNotFoundError(
            f"Processed MD not found: {md_path}\n"
            f"Set auto_convert=True to enable automatic conversion."
        )

    if pdf_path and pdf_path.exists():
        if verbose:
            print(f"⚠️  Processed file not found: {md_path}")
            print(f"📄 Found source PDF: {pdf_path}")
            print(f"🔄 Converting PDF to Markdown...")

        _run_conversion(pdf_path.name)

        if not md_path.exists():
            raise RuntimeError(
                f"Conversion completed but MD file not created: {md_path}"
            )

        if verbose:
            print(f"✅ Conversion complete: {md_path}")
        return str(md_path)

    # Neither MD nor PDF exists
    if pdf_path:
        raise FileNotFoundError(
            f"Document not found:\n"
            f"  - Processed MD: {md_path} (not found)\n"
            f"  - Source PDF: {pdf_path} (not found)\n"
            f"Please add {pdf_path.name} to {PDFS_DIR}/ directory and run conversion."
        )
    else:
        raise FileNotFoundError(f"Document not found: {md_path}")


def _run_conversion(pdf_name: str):
    """
    Run PDF conversion script.

    Args:
        pdf_name: Name of PDF file to convert

    Raises:
        RuntimeError: If conversion fails
        subprocess.TimeoutExpired: If conversion takes too long
    """
    try:
        result = subprocess.run(
            [sys.executable, "scripts/convert_pdfs.py", "--file", pdf_name],
            capture_output=True,
            text=True,
            timeout=60,  # 60 second timeout
            cwd=Path.cwd()  # Ensure we're in project root
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"PDF conversion failed:\n"
                f"STDOUT: {result.stdout}\n"
                f"STDERR: {result.stderr}"
            )
    except subprocess.TimeoutExpired:
        raise RuntimeError(
            f"PDF conversion timed out after 60 seconds.\n"
            f"This usually indicates a configuration issue (e.g., missing LLAMA_CLOUD_API_KEY).\n"
            f"Try running: python scripts/convert_pdfs.py --file {pdf_name}"
        )
