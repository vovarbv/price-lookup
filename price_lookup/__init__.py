"""
Universal price lookup tool for any pricing document.

This package provides AI-powered price extraction from PDFs and text documents.

Main functions:
    get_price(query: str) -> str
        Returns just the price in $XX.XX format

    get_price_details(query: str) -> PriceResponse
        Returns full response with price, details, and reference

Example:
    >>> from price_lookup import get_price
    >>> price = get_price("FedEx 2Day, Zone 5, 3 lb")
    >>> print(price)
    $39.85
"""

from .models import PriceResponse
from .core import get_price, get_price_details, PriceSearcher, ConsensusValidationError

__all__ = ['get_price', 'get_price_details', 'PriceResponse', 'PriceSearcher', 'ConsensusValidationError']
