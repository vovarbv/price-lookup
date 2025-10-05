# PDF Conversion Scripts

## Overview

This directory contains utility scripts for preprocessing PDF documents using LlamaParse.

## convert_pdfs.py

Converts PDF pricing documents to Markdown format using LlamaParse API for accurate table extraction.

### Why Use This?

**Problem:** Standard PDF libraries struggle with complex table structures in pricing documents.

**Solution:** LlamaParse uses LLM-based parsing to accurately preserve table structure, ensuring correct price extraction.

**Benefits:**
- ✅ Accurate table structure preservation
- ✅ One-time preprocessing cost
- ✅ Unlimited queries after conversion

### Usage

```bash
# Convert all PDFs in data/pdfs/
python scripts/convert_pdfs.py

# Convert a specific PDF
python scripts/convert_pdfs.py --file FedEx_Rates_2025.pdf

# Force reconversion (ignore cache)
python scripts/convert_pdfs.py --force

# Debug mode
python scripts/convert_pdfs.py --debug
```

### Requirements

1. **LlamaCloud API Key**
   - Sign up at https://cloud.llamaindex.ai/
   - Add to `.env` file: `LLAMA_CLOUD_API_KEY=your_key`

2. **PDF Files**
   - Place PDFs in `data/pdfs/` directory
   - Supports: pricing tables, spreadsheet exports, complex documents

### Output

- **Location:** `data/processed/`
- **Format:** Markdown files with HTML tables
- **Features:**
  - Accurate table structure preservation
  - Page number markers
  - Optimized for AI price extraction

### Caching

The script caches conversion results using SHA256 hashes:
- Skips unchanged PDFs automatically
- Use `--force` to reconvert
- Cache file: `data/processed/.conversion_cache.json`

### LlamaParse Settings

The script uses optimal settings for pricing documents:

```python
parse_mode="parse_page_with_llm"  # LLM-based parsing
adaptive_long_table=True           # Multi-row tables
outlined_table_extraction=True     # Better structure detection
high_res_ocr=True                  # Improved text recognition
output_tables_as_HTML=True         # Preserve table formatting
```

### Troubleshooting

**Error: API key not found**
- Add `LLAMA_CLOUD_API_KEY` to `.env` file

**Error: No PDF files found**
- Place PDF files in `data/pdfs/` directory

**Warning: Very short output**
- Check if PDF is corrupted or encrypted
- Verify PDF contains actual pricing tables

### Cost

- **Model:** LlamaParse (EU region)
- **Cost:** ~$0.003 per page (varies by region)
- **One-time:** Convert once, query unlimited times

### Examples

```bash
# First-time setup
cp .env.example .env
# Add LLAMA_CLOUD_API_KEY to .env

# Convert FedEx rates
python scripts/convert_pdfs.py --file FedEx_Standard_List_Rates_2025.pdf

# Convert all documents
python scripts/convert_pdfs.py

# Force reconvert after PDF update
python scripts/convert_pdfs.py --force
```

### Output Example

Input: `data/pdfs/FedEx_Rates.pdf`
Output: `data/processed/FedEx_Rates.md`

The Markdown file will contain:
- Page markers: `[PAGE 1]`, `[PAGE 2]`, etc.
- HTML tables with preserved structure
- Accurate pricing data ready for AI extraction
