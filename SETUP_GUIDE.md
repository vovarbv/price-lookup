# Setup Guide for Reviewers

This guide helps reviewers/evaluators set up and test the Universal Price Lookup Tool quickly.

## Prerequisites

Ensure you have Python 3.9+ and venv support:

```bash
# Ubuntu/Debian - install python3-venv if needed
sudo apt install python3-venv

# Fedora/RHEL
sudo dnf install python3-virtualenv

# macOS/Windows - usually works by default
```

## Quick Setup (2 minutes)

```bash
# 1. Clone and navigate
git clone https://github.com/vovarbv/price-lookup
cd price-lookup

# 2. Automated setup (detects python/python3 automatically)
make setup

# 3. Add API keys
# Edit .env and add your keys:
#   OPENROUTER_API_KEY=sk-or-v1-...
#   LLAMA_CLOUD_API_KEY=llx-...

# 4. Activate virtual environment
source venv/bin/activate

# 5. Run test
make run-cli
```

That's it! You should see: `💰 Price: $39.85`

## What Gets Set Up

The `make setup` command:
1. ✅ Creates Python virtual environment (`venv/`)
2. ✅ Installs all dependencies from `requirements.txt`
3. ✅ Copies `.env.example` → `.env` (you add keys)
4. ✅ Ensures isolated, reproducible environment

## API Keys (Required)

### OpenRouter API Key
- **Purpose:** AI model access for price extraction
- **Get it:** https://openrouter.ai/keys
- **Cost:** Pay-per-use (~$0.002-0.005 per query with Gemini 2.5 Pro)
- **Add to .env:** `OPENROUTER_API_KEY=sk-or-v1-...`

### LlamaCloud API Key
- **Purpose:** PDF to Markdown conversion (optional for testing)
- **Get it:** https://cloud.llamaindex.ai/
- **When needed:** Only if converting NEW PDFs
- **Skip if:** Using pre-processed Markdown files (already included)
- **Add to .env:** `LLAMA_CLOUD_API_KEY=llx-...`

**For quick testing:** Only OpenRouter key is required. Pre-processed Markdown files are included.

## Testing the System

### Option 1: CLI Testing
```bash
# Example 1: FedEx rates
python cli.py "FedEx 2Day, Zone 5, 3 lb" FedEx_Standard_List_Rates_2025.pdf

# Example 2: Different query
python cli.py "Standard Overnight, Zone 2, 10 lb" FedEx_Standard_List_Rates_2025.pdf

# Example 3: Spare parts (EUR pricing)
python cli.py "1000351" PriceAnnex.xlsx.pdf
```

### Option 2: Python API Testing
```python
from price_lookup import get_price, get_price_details

# Simple version (just price)
price = get_price(
    "FedEx 2Day, Zone 5, 3 lb",
    document_path="data/processed/FedEx_Standard_List_Rates_2025.md"
)
print(price)  # $39.85

# Detailed version (with context)
result = get_price_details(
    "FedEx 2Day, Zone 5, 3 lb",
    document_path="data/processed/FedEx_Standard_List_Rates_2025.md"
)
print(f"Price: {result.price}")
print(f"Details: {result.details}")
print(f"Reference: {result.reference}")
```

### Option 3: REST API Testing
```bash
# Terminal 1: Start server
make run-api

# Terminal 2: Send request
curl -X POST http://localhost:5000/price \
  -H "Content-Type: application/json" \
  -d '{"query": "FedEx 2Day, Zone 5, 3 lb", "document": "FedEx_Standard_List_Rates_2025.pdf"}'
```

### Option 4: Run Test Suites
```bash
# All tests (requires API keys, ~2-3 minutes)
make test

# Consensus validation test
make test-consensus
```

## Consensus Validation Feature

Test the advanced consensus validation feature:

```bash
# Edit .env:
ENABLE_CONSENSUS_VALIDATION=true

# Run consensus test
python tests/test_consensus.py

# Follow prompts (will make 2-5 API calls)
```

This feature makes multiple AI calls and compares results for higher accuracy.

## Troubleshooting

### "Command 'make' not found"
**Solution:** Use the setup script instead:
```bash
./setup.sh
```

Or manual setup:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### "OPENROUTER_API_KEY not found"
**Solution:** Edit `.env` file and add your API key from https://openrouter.ai/keys

### "Module 'price_lookup' not found"
**Solution:** Ensure virtual environment is activated:
```bash
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

### "Document not found"
**Solution:** Use pre-processed Markdown files:
```python
# ✅ Correct
document_path="data/processed/FedEx_Standard_List_Rates_2025.md"

# ❌ Wrong
document_path="FedEx_Standard_List_Rates_2025.pdf"
```

Or use just the filename (automatic resolution):
```python
document_path="FedEx_Standard_List_Rates_2025.pdf"  # Auto-resolves to .md
```

## Project Structure

```
price-lookup/
├── price_lookup/           # Main package (AI extraction logic)
├── data/
│   ├── pdfs/              # Raw PDFs (not in git)
│   └── processed/         # Markdown files (✅ use these!)
├── tests/                 # Test suites
├── docs/                  # Documentation
├── cli.py                 # Command-line interface
├── api.py                 # REST API server
├── Makefile               # Automation commands
├── pyproject.toml         # Modern Python packaging
├── requirements.txt       # Dependencies
├── .env.example           # Environment template
└── README.md              # Full documentation
```

## Evaluation Checklist

For reviewers evaluating this project:

- [ ] **Setup:** Did `make setup` work smoothly?
- [ ] **Dependencies:** Installed in virtual environment (isolated)?
- [ ] **Configuration:** `.env.example` → `.env` workflow clear?
- [ ] **Functionality:** Price extraction works correctly?
- [ ] **Code Quality:** Clean, documented, type-hinted?
- [ ] **Testing:** Tests run successfully?
- [ ] **Documentation:** README comprehensive?
- [ ] **Packaging:** Modern pyproject.toml included?
- [ ] **Features:** Consensus validation implemented?
- [ ] **Professional:** Production-ready quality?

## Performance Notes

### First Query
- **Time:** ~2-5 seconds
- **Why:** Document loading + AI processing

### Subsequent Queries
- **Time:** ~1-2 seconds
- **Why:** Document cached in memory

### Consensus Mode (if enabled)
- **Time:** ~4-25 seconds
- **Why:** 2-5 API calls with 2-second delays
- **Accuracy:** Higher (validates AI responses)

## Next Steps After Setup

1. **Review code:** Start with `price_lookup/core.py`
2. **Check tests:** See `tests/test_task_requirements.py`
3. **Try examples:** Run different queries
4. **Read docs:** `docs/SOLUTION.md` explains architecture
5. **Test consensus:** `python tests/test_consensus.py`

## Questions?

- **Architecture:** See `docs/SOLUTION.md`
- **Consensus:** See `docs/CONSENSUS_VALIDATION.md`
- **Requirements:** See `docs/TASK.md`
- **Issues:** Check error messages (they're descriptive!)

---

**Estimated evaluation time:** 30-60 minutes
- Setup: 5 minutes
- Testing: 10 minutes
- Code review: 15-30 minutes
- Documentation review: 10-15 minutes
