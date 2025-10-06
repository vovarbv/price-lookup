# API Reference - Price Lookup Tool

## Overview

Universal price extraction API that works with any pricing document without code changes.

---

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

### Format Examples

| Currency | Format | Example |
|----------|--------|---------|
| USD | `$XX.XX` | `$45.99` |
| EUR | `€XX.XX` | `€1,234.56` |
| GBP | `£XX.XX` | `£99.00` |
| JPY | `¥XX.XX` | `¥10,000.00` |

### Source Document Conversions

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#e8f4f8','primaryTextColor':'#1a1a1a','primaryBorderColor':'#0288d1','lineColor':'#0288d1','fontSize':'14px'}}}%%

flowchart LR
    subgraph source["Source Document Formats"]
        direction TB
        s1["$45.99"]
        s2["45.99 €"]
        s3["€ 45.99"]
        s4["1.234,56 €"]
        s5["1,234.56"]
    end
    
    subgraph conversion["API Conversion"]
        direction TB
        process["<b>Standardization</b><br/><br/>1. Extract currency<br/>2. Normalize decimals<br/>3. Format output"]
    end
    
    subgraph output["Standardized Output"]
        direction TB
        o1["$45.99<br/>(no change)"]
        o2["€45.99<br/>(symbol moved)"]
        o3["€45.99<br/>(space removed)"]
        o4["€1,234.56<br/>(decimal swapped)"]
        o5["$1,234.56<br/>(currency added)"]
    end
    
    s1 --> process
    s2 --> process
    s3 --> process
    s4 --> process
    s5 --> process
    
    process --> o1
    process --> o2
    process --> o3
    process --> o4
    process --> o5
    
    style s1 fill:#fff9c4,stroke:#f9a825,stroke-width:2px,color:#1a1a1a
    style s2 fill:#fff9c4,stroke:#f9a825,stroke-width:2px,color:#1a1a1a
    style s3 fill:#fff9c4,stroke:#f9a825,stroke-width:2px,color:#1a1a1a
    style s4 fill:#fff9c4,stroke:#f9a825,stroke-width:2px,color:#1a1a1a
    style s5 fill:#fff9c4,stroke:#f9a825,stroke-width:2px,color:#1a1a1a
    style process fill:#e3f2fd,stroke:#1976d2,stroke-width:3px,color:#1a1a1a
    style o1 fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a
    style o2 fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a
    style o3 fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a
    style o4 fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a
    style o5 fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a
    
    style source fill:#fafafa,stroke:#616161,stroke-width:2px,rx:10,ry:10
    style conversion fill:#fafafa,stroke:#616161,stroke-width:2px,rx:10,ry:10
    style output fill:#fafafa,stroke:#616161,stroke-width:2px,rx:10,ry:10
```

**Conversion Table:**

| Source Format | Standardized Output | Conversion Applied |
|---------------|---------------------|-------------------|
| `$45.99` | `$45.99` | No change (already standard) |
| `45.99 €` | `€45.99` | Symbol moved to front, space removed |
| `€ 45.99` | `€45.99` | Space removed |
| `1.234,56 €` | `€1,234.56` | Symbol moved, decimal/thousands swapped |
| `1,234.56` | `$1,234.56` | Currency symbol added (from context) |

---

## Python API

### Simple Function

Returns just the price as a string.

```python
from price_lookup import get_price

price = get_price(query: str, document_path: str = None, api_key: str = None, model: str = None) -> str
```

**Parameters:**
- `query` (str, required): Free-form query (e.g., "FedEx 2Day, Zone 5, 3 lb")
- `document_path` (str, optional): Path to document (defaults to env var `DOCUMENT_PATH`)
- `api_key` (str, optional): OpenRouter API key (defaults to env var `OPENROUTER_API_KEY`)
- `model` (str, optional): AI model to use (defaults to env var `MODEL` or `google/gemini-2.5-pro`)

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

**Raises:**
- `FileNotFoundError`: Document not found
- `ValueError`: Price not found in document or invalid response
- `APIError`: AI service unavailable

### Detailed Function

Returns full information including details and reference.

```python
from price_lookup import get_price_details

result = get_price_details(query: str, document_path: str = None, api_key: str = None, model: str = None) -> PriceResponse
```

**Parameters:**
- `query` (str, required): Free-form query
- `document_path` (str, optional): Path to document (defaults to env var `DOCUMENT_PATH`)
- `api_key` (str, optional): OpenRouter API key (defaults to env var `OPENROUTER_API_KEY`)
- `model` (str, optional): AI model to use (defaults to env var `MODEL` or `google/gemini-2.5-pro`)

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

**Raises:**
- Same as `get_price()`

---

## REST API

### POST /price

Extract price from a query.

**Endpoint:** `POST http://localhost:5000/price`

**Request Body:**
```json
{
  "query": "FedEx 2Day, Zone 5, 3 lb",
  "document": "FedEx_Standard_List_Rates_2025.pdf",  // optional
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

**Status Codes:**
- `200 OK` - Success
- `400 Bad Request` - Invalid request body
- `404 Not Found` - Document not found
- `500 Internal Server Error` - Processing error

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

# Specify document
curl -X POST http://localhost:5000/price \
  -H "Content-Type: application/json" \
  -d '{
    "query": "material 1000351",
    "document": "PriceAnnex.xlsx.pdf"
  }'
```

### GET /health

Health check endpoint.

**Endpoint:** `GET http://localhost:5000/health`

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-01-15T10:30:00Z"
}
```

**Status Codes:**
- `200 OK` - Service healthy

### GET /documents

List available documents.

**Endpoint:** `GET http://localhost:5000/documents`

**Response:**
```json
{
  "documents": [
    "FedEx_Standard_List_Rates_2025.pdf",
    "PriceAnnex.xlsx.pdf"
  ]
}
```

**Status Codes:**
- `200 OK` - Success

### GET /

API documentation.

**Endpoint:** `GET http://localhost:5000/`

**Response:**
```json
{
  "name": "Price Lookup API",
  "version": "1.0",
  "endpoints": {
    "POST /price": "Extract price from query",
    "GET /health": "Health check",
    "GET /documents": "List available documents"
  }
}
```

---

## API Request Flow

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#e8f4f8','primaryTextColor':'#1a1a1a','primaryBorderColor':'#0288d1','lineColor':'#0288d1','fontSize':'14px'}}}%%

flowchart TD
    Start([Client Request]) --> Validate["<b>Validate Request</b><br/><br/>• Check query parameter<br/>• Validate document path<br/>• Parse request body"]
    
    Validate --> ValidCheck{"Request<br/>valid?"}
    ValidCheck -->|No| Error400(["❌ 400 Bad Request<br/><br/>Invalid parameters"])
    
    ValidCheck -->|Yes| LoadDoc["<b>Load Document</b><br/><br/>• Check file exists<br/>• Load from cache or disk<br/>• Read markdown content"]
    
    LoadDoc --> DocCheck{"Document<br/>found?"}
    DocCheck -->|No| Error404(["❌ 404 Not Found<br/><br/>Document does not exist"])
    
    DocCheck -->|Yes| CallAI["<b>AI Processing</b><br/><br/>• Construct prompt<br/>• Call Gemini 2.5 Pro<br/>• Parse JSON response"]
    
    CallAI --> AICheck{"AI call<br/>successful?"}
    AICheck -->|No| Error500(["❌ 500 Internal Error<br/><br/>AI service unavailable"])
    
    AICheck -->|Yes| Validate2["<b>Validate Response</b><br/><br/>• Check price format<br/>• Validate with Pydantic<br/>• Standardize output"]
    
    Validate2 --> FormatCheck{"Response<br/>valid?"}
    FormatCheck -->|No| Error500b(["❌ 500 Internal Error<br/><br/>Invalid AI response"])
    
    FormatCheck -->|Yes| Format["<b>Format Output</b><br/><br/>• Simple or detailed mode<br/>• Standardize price format<br/>• Build JSON response"]
    
    Format --> Success(["✅ 200 OK<br/><br/>Return price"])
    
    style Start fill:#fff9c4,stroke:#f9a825,stroke-width:3px,color:#1a1a1a
    style Validate fill:#e3f2fd,stroke:#1976d2,stroke-width:2px,color:#1a1a1a
    style ValidCheck fill:#fff3e0,stroke:#f57c00,stroke-width:2px,color:#1a1a1a
    style LoadDoc fill:#e3f2fd,stroke:#1976d2,stroke-width:2px,color:#1a1a1a
    style DocCheck fill:#fff3e0,stroke:#f57c00,stroke-width:2px,color:#1a1a1a
    style CallAI fill:#e1f5fe,stroke:#0277bd,stroke-width:2px,color:#1a1a1a
    style AICheck fill:#fff3e0,stroke:#f57c00,stroke-width:2px,color:#1a1a1a
    style Validate2 fill:#e3f2fd,stroke:#1976d2,stroke-width:2px,color:#1a1a1a
    style FormatCheck fill:#fff3e0,stroke:#f57c00,stroke-width:2px,color:#1a1a1a
    style Format fill:#e3f2fd,stroke:#1976d2,stroke-width:2px,color:#1a1a1a
    style Error400 fill:#ffcdd2,stroke:#d32f2f,stroke-width:3px,color:#1a1a1a
    style Error404 fill:#ffcdd2,stroke:#d32f2f,stroke-width:3px,color:#1a1a1a
    style Error500 fill:#ffcdd2,stroke:#d32f2f,stroke-width:3px,color:#1a1a1a
    style Error500b fill:#ffcdd2,stroke:#d32f2f,stroke-width:3px,color:#1a1a1a
    style Success fill:#c8e6c9,stroke:#2e7d32,stroke-width:4px,color:#1a1a1a
```

---

## Parsing Price Strings

Since prices are standardized, parsing is consistent across all languages:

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

### TypeScript Example

```typescript
interface ParsedPrice {
    currency: string;
    amount: number;
}

function parsePrice(priceStr: string): ParsedPrice {
    const currency = priceStr[0];
    const amountStr = priceStr.slice(1).replace(/,/g, '');
    const amount = parseFloat(amountStr);

    return { currency, amount };
}

// Usage with type safety
const price: string = "$39.85";
const parsed: ParsedPrice = parsePrice(price);
console.log(`${parsed.currency}${parsed.amount}`);
```

---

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

**Supported Currencies:**

| Symbol | Currency | Code |
|--------|----------|------|
| `$` | US Dollar | USD |
| `€` | Euro | EUR |
| `£` | British Pound | GBP |
| `¥` | Japanese Yen | JPY |

Additional currencies can be added by updating the pattern in `price_lookup/models.py`.

---

## Error Handling

### Python API

```python
from price_lookup import get_price, ConsensusValidationError

try:
    price = get_price("FedEx 2Day, Zone 5, 3 lb")
    print(f"Price: {price}")
except FileNotFoundError as e:
    print(f"Document not found: {e}")
except ValueError as e:
    print(f"Price extraction failed: {e}")
except ConsensusValidationError as e:
    print(f"No consensus reached: {e}")
    # Access conflicting results
    for norm_price, response in e.results:
        print(f"  Found: {response.price}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

### REST API

**Error Response Format:**
```json
{
  "error": "ErrorType",
  "message": "Human-readable error message",
  "details": {
    "query": "original query",
    "document": "document path",
    "suggestions": ["suggestion 1", "suggestion 2"]
  }
}
```

**Example Error Responses:**

```json
// 400 Bad Request
{
  "error": "ValidationError",
  "message": "Missing required parameter: query"
}

// 404 Not Found
{
  "error": "FileNotFoundError",
  "message": "Document not found: invalid_file.md"
}

// 500 Internal Server Error
{
  "error": "PriceNotFoundError",
  "message": "Could not find price for query",
  "details": {
    "query": "FedEx 2Day, Zone 5, 3 lb",
    "suggestions": [
      "Verify service name spelling",
      "Check zone number is correct"
    ]
  }
}
```

---

## Configuration

### Environment Variables

Set configuration via `.env` file:

```bash
# Required
OPENROUTER_API_KEY=sk-or-v1-...        # OpenRouter API key (for price lookups)
LLAMA_CLOUD_API_KEY=llx-...            # LlamaCloud API key (for PDF preprocessing)

# Optional
DOCUMENT_PATH=data/processed/FedEx_Standard_List_Rates_2025.md  # Default document
MODEL=google/gemini-2.5-pro            # AI model
PORT=5000                              # API server port
DEBUG=false                            # Debug mode

# Consensus Validation (optional)
ENABLE_CONSENSUS_VALIDATION=false
CONSENSUS_MAX_ATTEMPTS=5
CONSENSUS_DELAY_SECONDS=2
```

### Runtime Configuration

```python
import os
from price_lookup import get_price

# Override default document
os.environ['DOCUMENT_PATH'] = 'data/processed/custom_document.md'

price = get_price("query without document_path parameter")
```

---

## Best Practices

### 1. Always Use Standardized Format

Don't parse the source document format directly - use the API's standardized output:

```python
# ✅ GOOD - Parse standardized format
price = get_price("query")  # "$39.85"
amount = float(price[1:].replace(',', ''))

# ❌ BAD - Parse source document format
# Source might be "45.99 €" or "€ 45.99" or "1.234,56 €"
```

### 2. Cache Currency Symbol

Extract once per document/session to avoid repeated parsing:

```python
class PriceCache:
    def __init__(self, document_path: str):
        self.document_path = document_path
        self._currency = None
    
    def get_currency(self) -> str:
        if self._currency is None:
            # Get any price to extract currency
            sample_price = get_price("any query", self.document_path)
            self._currency = sample_price[0]
        return self._currency
```

### 3. Remove Commas Before Converting

Always remove thousands separators before converting to float:

```python
# ✅ GOOD
amount = float(price[1:].replace(',', ''))  # "$1,234.56" → 1234.56

# ❌ BAD - Crashes on large numbers
amount = float(price[1:])  # "$1,234.56" → ValueError
```

### 4. Handle Errors Gracefully

AI may fail to extract price for ambiguous queries:

```python
def safe_get_price(query: str, default: str = "$0.00") -> str:
    try:
        return get_price(query)
    except ValueError:
        return default  # Return sensible default
```

### 5. Use Detailed Function for Debugging

Get reference to verify correctness:

```python
result = get_price_details("query")
print(f"Price: {result.price}")
print(f"Source: {result.reference}")  # Verify it's from correct section
```

---

## Rate Limiting

**Current limits:** None (self-hosted)

**Recommended limits for production:**
- 100 requests/minute per IP
- 1000 requests/hour per API key
- Implement exponential backoff for retries

**Example with retry logic:**

```python
import time
from typing import Optional

def get_price_with_retry(
    query: str,
    max_retries: int = 3,
    backoff_factor: float = 2.0
) -> Optional[str]:
    for attempt in range(max_retries):
        try:
            return get_price(query)
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            wait_time = backoff_factor ** attempt
            print(f"Retry {attempt + 1}/{max_retries} after {wait_time}s...")
            time.sleep(wait_time)
    return None
```

---

## Performance Characteristics

| Metric | Value | Notes |
|--------|-------|-------|
| **Latency (cold)** | 2-5 seconds | First query (document load + AI) |
| **Latency (warm)** | 1-3 seconds | Cached document |
| **Cost per query** | $0.002-0.005 | Gemini 2.5 Pro pricing |
| **Throughput** | 20-60 queries/min | Single instance |
| **Document cache** | 1-5 MB per doc | In-memory |

**Optimization tips:**
- Keep documents under 100 pages
- Use document caching (automatic)
- Consider response caching for frequent queries
- Use consensus validation only when necessary

---

## Versioning

**Current version:** 1.0.0

**API compatibility:** This API follows semantic versioning. Breaking changes will increment the major version number.

**Deprecation policy:** Deprecated endpoints will be supported for at least 6 months before removal.

---

## Support

For issues or questions:
- Check API key is valid at https://openrouter.ai/keys
- Verify document exists in `data/processed/`
- Test with sample queries from documentation
- Check API status at https://openrouter.ai/status

**Common issues:**
- `FileNotFoundError` → Check document path
- `ValueError` → Query too ambiguous, add more details
- Slow response → Enable consensus validation may be on
- Wrong currency → Document may contain mixed currencies