# API Reference - Price Lookup Tool

## Overview

Universal price extraction API that works with any pricing document without code changes.

## Price Format Standard

**IMPORTANT:** All prices returned by this API use a **standardized format** for consistent parsing across applications.

### Format Rules

```
SYMBOL + NUMBER (no space)
```

- ✅ Currency symbol **always before** the number
- ✅ **No space** between symbol and number
- ✅ Decimal separator: **period** (.)
- ✅ Thousands separator: **comma** (,)
- ✅ Always **two decimal places**

### Examples

| Currency | Format | Example |
|----------|--------|---------|
| USD | `$XX.XX` | `$45.99` |
| EUR | `€XX.XX` | `€1,234.56` |
| GBP | `£XX.XX` | `£99.00` |
| JPY | `¥XX.XX` | `¥10,000.00` |

### Source Document Conversions

The API automatically converts various source formats to the standard format:

| Source Format | Standardized Output | Conversion |
|---------------|---------------------|------------|
| `$45.99` | `$45.99` | No change (already standard) |
| `45.99 €` | `€45.99` | Symbol moved to front, space removed |
| `€ 45.99` | `€45.99` | Space removed |
| `1.234,56 €` | `€1,234.56` | Symbol moved, decimal/thousands swapped |
| `1,234.56` | `$1,234.56` | Currency symbol added (from context) |

## Python API

### Simple Function

Returns just the price as a string.

```python
from price_lookup import get_price

price = get_price(query: str, document_path: str = None) -> str
```

**Parameters:**
- `query` (str, required): Free-form query (e.g., "FedEx 2Day, Zone 5, 3 lb")
- `document_path` (str, optional): Path to document (defaults to env var `DOCUMENT_PATH`)

**Returns:**
- `str`: Price in standardized format (e.g., `"$39.85"` or `"€45.99"`)

**Example:**
```python
price = get_price("FedEx 2Day, Zone 5, 3 lb")
print(price)  # "$39.85"

# Parse the price
currency = price[0]  # "$"
amount = float(price[1:].replace(',', ''))  # 39.85
```

### Detailed Function

Returns full information including details and reference.

```python
from price_lookup import get_price_details

result = get_price_details(query: str, document_path: str = None) -> PriceResponse
```

**Parameters:**
- `query` (str, required): Free-form query
- `document_path` (str, optional): Path to document

**Returns:**
- `PriceResponse`: Object with:
  - `price` (str): Standardized price (e.g., `"$39.85"`)
  - `details` (str, optional): Context about the price
  - `reference` (str, optional): Source location in document

**Example:**
```python
result = get_price_details("FedEx 2Day, Zone 5, 3 lb")

print(result.price)      # "$39.85"
print(result.details)    # "FedEx 2Day, Zone 5, 3 lb"
print(result.reference)  # "Page 11, U.S. package rates: Zone 5"

# Access as dictionary
data = result.model_dump()
print(data['price'])     # "$39.85"
```

## REST API

### POST /price

Extract price from a query.

**Endpoint:** `POST http://localhost:5000/price`

**Request Body:**
```json
{
  "query": "FedEx 2Day, Zone 5, 3 lb",
  "document": "data/processed/FedEx_Standard_List_Rates_2025.md",  // optional
  "detailed": false  // optional, default false
}
```

**Response (simple):**
```json
{
  "price": "$39.85"
}
```

**Response (detailed):**
```json
{
  "price": "$39.85",
  "details": "FedEx 2Day, Zone 5, 3 lb",
  "reference": "Page 11, U.S. package rates: Zone 5"
}
```

**Example cURL:**
```bash
# Simple response
curl -X POST http://localhost:5000/price \
  -H "Content-Type: application/json" \
  -d '{"query": "FedEx 2Day, Zone 5, 3 lb"}'

# Detailed response
curl -X POST http://localhost:5000/price \
  -H "Content-Type: application/json" \
  -d '{"query": "FedEx 2Day, Zone 5, 3 lb", "detailed": true}'
```

## Parsing Price Strings

Since prices are standardized, parsing is consistent:

### Python Example

```python
def parse_price(price_str: str) -> tuple[str, float]:
    """
    Parse standardized price string.

    Args:
        price_str: Price in format SYMBOLXX.XX (e.g., "$39.85")

    Returns:
        Tuple of (currency_symbol, amount)
    """
    currency = price_str[0]  # First character is always the symbol
    amount_str = price_str[1:].replace(',', '')  # Remove thousands separator
    amount = float(amount_str)

    return currency, amount

# Usage
price = get_price("FedEx 2Day, Zone 5, 3 lb")
currency, amount = parse_price(price)
print(f"Currency: {currency}, Amount: {amount}")  # Currency: $, Amount: 39.85
```

### JavaScript Example

```javascript
function parsePrice(priceStr) {
    const currency = priceStr[0];  // First character
    const amountStr = priceStr.slice(1).replace(/,/g, '');  // Remove commas
    const amount = parseFloat(amountStr);

    return { currency, amount };
}

// Usage
fetch('http://localhost:5000/price', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query: 'FedEx 2Day, Zone 5, 3 lb' })
})
.then(res => res.json())
.then(data => {
    const { currency, amount } = parsePrice(data.price);
    console.log(`Currency: ${currency}, Amount: ${amount}`);
});
```

## Multi-Currency Support

The API automatically detects and preserves the currency from the source document:

```python
# USD document
usd_price = get_price("FedEx 2Day, Zone 5, 3 lb")
print(usd_price)  # "$39.85"

# EUR document
eur_price = get_price("1000351", document_path="data/processed/PriceAnnex.xlsx.md")
print(eur_price)  # "€2.19"

# Extract currency programmatically
def get_currency(price: str) -> str:
    """Get currency symbol from price."""
    return price[0]

currency = get_currency(eur_price)
print(currency)  # "€"
```

## Error Handling

```python
from price_lookup import get_price

try:
    price = get_price("invalid query that won't match anything")
except ValueError as e:
    print(f"Error: {e}")
    # Handle error (e.g., return default, retry, log)
```

## Configuration

Set default document via environment variable:

```bash
export DOCUMENT_PATH="data/processed/FedEx_Standard_List_Rates_2025.md"
```

Or in `.env` file:
```
DOCUMENT_PATH=data/processed/FedEx_Standard_List_Rates_2025.md
```

## Best Practices

1. **Always use standardized format** - Don't parse the source document format directly
2. **Cache the currency symbol** - Extract once per document/session
3. **Remove commas before converting to float** - `price[1:].replace(',', '')`
4. **Handle errors gracefully** - AI may fail to extract price for ambiguous queries
5. **Use detailed function for debugging** - Get reference to verify correctness

## Supported Currencies

- `$` - US Dollar (USD)
- `€` - Euro (EUR)
- `£` - British Pound (GBP)
- `¥` - Japanese Yen (JPY)

Additional currencies can be added by updating the pattern in `models.py`.
