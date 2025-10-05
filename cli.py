#!/usr/bin/env python3
"""
Command-line interface for price lookup.

Usage:
    python cli.py "FedEx 2Day, Zone 5, 3 lb"
    python cli.py "query" PriceAnnex.xlsx.pdf
    python cli.py "query" PriceAnnex.xlsx
"""

import sys
import argparse
from pathlib import Path
from price_lookup import get_price, get_price_details, PriceResponse


def resolve_document_path(doc_name: str) -> str:
    """
    Resolve document with verbose output for CLI users.

    Args:
        doc_name: Document identifier

    Returns:
        Resolved document path (with verbose conversion messages)
    """
    from price_lookup.document_resolver import resolve_document

    # Use verbose=True for CLI to show conversion progress
    return resolve_document(doc_name, auto_convert=True, verbose=True)


def format_result(result) -> str:
    """Format the result for display."""

    if isinstance(result, PriceResponse):
        output = f"💰 Price: {result.price}\n"
        if result.details:
            output += f"📋 Details: {result.details}\n"
        if result.reference:
            output += f"📄 Reference: {result.reference}\n"
        return output
    else:
        return f"❌ Error: {result}"


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Look up prices from any pricing document",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Using default document (from .env)
  python cli.py "FedEx 2Day, Zone 5, 3 lb"

  # Specifying document by PDF name (auto-resolves to processed .md)
  python cli.py "1000351" PriceAnnex.xlsx.pdf

  # Specifying document by base name
  python cli.py "FedEx 2Day, Zone 2, 148 lb" FedEx_Standard_List_Rates_2025

  # Specifying full path (advanced)
  python cli.py "query" data/processed/custom.md
        """
    )

    parser.add_argument(
        "query",
        help="Free-form query (e.g., 'FedEx 2Day, Zone 5, 3 lb' or '1000351')"
    )

    parser.add_argument(
        "document",
        nargs="?",
        help="Document identifier: PDF name (PriceAnnex.xlsx.pdf), base name (PriceAnnex.xlsx), or full path",
        default=None
    )

    parser.add_argument(
        "-m", "--model",
        help="AI model to use (default: google/gemini-2.5-pro)",
        default=None
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Output result as JSON"
    )

    args = parser.parse_args()

    # Resolve document path if provided
    document_path = None
    if args.document:
        document_path = resolve_document_path(args.document)

    # Get price
    print(f"🔍 Searching for: {args.query}")
    if document_path:
        print(f"📁 Document: {document_path}")
    print()

    try:
        # Use detailed version for CLI (shows all information)
        result = get_price_details(
            query=args.query,
            document_path=document_path,
            model=args.model
        )

        # Output result
        if args.json:
            print(result.model_dump_json(indent=2))
        else:
            print(format_result(result))

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
