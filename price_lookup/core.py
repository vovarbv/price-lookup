"""
Core price search functionality using AI-based document analysis.

This module provides the PriceSearcher class and helper functions for extracting
prices from any pricing document using OpenRouter's AI models.
"""

import os
import json
import time
import re
from pathlib import Path
from typing import Optional, List, Tuple, Dict
from collections import Counter
from openai import OpenAI
from dotenv import load_dotenv

from .models import PriceResponse
from .document_resolver import resolve_document


def normalize_price(price: str) -> str:
    """
    Normalize price string for comparison.

    Extracts numeric value and currency symbol, standardizes format.
    Examples: "$45.99" -> "45.99_USD", "€45.99" -> "45.99_EUR"

    Args:
        price: Price string (e.g., "$45.99", "€1,234.56")

    Returns:
        Normalized price string for comparison
    """
    if not price:
        return "NO_PRICE"

    # Extract currency symbol
    currency_map = {
        '$': 'USD',
        '€': 'EUR',
        '£': 'GBP',
        '¥': 'JPY',
        '₹': 'INR'
    }

    currency = 'UNKNOWN'
    for symbol, code in currency_map.items():
        if symbol in price:
            currency = code
            break

    # Extract numeric value (remove currency symbols, spaces)
    # Keep digits, commas, periods
    numeric = re.sub(r'[^\d,.]', '', price)

    # Remove thousands separators (commas)
    numeric = numeric.replace(',', '')

    # Convert to float and back to ensure consistent decimal format
    try:
        value = float(numeric)
        # Use 2 decimal places for comparison
        return f"{value:.2f}_{currency}"
    except ValueError:
        return f"{price}_ERROR"


def find_consensus(results: List[Tuple[str, PriceResponse]]) -> Optional[PriceResponse]:
    """
    Find consensus (majority) result from multiple API calls.

    Args:
        results: List of (normalized_price, PriceResponse) tuples

    Returns:
        PriceResponse with majority price, or None if no consensus
    """
    if len(results) < 2:
        return None

    # Count occurrences of each normalized price
    price_to_responses: Dict[str, List[PriceResponse]] = {}
    for norm_price, response in results:
        if norm_price not in price_to_responses:
            price_to_responses[norm_price] = []
        price_to_responses[norm_price].append(response)

    # Find if any price appears at least twice (majority)
    for norm_price, responses in price_to_responses.items():
        if len(responses) >= 2:
            # Return first response with this price
            return responses[0]

    return None


class ConsensusValidationError(Exception):
    """Raised when consensus validation fails after max attempts."""

    def __init__(self, message: str, results: List[Tuple[str, PriceResponse]]):
        super().__init__(message)
        self.results = results


class PriceSearcher:
    """Price search engine using AI to extract rates from documents."""

    def __init__(self, api_key: str, model: str = "google/gemini-2.5-pro"):
        """
        Initialize the price searcher.

        Args:
            api_key: OpenRouter API key
            model: AI model to use for extraction
        """
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )
        self.model = model
        self._document_cache = {}

    def _load_document(self, document_path: str) -> str:
        """
        Load and extract text from a document.
        Automatically resolves PDF names to processed Markdown files.

        Args:
            document_path: Document identifier - can be:
                - PDF name: "PriceAnnex.xlsx.pdf"
                - Base name: "PriceAnnex.xlsx"
                - Full path: "data/processed/file.md"

        Returns:
            Extracted text content

        Note:
            Automatically converts PDFs to Markdown if needed.
            Uses conversion cache to avoid redundant conversions.
        """
        # Resolve document identifier to actual MD file path
        # This handles PDF names, auto-conversion, cache checking, etc.
        # verbose=False to suppress messages when used as Python API
        resolved_path = resolve_document(document_path, auto_convert=True, verbose=False)

        # Check memory cache first
        if resolved_path in self._document_cache:
            return self._document_cache[resolved_path]

        path = Path(resolved_path)

        if not path.exists():
            raise FileNotFoundError(f"Document not found: {resolved_path}")

        # Only handle markdown/text files
        # PDFs must be preprocessed to Markdown using: python scripts/convert_pdfs.py
        if path.suffix.lower() == '.pdf':
            raise ValueError(
                f"Direct PDF reading is not supported. "
                f"Please convert PDFs to Markdown first using: "
                f"python scripts/convert_pdfs.py"
            )

        with open(path, 'r', encoding='utf-8') as f:
            text = f.read()

        # Cache the document (use resolved path as key)
        self._document_cache[resolved_path] = text
        return text

    def _call_ai_once(self, query: str, document_content: str) -> PriceResponse:
        """
        Make a single AI API call to extract price.

        Internal method used by get_price().

        Args:
            query: Free-form query
            document_content: Document text content

        Returns:
            PriceResponse from AI

        Raises:
            ValueError: If price cannot be extracted
        """
        try:
            # Create universal prompt for price extraction with JSON response
            system_prompt = """You are a precise price lookup assistant for ANY pricing document.

CRITICAL INSTRUCTIONS - FOLLOW EXACTLY:
1. Find the EXACT price from the pricing table in the document
2. Match the query parameters PRECISELY to the table
3. Return ONLY the base list price - NO calculations, NO rounding
4. The price MUST be copied EXACTLY as shown in the table
5. Do NOT add surcharges, fees, or adjustments
6. Do NOT guess or estimate - if you cannot find exact match, say so

FORMAT REQUIREMENTS:
- Price MUST include the currency symbol from the document ($, €, £, ¥, etc.)
- ALWAYS place currency symbol BEFORE the number (for consistency across applications)
- Use format: SYMBOL + NUMBER with NO space (e.g., $45.99, €45.99, £45.99)
- For USD: Use $XX.XX format
- For EUR: Use €XX.XX format (convert "45.99 €" to "€45.99")
- For German numbers (e.g., 1.234,56 €): Convert to €1,234.56
- Convert German decimal format (comma) to standard (period): 45,99 → 45.99
- Convert German thousands (period) to standard (comma): 1.234 → 1,234
- Do not modify or recalculate the price value, only standardize the format

Return your response as JSON (MUST be a JSON object, NOT an array):
{
  "price": "SYMBOL+NUMBER",  // Currency symbol BEFORE number, no space (REQUIRED)
  "details": "Brief description of what this price is for",  // OPTIONAL
  "reference": "Location in document where you found it"  // OPTIONAL
}

IMPORTANT: Your response must be a JSON OBJECT {...}, NOT a JSON ARRAY [...]

EXAMPLES (for illustration only - adapt to actual document structure):

USD document: Product ABC = $45.99
Return: {"price": "$45.99", "details": "Product ABC, quantity 10", "reference": "Page 3"}

EUR document: Product XYZ = 45,99 €
Return: {"price": "€45.99", "details": "Product XYZ", "reference": "Page 2"}

EUR document (German): Item 123 = 1.234,56 €
Return: {"price": "€1,234.56", "details": "Item 123", "reference": "Page 1"}

The example above is just to show format - actual queries and document structure will vary."""

            user_prompt = f"""Document content:
{document_content}

Query: {query}

Find the matching price and return as JSON."""

            # Call OpenRouter API with JSON response format
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.0,  # Zero temperature for deterministic results
                seed=42  # Seed for reproducibility
            )

            # Parse JSON response into Pydantic model
            response_text = completion.choices[0].message.content
            response_data = json.loads(response_text)

            # Handle case where AI returns a list instead of dict
            if isinstance(response_data, list):
                if len(response_data) > 0 and isinstance(response_data[0], dict):
                    response_data = response_data[0]
                else:
                    raise ValueError(f"AI returned invalid list format: {response_data}")

            # Ensure response_data is a dictionary
            if not isinstance(response_data, dict):
                raise ValueError(f"AI returned invalid format (not a dict): {type(response_data)}")

            # Validate and return as PriceResponse
            return PriceResponse(**response_data)

        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON response from AI: {e}")
        except Exception as e:
            raise ValueError(f"Error processing request: {e}")

    def get_price(self, query: str, document_path: str) -> PriceResponse:
        """
        Extract price from document based on free-form query.

        Automatically uses consensus validation if ENABLE_CONSENSUS_VALIDATION=true in .env.
        In consensus mode, makes 2-5 API calls and returns when majority agrees.

        Args:
            query: Free-form query (e.g., "FedEx 2Day, Zone 5, 3 lb" or "Product ABC, Qty 10")
            document_path: Path to the pricing document (PDF or text)

        Returns:
            PriceResponse object with:
                - price: The extracted price (format: $XX.XX)
                - details: Context about the price
                - reference: Source location in document

        Raises:
            ConsensusValidationError: If consensus mode enabled but no majority after 5 attempts
            ValueError: If price cannot be extracted
        """
        # Load document once (cached for repeated calls)
        document_content = self._load_document(document_path)

        # Check if consensus validation is enabled
        enable_consensus = os.getenv('ENABLE_CONSENSUS_VALIDATION', 'false').lower() == 'true'

        if not enable_consensus:
            # Single call mode (default)
            return self._call_ai_once(query, document_content)

        # Consensus validation mode - make multiple calls with delay
        max_attempts = int(os.getenv('CONSENSUS_MAX_ATTEMPTS', '5'))
        delay_seconds = int(os.getenv('CONSENSUS_DELAY_SECONDS', '2'))

        results: List[Tuple[str, PriceResponse]] = []

        for attempt in range(max_attempts):
            # Add delay between calls (not before first call)
            if attempt > 0:
                time.sleep(delay_seconds)

            # Make API call
            response = self._call_ai_once(query, document_content)

            # Normalize price for comparison
            normalized_price = normalize_price(response.price)

            # Store result
            results.append((normalized_price, response))

            # Check for consensus after at least 2 calls
            if attempt >= 1:
                consensus_response = find_consensus(results)
                if consensus_response:
                    # Found consensus! Return immediately (optimistic case)
                    return consensus_response

        # No consensus reached after max attempts
        # Build error message with all unique prices found
        unique_prices = {}
        for norm_price, response in results:
            if norm_price not in unique_prices:
                unique_prices[norm_price] = response.price

        error_msg = (
            f"No consensus reached after {max_attempts} attempts. "
            f"Found {len(unique_prices)} different prices: {list(unique_prices.values())}"
        )
        raise ConsensusValidationError(error_msg, results)

    def clear_cache(self):
        """Clear the document cache."""
        self._document_cache.clear()


def get_price_details(query: str, document_path: str = None, api_key: str = None,
                      model: str = None) -> PriceResponse:
    """
    Get detailed price information from a document.

    Args:
        query: Free-form query (e.g., "FedEx 2Day, Zone 5, 3 lb" or "Product SKU-123")
        document_path: Path to pricing document (defaults to env var DOCUMENT_PATH)
        api_key: OpenRouter API key (defaults to env var OPENROUTER_API_KEY)
        model: AI model to use (defaults to env var MODEL or google/gemini-2.5-pro)

    Returns:
        PriceResponse object with price, details, and reference

    Raises:
        ValueError: If API key not found or price cannot be extracted

    Example:
        >>> result = get_price_details("FedEx 2Day, Zone 5, 3 lb")
        >>> print(result.price)
        $39.85
        >>> print(result.details)
        FedEx 2Day, Zone 5, 3 lb
        >>> print(result.reference)
        Page 11, U.S. package rates: Zone 5
    """
    load_dotenv()

    # Get parameters from environment if not provided
    api_key = api_key or os.getenv('OPENROUTER_API_KEY')
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY not found in environment")

    document_path = document_path or os.getenv('DOCUMENT_PATH')
    if not document_path:
        raise ValueError(
            "No document specified. Please provide document_path argument or set DOCUMENT_PATH environment variable."
        )

    model = model or os.getenv('MODEL', 'google/gemini-2.5-pro')

    # Create searcher and get price
    searcher = PriceSearcher(api_key=api_key, model=model)
    return searcher.get_price(query, document_path)


def get_price(query: str, document_path: str = None, api_key: str = None,
              model: str = None) -> str:
    """
    Get price from a document (simple version - returns only the price).

    This is the main function as per TASK.md requirements:
    "A function: get_price(line: str)" that returns one price.

    Args:
        query: Free-form query (e.g., "FedEx 2Day, Zone 5, 3 lb")
        document_path: Path to pricing document (defaults to env var DOCUMENT_PATH)
        api_key: OpenRouter API key (defaults to env var OPENROUTER_API_KEY)
        model: AI model to use (defaults to env var MODEL)

    Returns:
        Price as a string in format "$XX.XX"

    Raises:
        ValueError: If API key not found or price cannot be extracted

    Example:
        >>> price = get_price("FedEx 2Day, Zone 5, 3 lb")
        >>> print(price)
        $39.85
    """
    result = get_price_details(query, document_path, api_key, model)
    return result.price
