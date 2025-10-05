#!/usr/bin/env python3
"""
PDF to Markdown Converter using LlamaParse

This script processes PDF files from data/pdfs/ directory and outputs
Markdown files to data/processed/ directory using LlamaParse with
optimal settings for pricing tables and complex documents.

Usage:
    python scripts/convert_pdfs.py
    python scripts/convert_pdfs.py --file specific_file.pdf
"""

import os
import sys
import argparse
import logging
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from dotenv import load_dotenv

from llama_parse import LlamaParse

# Import shared functions from document_resolver
sys.path.insert(0, str(Path(__file__).parent.parent))
from price_lookup.document_resolver import calculate_file_hash, load_conversion_cache, save_conversion_cache

# EU region base URL constant
EU_BASE_URL = "https://api.cloud.eu.llamaindex.ai"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Directory constants
PDFS_DIR = Path("data/pdfs")
PROCESSED_DIR = Path("data/processed")
CACHE_FILE = PROCESSED_DIR / ".conversion_cache.json"

# Note: calculate_file_hash, load_conversion_cache, save_conversion_cache
# are now imported from price_lookup.document_resolver


def should_convert(pdf_path: Path, output_path: Path, cache: Dict, force: bool) -> bool:
    """
    Determine if PDF should be converted based on cache and file state.

    Args:
        pdf_path: Source PDF file
        output_path: Target markdown file
        cache: Conversion cache dict
        force: Force reconversion flag

    Returns:
        True if should convert, False to skip
    """
    if force:
        return True

    # Check if output file exists
    if not output_path.exists():
        return True

    # Check cache
    pdf_name = pdf_path.name
    if pdf_name not in cache:
        return True

    # Calculate current hash
    current_hash = calculate_file_hash(pdf_path)
    cached_hash = cache[pdf_name].get('sha256')

    # Compare hashes
    if current_hash != cached_hash:
        logger.info(f"  PDF content changed (hash mismatch)")
        return True

    logger.info(f"⊘ Skipping {pdf_path.name} (already processed, hash matches)")
    logger.info(f"  Last converted: {cache[pdf_name].get('converted_at', 'unknown')}")
    logger.info(f"  Use --force to reprocess")
    return False


def get_llamaparse_client() -> LlamaParse:
    """
    Initialize LlamaParse client with optimal settings for pricing documents.

    These parameters match the successful dashboard configuration:
    - adaptive_long_table: Handle tables that span multiple rows
    - outlined_table_extraction: Better table structure detection
    - high_res_ocr: Improved text recognition accuracy
    - output_tables_as_HTML: Preserve table structure in markdown
    - premium_mode=False: Cost-effective processing

    Returns:
        Configured LlamaParse instance
    """
    api_key = os.getenv("LLAMA_CLOUD_API_KEY")
    if not api_key:
        raise ValueError(
            "LLAMA_CLOUD_API_KEY is not set. "
            "Please add it to your .env file. "
            "Get your API key from https://cloud.llamaindex.ai"
        )

    parser = LlamaParse(
        api_key=api_key,
        base_url=EU_BASE_URL,  # EU region (matches dashboard region)
        result_type="markdown",  # Output format
        verbose=True,
        language="en",

        # Parsing mode (CRITICAL - determines parsing strategy)
        parse_mode="parse_page_with_llm",  # Use LLM for better quality

        # Table extraction settings (critical for pricing documents)
        adaptive_long_table=True,  # Handle multi-row tables
        outlined_table_extraction=True,  # Better table structure
        compact_markdown_table=False,  # Use HTML tables, not compact markdown

        # Spreadsheet-specific settings (for Excel-origin PDFs like PriceAnnex.xlsx.pdf)
        spreadsheet_extract_sub_tables=True,  # Extract nested tables from spreadsheets

        # OCR settings
        high_res_ocr=True,  # Improved text recognition
        disable_ocr=False,  # Enable OCR for scanned PDFs

        # Output format
        output_tables_as_HTML=True,  # Preserve table structure as HTML in markdown

        # Performance/cost settings
        premium_mode=False,  # Cost-effective mode
        fast_mode=False,  # More accurate parsing (slower)

        # Page settings with page number tracking
        page_separator="\n\n---PAGE_BREAK---\n\n",  # Clear page boundaries
        page_prefix="[PAGE {pageNumber}]\n",  # Mark start of each page with number
        page_suffix="\n[/PAGE {pageNumber}]",  # Mark end of each page with number

        # Formatting instructions (using new parameter names)
        parsing_instruction=""  # No custom instructions
    )

    return parser


def convert_pdf_to_markdown(pdf_path: Path, parser: LlamaParse) -> str:
    """
    Convert a single PDF file to Markdown using LlamaParse.

    Args:
        pdf_path: Path to the PDF file
        parser: Configured LlamaParse instance

    Returns:
        Markdown content as string
    """
    logger.info(f"Processing: {pdf_path.name}")

    try:
        # Parse the PDF
        documents = parser.load_data(str(pdf_path))

        # Validate parsing result
        if not documents or len(documents) == 0:
            raise ValueError("LlamaParse returned empty document list - parsing failed")

        # Combine all pages
        markdown_content = "\n\n".join([doc.text for doc in documents])

        # Validate content
        if not markdown_content or len(markdown_content.strip()) == 0:
            raise ValueError(f"Conversion produced empty content (Pages: {len(documents)})")

        if len(markdown_content) < 100:  # Suspiciously short for a pricing document
            logger.warning(f"⚠ Conversion produced very short output: {len(markdown_content)} characters")

        logger.info(f"✓ Successfully parsed {pdf_path.name}")
        logger.info(f"  Pages: {len(documents)}")
        logger.info(f"  Characters: {len(markdown_content):,}")

        return markdown_content

    except Exception as e:
        logger.error(f"✗ Failed to parse {pdf_path.name}: {e}")
        raise


def save_markdown(content: str, output_path: Path):
    """Save markdown content to file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding='utf-8')
    logger.info(f"✓ Saved to: {output_path}")


def get_pdf_files(pdfs_dir: Path, specific_file: str = None) -> List[Path]:
    """
    Get list of PDF files to process.

    Args:
        pdfs_dir: Directory containing PDFs
        specific_file: Optional specific filename to process

    Returns:
        List of PDF file paths
    """
    if specific_file:
        pdf_path = pdfs_dir / specific_file
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        return [pdf_path]

    # Get all PDF files
    pdf_files = list(pdfs_dir.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in {pdfs_dir}. "
            f"Please add PDF files to the directory."
        )

    return sorted(pdf_files)


def main():
    """Main conversion process."""
    parser_args = argparse.ArgumentParser(
        description="Convert PDF pricing documents to Markdown using LlamaParse",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert all PDFs in data/pdfs/
  python scripts/convert_pdfs.py

  # Convert a specific PDF
  python scripts/convert_pdfs.py --file FedEx_Standard_List_Rates_2025.pdf

  # Show debug information
  python scripts/convert_pdfs.py --debug
        """
    )

    parser_args.add_argument(
        '--file',
        type=str,
        help='Specific PDF file to convert (default: all files in data/pdfs/)'
    )

    parser_args.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug logging'
    )

    parser_args.add_argument(
        '--force',
        action='store_true',
        help='Force reprocess even if markdown file exists'
    )

    args = parser_args.parse_args()

    # Set logging level
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)

    logger.info("=" * 60)
    logger.info("PDF to Markdown Converter (LlamaParse)")
    logger.info("=" * 60)

    try:
        # Initialize LlamaParse client
        logger.info("Initializing LlamaParse client...")
        try:
            parser = get_llamaparse_client()
        except ValueError as e:
            logger.error(f"Configuration error: {e}")
            sys.exit(1)
        logger.info("✓ LlamaParse client ready")

        # Load conversion cache
        cache = load_conversion_cache()

        # Get PDF files to process
        pdf_files = get_pdf_files(PDFS_DIR, args.file)
        logger.info(f"\nFound {len(pdf_files)} PDF file(s) to process")

        # Process each PDF
        success_count = 0
        error_count = 0
        skipped_count = 0

        for pdf_path in pdf_files:
            # Determine output path
            output_filename = pdf_path.stem + ".md"
            output_path = PROCESSED_DIR / output_filename

            # Check if should convert (using hash-based cache)
            if not should_convert(pdf_path, output_path, cache, args.force):
                skipped_count += 1
                continue

            try:
                logger.info(f"\n{'─' * 60}")

                # Calculate hash before conversion
                pdf_hash = calculate_file_hash(pdf_path)

                # Convert PDF to Markdown (will raise exception if fails)
                markdown_content = convert_pdf_to_markdown(pdf_path, parser)

                # Save to file
                save_markdown(markdown_content, output_path)

                # Verify saved file is valid
                if not output_path.exists():
                    raise IOError(f"Output file was not created: {output_path}")

                file_size = output_path.stat().st_size
                if file_size == 0:
                    raise ValueError("Output file is empty (0 bytes)")

                # Only cache successful, validated conversions
                cache[pdf_path.name] = {
                    'sha256': pdf_hash,
                    'converted_at': datetime.now().isoformat(),
                    'output_file': output_filename,
                    'characters': len(markdown_content),
                    'file_size_bytes': file_size
                }
                save_conversion_cache(cache)
                logger.info(f"✓ Cached conversion metadata")

                success_count += 1

            except Exception as e:
                logger.error(f"✗ Conversion failed for {pdf_path.name}: {e}")
                error_count += 1

                # Clean up potentially corrupt output file
                if output_path.exists():
                    try:
                        output_path.unlink()
                        logger.info(f"  Cleaned up failed output file")
                    except Exception:
                        pass

                continue

        # Summary
        logger.info(f"\n{'=' * 60}")
        logger.info("Conversion Summary:")
        logger.info(f"  ✓ Successful: {success_count}")
        logger.info(f"  ⊘ Skipped: {skipped_count}")
        logger.info(f"  ✗ Failed: {error_count}")
        logger.info(f"  Total: {len(pdf_files)}")
        logger.info("=" * 60)

        sys.exit(0 if error_count == 0 else 1)

    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
