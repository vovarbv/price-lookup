"""
Pydantic models for price lookup responses.
"""

from typing import Optional
from pydantic import BaseModel, Field


class PriceResponse(BaseModel):
    """
    Universal structured response for price queries.

    Works with any pricing document (FedEx rates, product catalogs, hotel rates, etc.)

    Price format is STANDARDIZED for programmatic use:
    - Currency symbol ALWAYS before the number
    - No space between symbol and number
    - Decimal separator: period (.)
    - Thousands separator: comma (,)
    - Examples: $45.99, €1,234.56, £99.00, ¥10,000.00

    Source documents may use different formats (e.g., "45.99 €" or "1.234,56 €")
    but the output is always standardized to the format above.
    """
    price: str = Field(
        ...,
        description="Price with currency symbol before the number (e.g., $XX.XX, €XX.XX, £XX.XX)",
        pattern=r'^(\$|€|£|¥)[\d,]+\.\d{2}$'
    )
    details: Optional[str] = Field(
        None,
        description="Additional context (e.g., 'FedEx 2Day, Zone 5, 3 lb' or 'Product SKU-123, Quantity 10')"
    )
    reference: Optional[str] = Field(
        None,
        description="Source location in document (e.g., 'Page 11, Table: U.S. package rates: Zone 5')"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "price": "$39.85",
                "details": "FedEx 2Day, Zone 5, 3 lb",
                "reference": "Page 11, U.S. package rates: Zone 5"
            }
        }
