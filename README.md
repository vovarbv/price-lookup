# Universal Price Lookup Tool

AI-powered price extraction from any pricing document. One query → one price.

## Solution Architecture

### The Problem
Extract prices from complex PDF pricing tables using free-form queries without hardcoding document structure.

### The Solution: 3-Step Pipeline

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#e1f5ff','primaryTextColor':'#1a1a1a','primaryBorderColor':'#0288d1','lineColor':'#0288d1','secondaryColor':'#f3e5f5','tertiaryColor':'#e8f5e9','fontSize':'14px'}}}%%

flowchart TB
    subgraph preprocessing["⚙️ STEP 1: Preprocessing (One-Time)"]
        direction TB
        pdf["📄 Raw PDF Document<br/><br/>Complex pricing tables<br/>Multi-page layouts<br/>Nested structures"]
        parser["🔧 LlamaParse API<br/><br/>Table-optimized parsing<br/>Structure preservation<br/>High-accuracy OCR"]
        pdf -->|"Upload & Parse"| parser
    end
    
    subgraph storage["💾 STEP 2: Data Storage (Cached)"]
        direction TB
        markdown["📝 Markdown Files<br/><br/>Clean HTML tables<br/>Preserved formatting<br/>AI-ready text"]
        cache["⚡ SHA256 Cache<br/><br/>Conversion metadata<br/>Prevents re-processing"]
        markdown -.->|"Tracked by"| cache
    end
    
    subgraph extraction["🤖 STEP 3: AI Extraction (Runtime)"]
        direction TB
        query["🔍 User Query<br/><br/>Free-form natural language<br/>No format restrictions"]
        ai["✨ Gemini 2.5 Pro<br/><br/>Context understanding<br/>Precise price extraction<br/>Structured JSON output"]
        result["✅ Price Result<br/><br/>Standardized format<br/>Reference citation<br/>Confidence details"]
        query -->|"Query + Document"| ai
        ai -->|"Extract & Validate"| result
    end
    
    parser -->|"Generate"| markdown
    markdown -->|"Load into memory"| ai
    
    style pdf fill:#fff3e0,stroke:#f57c00,stroke-width:3px,color:#1a1a1a
    style parser fill:#e3f2fd,stroke:#1976d2,stroke-width:3px,color:#1a1a1a
    style markdown fill:#e8f5e9,stroke:#388e3c,stroke-width:3px,color:#1a1a1a
    style cache fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#1a1a1a,stroke-dasharray: 5 5
    style query fill:#fff9c4,stroke:#f9a825,stroke-width:3px,color:#1a1a1a
    style ai fill:#e1f5fe,stroke:#0277bd,stroke-width:3px,color:#1a1a1a
    style result fill:#c8e6c9,stroke:#2e7d32,stroke-width:4px,color:#1a1a1a
    
    style preprocessing fill:#fafafa,stroke:#616161,stroke-width:2px
    style storage fill:#fafafa,stroke:#616161,stroke-width:2px
    style extraction fill:#fafafa,stroke:#616161,stroke-width:2px
```

### Architecture Highlights

| Stage | Component | Purpose | Performance |
|-------|-----------|---------|-------------|
| **1️⃣ Preprocessing** | LlamaParse | Accurate table extraction from PDFs | One-time cost |
| **2️⃣ Storage** | Markdown + Cache | Fast document loading | Instant access |
| **3️⃣ Extraction** | Gemini 2.5 Pro | Intelligent price finding | 1-3 seconds |

### Key Benefits

**🎯 Accuracy**
- LlamaParse preserves complex table structures
- AI understands context and relationships
- Structured output validation

**⚡ Performance**
- One-time PDF preprocessing
- In-memory document caching
- Fast AI inference (~1-3s)

**🔧 Flexibility**
- Works with ANY pricing document
- No code changes needed
- Natural language queries

**💰 Cost-Effective**
- Preprocessing cached (no repeat costs)
- ~$0.002-0.005 per query
- Free document storage

---

## Quick Start

**Automated setup (recommended):**
```bash
# Option 1: Using Make (Linux/Mac)
make setup

# Option 2: Using setup script (if 'make' not available)
./setup.sh

# Edit .env and add your API keys (OPENROUTER_API_KEY and LLAMA_CLOUD_API_KEY)

# Activate virtual environment
source venv/bin/activate

# Test with an example query
python cli.py "FedEx 2Day, Zone 5, 3 lb" FedEx_Standard_List_Rates_2025.pdf
# Output: 💰 Price: $39.85
```

**Manual setup:**
```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure API keys
cp .env.example .env
# Edit .env and add:
#   OPENROUTER_API_KEY=your_openrouter_key
#   LLAMA_CLOUD_API_KEY=your_llamacloud_key

# 4. (Optional) Convert new PDFs to Markdown
# Skip this if using existing processed files
python scripts/convert_pdfs.py

# 5. Test with your document
python cli.py "FedEx 2Day, Zone 5, 3 lb" FedEx_Standard_List_Rates_2025.pdf
# Output: 💰 Price: $39.85
```

---

## Installation

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Step-by-Step Installation

1. **Clone the repository:**
```bash
git clone https://github.com/vovarbv/price-lookup
cd price-lookup
```

2. **Set up virtual environment (recommended):**
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate     # Windows
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt

# For development (optional)
pip install -e .
```

4. **Configure environment:**
```bash
cp .env.example .env
# Edit .env and add both API keys
```

5. **Get API keys:**

**OpenRouter API (required for price lookups):**
- Sign up at [OpenRouter](https://openrouter.ai/)
- Get your API key from [https://openrouter.ai/keys](https://openrouter.ai/keys)
- Add as `OPENROUTER_API_KEY` in `.env`

**LlamaCloud API (required for PDF preprocessing):**
- Sign up at [LlamaCloud](https://cloud.llamaindex.ai/)
- Get your API key from [https://cloud.llamaindex.ai/](https://cloud.llamaindex.ai/)
- Add as `LLAMA_CLOUD_API_KEY` in `.env`

---

## PDF Preprocessing (Required)

**⚠️ Critical:** PDFs must be converted to Markdown using LlamaParse before use.

LlamaParse accurately preserves complex table structures:
- ✅ PDF → LlamaParse → Markdown → AI Extraction → Accurate prices

### Converting PDFs to Markdown

**For new PDFs:**

1. Place PDF files in `data/pdfs/` directory
2. Run the conversion script:
```bash
python scripts/convert_pdfs.py
```

This will:
- Parse PDFs using LlamaParse (accurate table extraction)
- Save Markdown files to `data/processed/`
- Create/update conversion cache (`.conversion_cache.json`)
- Skip conversion if PDF hash matches cache (saves API costs)

**Example:**
```bash
# Convert all PDFs in data/pdfs/
python scripts/convert_pdfs.py

# Convert a specific PDF
python scripts/convert_pdfs.py --file FedEx_Rates_2025.pdf

# Force reconversion (ignore cache)
python scripts/convert_pdfs.py --force
```

**For existing documents:**
The repository includes pre-processed Markdown files in `data/processed/`:
- `FedEx_Standard_List_Rates_2025.md` (LlamaParse-converted)
- `PriceAnnex.xlsx.md` (LlamaParse-converted)
- `.conversion_cache.json` (conversion metadata with SHA256 hashes)

These files are already optimized and ready to use!

### Conversion Cache System

The conversion script uses SHA256 hashing to avoid unnecessary re-conversions:
- **Cache file:** `data/processed/.conversion_cache.json`
- **Contains:** PDF hash, conversion timestamp, output file, file size
- **Benefit:** Skips conversion if PDF unchanged (saves LlamaParse API costs)
- **Committed to git:** Provides conversion provenance and prevents redundant API calls

When you run the script:
1. Checks if PDF hash matches cache
2. If match → skips conversion (fast, free)
3. If different → reconverts (ensures accuracy)
4. Updates cache with new hash

---

## Usage

### Option 1: Python Function

```python
from price_lookup import get_price

# Simple version - returns just the price (standardized format)
# Must specify document_path
price = get_price(
    "FedEx 2Day, Zone 5, 3 lb",
    document_path="data/processed/FedEx_Standard_List_Rates_2025.md"
)
print(price)  # $39.85

# Works with different currencies (always symbol before number)
euro_price = get_price("1000351", document_path="data/processed/PriceAnnex.xlsx.md")
print(euro_price)  # €2.19

# Detailed version - returns full information
from price_lookup import get_price_details

result = get_price_details(
    "FedEx 2Day, Zone 5, 3 lb",
    document_path="data/processed/FedEx_Standard_List_Rates_2025.md"
)
print(result.price)      # $39.85
print(result.details)    # FedEx 2Day, Zone 5, 3 lb
print(result.reference)  # Page 11, U.S. package rates: Zone 5
```

**Price Format Standardization (Important for Applications):**

All prices are returned in a **standardized format** for easy programmatic parsing:
- ✅ Currency symbol **always before** the number
- ✅ No space between symbol and number
- ✅ Decimal separator: **period** (.)
- ✅ Thousands separator: **comma** (,)
- ✅ Always two decimal places

Examples:
- `$45.99` (USD)
- `€1,234.56` (Euro)
- `£99.00` (British Pound)
- `¥10,000.00` (Japanese Yen)

**Note:** Source documents may use different formats (e.g., `"45.99 €"` or `"1.234,56 €"`), but the output is **always standardized** to the format above for consistent parsing in applications.

### Option 2: Command Line Interface (CLI)

**Basic usage (specify document):**
```bash
python cli.py "your query" document_name.pdf
```

**Example:**
```bash
python cli.py "FedEx 2Day, Zone 5, 3 lb" FedEx_Standard_List_Rates_2025.pdf
```

**Output:**
```
🔍 Searching for: FedEx 2Day, Zone 5, 3 lb

💰 Price: $39.85
📋 Details: FedEx 2Day for a 3 lb. package to Zone 5
📄 Reference: Page 11, U.S. package rates: Zone 5
```

**With different document:**
```bash
python cli.py "material 1000351" PriceAnnex.xlsx.pdf
```

**JSON output:**
```bash
python cli.py "your query" your_document.pdf --json
```

### Option 3: REST API

**Start the server:**
```bash
python api.py
```

**Make requests:**
```bash
# Simple response (just price)
curl -X POST http://localhost:5000/price \
  -H "Content-Type: application/json" \
  -d '{"query": "FedEx 2Day, Zone 5, 3 lb", "document": "FedEx_Standard_List_Rates_2025.pdf"}'

# Response: {"price": "$39.85"}

# Detailed response
curl -X POST http://localhost:5000/price \
  -H "Content-Type: application/json" \
  -d '{"query": "FedEx 2Day, Zone 5, 3 lb", "document": "FedEx_Standard_List_Rates_2025.pdf", "detailed": true}'

# Response:
# {
#   "price": "$39.85",
#   "details": "FedEx 2Day, Zone 5, 3 lb",
#   "reference": "Page 11, U.S. package rates: Zone 5"
# }
```

**API Endpoints:**
- `POST /price` - Get price for a query
- `GET /health` - Health check
- `GET /documents` - List available documents
- `GET /` - API documentation

---

## Supported Query Formats

The AI understands various query formats naturally:

```
✅ FedEx 2Day, Zone 5, 3 lb
✅ Standard Overnight, z2, 10 lbs, other packaging
✅ Express Saver Z8 1 lb
✅ Ground Z6 12 lb
✅ Home Delivery zone 3 5 lb
✅ 2Day z5 3lb
✅ overnight zone 2 10 pounds
```

---

## Universal Design

Works with **any pricing document**:

| Document Type | Example Query | Result |
|--------------|---------------|--------|
| FedEx Rates | "2Day, Zone 5, 3 lb" | price, details, reference |
| Product Catalog | "SKU-ABC123, Qty 10" | price, details, reference |
| Hotel Rates | "Deluxe Room, Summer" | price, details, reference |
| Restaurant Menu | "Large Pizza" | price, details, reference |

**No code changes needed** - just provide the document!

---

## Project Structure

```
.
├── price_lookup/                   # Main package
│   ├── __init__.py                 # Public API exports
│   ├── core.py                     # PriceSearcher class and functions
│   └── models.py                   # Pydantic models (PriceResponse)
├── scripts/                        # Utility scripts
│   └── convert_pdfs.py             # PDF to Markdown converter (LlamaParse)
├── data/                           # Data directory
│   ├── pdfs/                       # Raw PDF files (source)
│   │   ├── FedEx_Standard_List_Rates_2025.pdf
│   │   └── PriceAnnex.xlsx.pdf
│   └── processed/                  # Processed Markdown files (use these!)
│       ├── FedEx_Standard_List_Rates_2025.md
│       └── PriceAnnex.xlsx.md
├── tests/                          # Test suite
│   ├── test_task_requirements.py   # TASK.md sample queries
│   ├── test_fedex_rates.py         # Additional FedEx rate tests
│   ├── test_spare_parts.py         # Spare parts catalog tests (EUR)
│   ├── test_consensus.py           # Consensus validation tests
│   └── test_conversion_cache.py    # Cache integrity validation
├── docs/                           # Documentation
│   ├── TASK.md                     # Original requirements
│   └── SOLUTION.md                 # Detailed solution architecture
├── cli.py                          # Command-line interface
├── api.py                          # REST API server
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
├── .gitignore                      # Git ignore rules
└── README.md                       # This file
```

---

## Implementation Details

### Core Function (price_lookup/core.py:397)
```python
def get_price(query: str, document_path: str = None, api_key: str = None, model: str = None) -> str:
    """
    Main API - extracts price from pricing document.

    Args:
        query: Natural language query (e.g., "FedEx 2Day, Zone 5, 3 lb")
        document_path: Path to document (defaults to env var DOCUMENT_PATH)
        api_key: OpenRouter API key (defaults to env var OPENROUTER_API_KEY)
        model: AI model to use (defaults to env var MODEL)

    1. Load document (cached in memory after first load)
    2. Send query + full document to AI model
    3. AI extracts price from context using structured output
    4. Return standardized price string ($XX.XX)
    """
```

### PDF Preprocessing (scripts/convert_pdfs.py)
- LlamaParse settings optimized for tables:
  - `adaptive_long_table=True` - Multi-row table handling
  - `outlined_table_extraction=True` - Better structure detection
  - `output_tables_as_HTML=True` - Preserve table format
  - `high_res_ocr=True` - Accurate text recognition
- SHA256 caching prevents redundant conversions
- Converts once, query unlimited times

### AI Prompt Strategy (price_lookup/core.py:190)
```
System: "Find EXACT price from table. NO calculations.
         Match query parameters PRECISELY.
         Return standardized format: SYMBOL+NUMBER"

User: "Document: [full markdown]
       Query: FedEx 2Day, Zone 5, 3 lb"

Response: {"price": "$39.85",
           "details": "FedEx 2Day, Zone 5, 3 lb",
           "reference": "Page 11, Zone 5 table"}
```
- Temperature: 0.0 (deterministic)
- Format: JSON object (validated by Pydantic)
- No RAG/embeddings needed - AI reads full document

---

## Testing

### Price Lookup Tests

Three test suites for price extraction (require API keys):

```bash
# Test 1: Original TASK.md requirements
python tests/test_task_requirements.py

# Test 2: Additional FedEx rate combinations
python tests/test_fedex_rates.py

# Test 3: Spare parts catalog (EUR)
python tests/test_spare_parts.py
```

All tests use 15-second delays between API calls.

### Conversion Cache Test

Validate cache integrity (no API calls required):

```bash
python tests/test_conversion_cache.py
```

This test verifies:
- ✅ Cache file exists and has valid JSON
- ✅ All entries have required fields (sha256, converted_at, output_file, etc.)
- ✅ SHA256 hashes match actual PDF files
- ✅ File sizes match actual Markdown files
- ✅ All PDFs and MDs are accounted for in cache

**Example output:**
```
✅ PASS: Cache exists
✅ PASS: Valid JSON structure
✅ PASS: Required fields
✅ PASS: PDF hashes match
✅ PASS: Markdown files valid
✅ PASS: Cache completeness
```

---

## Configuration

Environment variables (`.env` file):

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENROUTER_API_KEY` | Yes | - | OpenRouter API key (for price extraction) |
| `LLAMA_CLOUD_API_KEY` | Yes* | - | LlamaCloud API key (for PDF preprocessing) |
| `MODEL` | No | `google/gemini-2.5-pro` | AI model to use |
| `DOCUMENT_PATH` | No | - | Default document path (optional, can specify in CLI/API instead) |
| `PORT` | No | `5000` | API server port |
| `DEBUG` | No | `False` | Enable debug mode |
| `ENABLE_CONSENSUS_VALIDATION` | No | `false` | Enable consensus validation (multiple AI calls) |
| `CONSENSUS_MAX_ATTEMPTS` | No | `5` | Maximum API calls before consensus failure |
| `CONSENSUS_DELAY_SECONDS` | No | `2` | Delay between consensus API calls (seconds) |

\* Required only if converting new PDFs. Not needed if using pre-processed Markdown files.

### Consensus Validation (Optional)

**What is it?**
Consensus validation makes multiple AI calls and returns a price only when results agree (majority consensus). This improves accuracy for critical pricing decisions.

**How it works:**
1. **Optimistic case (2 calls):** Makes 2 API calls with 2-second delay. If prices match → returns immediately ✓
2. **Consensus case (3-5 calls):** If first 2 differ → continues until majority (≥2 matching results) found ✓
3. **Failure case:** After 5 attempts with no majority → raises `ConsensusValidationError` ✗

**Enable it:**
```bash
# In .env file
ENABLE_CONSENSUS_VALIDATION=true
CONSENSUS_MAX_ATTEMPTS=5          # Optional: adjust max attempts
CONSENSUS_DELAY_SECONDS=2         # Optional: adjust delay between calls
```

**Usage example:**
```python
from price_lookup import get_price, ConsensusValidationError

try:
    # Automatically uses consensus if ENABLE_CONSENSUS_VALIDATION=true
    price = get_price("FedEx 2Day, Zone 5, 3 lb", document_path="...")
    print(price)  # $39.85 (validated by consensus!)
except ConsensusValidationError as e:
    # No consensus reached after max attempts
    print(f"Error: {e}")
    print(f"Conflicting prices: {[r[1].price for r in e.results]}")
```

**Test it:**
```bash
python tests/test_consensus.py
```

**Performance impact:**
- Single call mode: ~1-3 seconds per query
- Consensus mode (optimistic): ~4-8 seconds (2 calls + 2s delay)
- Consensus mode (worst case): ~20-30 seconds (5 calls + 8s delays)

**Cost impact:**
- Single call mode: ~$0.001 per query
- Consensus mode: ~$0.002-0.005 per query (2-5x calls)

---

## Available Models

Change the model in `.env`:

- `google/gemini-2.5-pro` (default, most accurate) ⚡
- `google/gemini-2.0-flash-exp` (faster, lower cost)
- `anthropic/claude-3.5-sonnet` (alternative provider)
- `openai/gpt-4o` (OpenAI's latest)

See all models at: https://openrouter.ai/models

---

## Performance

- **First query:** ~2-5 seconds (document load + AI processing)
- **Subsequent queries:** ~1-2 seconds (cached document)
- **API response time:** ~1-3 seconds average
- **Cost:** ~$0.002-0.005 per query (Gemini 2.5 Pro)

---

## Error Handling

Common errors:
- Document not found
- Invalid query format
- API key missing or invalid
- Price not found in document

All errors return clear error messages with suggestions.

---

## TASK.md Requirements Met

✅ **Function:** `get_price(query, document_path, ...)` returns single price (price_lookup/core.py:397)

✅ **Demo:** CLI (`python cli.py`), HTTP API (`python api.py`), Python function

✅ **Free-form input:** Handles varied query formats (see tests/test_task_requirements.py)

✅ **Prices from PDF tables:** LlamaParse preprocessing ensures accurate table extraction

✅ **No code changes for different documents:** AI adapts to any pricing format automatically

✅ **Time estimate:** Core implementation ~3-6 hours (per TASK.md goal)

### How it addresses "parse PDF, store data, find answer":
1. **Parse PDF:** LlamaParse → Markdown with preserved table structure
2. **Store data:** Processed Markdown files + in-memory document cache
3. **Find answer:** AI model matches query to table data → extracts price

---

## Documentation

- **[TASK.md](docs/TASK.md)** - Original project requirements
- **[SOLUTION.md](docs/SOLUTION.md)** - Detailed solution architecture and design decisions

---

## License

MIT License - Free for commercial and personal use

---

## Support

For issues or questions:
- Check API key is valid at https://openrouter.ai/keys
- Verify document path exists in `data/` directory
- Test with sample queries above
- Check API status at https://openrouter.ai/status