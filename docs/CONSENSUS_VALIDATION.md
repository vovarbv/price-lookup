# Consensus Validation Feature

## Overview

Consensus validation is an optional feature that improves price accuracy by making multiple AI calls and comparing results. It only returns a price when multiple AI responses agree (majority consensus).

**Use case:** Critical pricing applications where accuracy is more important than speed.

---

## How It Works

### Algorithm Visualization

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#e8f4f8','primaryTextColor':'#1a1a1a','primaryBorderColor':'#0288d1','lineColor':'#0288d1','fontSize':'14px'}}}%%

flowchart TD
    Start([User Query]) --> CheckEnabled{"Consensus<br/>Enabled?"}
    
    CheckEnabled -->|No| SingleCall["<b>Single AI Call</b><br/><br/>Make 1 API request<br/>Return result"]
    SingleCall --> ReturnSingle([Return Price])
    
    CheckEnabled -->|Yes| Call1["<b>Call 1</b><br/><br/>First API request<br/>Store result"]
    
    Call1 --> Delay1["Wait 2 seconds"]
    Delay1 --> Call2["<b>Call 2</b><br/><br/>Second API request<br/>Store result"]
    
    Call2 --> Check2{"Results<br/>match?"}
    Check2 -->|Yes| ReturnOptimistic(["✅ <b>Return Price</b><br/><br/>Consensus found<br/>(2 calls, optimistic)"])
    
    Check2 -->|No| Delay2["Wait 2 seconds"]
    Delay2 --> Call3["<b>Call 3</b><br/><br/>Third API request<br/>Store result"]
    
    Call3 --> Check3{"Majority<br/>found?"}
    Check3 -->|Yes| ReturnConsensus(["✅ <b>Return Price</b><br/><br/>Consensus found<br/>(3 calls)"])
    
    Check3 -->|No| CheckMax{"Reached<br/>max attempts?"}
    CheckMax -->|No| DelayN["Wait 2 seconds"]
    DelayN --> CallN["<b>Call N</b><br/><br/>Next API request"]
    CallN --> CheckN{"Majority<br/>found?"}
    CheckN -->|Yes| ReturnN(["✅ <b>Return Price</b><br/><br/>Consensus found<br/>(N calls)"])
    CheckN -->|No| CheckMax
    
    CheckMax -->|Yes| RaiseError(["❌ <b>Error</b><br/><br/>No consensus<br/>after 5 attempts"])
    
    style Start fill:#fff9c4,stroke:#f9a825,stroke-width:3px,color:#1a1a1a
    style CheckEnabled fill:#fff3e0,stroke:#f57c00,stroke-width:2px,color:#1a1a1a
    style SingleCall fill:#e3f2fd,stroke:#1976d2,stroke-width:2px,color:#1a1a1a
    style Call1 fill:#e1f5fe,stroke:#0277bd,stroke-width:2px,color:#1a1a1a
    style Call2 fill:#e1f5fe,stroke:#0277bd,stroke-width:2px,color:#1a1a1a
    style Call3 fill:#e1f5fe,stroke:#0277bd,stroke-width:2px,color:#1a1a1a
    style CallN fill:#e1f5fe,stroke:#0277bd,stroke-width:2px,color:#1a1a1a
    style Delay1 fill:#f3e5f5,stroke:#8e24aa,stroke-width:2px,color:#1a1a1a
    style Delay2 fill:#f3e5f5,stroke:#8e24aa,stroke-width:2px,color:#1a1a1a
    style DelayN fill:#f3e5f5,stroke:#8e24aa,stroke-width:2px,color:#1a1a1a
    style Check2 fill:#fff3e0,stroke:#f57c00,stroke-width:2px,color:#1a1a1a
    style Check3 fill:#fff3e0,stroke:#f57c00,stroke-width:2px,color:#1a1a1a
    style CheckN fill:#fff3e0,stroke:#f57c00,stroke-width:2px,color:#1a1a1a
    style CheckMax fill:#fff3e0,stroke:#f57c00,stroke-width:2px,color:#1a1a1a
    style ReturnSingle fill:#c8e6c9,stroke:#2e7d32,stroke-width:3px,color:#1a1a1a
    style ReturnOptimistic fill:#c8e6c9,stroke:#2e7d32,stroke-width:3px,color:#1a1a1a
    style ReturnConsensus fill:#c8e6c9,stroke:#2e7d32,stroke-width:3px,color:#1a1a1a
    style ReturnN fill:#c8e6c9,stroke:#2e7d32,stroke-width:3px,color:#1a1a1a
    style RaiseError fill:#ffcdd2,stroke:#d32f2f,stroke-width:3px,color:#1a1a1a
```

### Consensus Scenarios

**Optimistic Case (2 calls):**
```
Call 1 → $39.85
  ↓ wait 2s
Call 2 → $39.85  ✓ MATCH!
  ↓
Return $39.85 (early exit)
```

**Consensus Case (3 calls):**
```
Call 1 → $39.85
  ↓ wait 2s
Call 2 → $40.00  ✗ NO MATCH
  ↓ wait 2s
Call 3 → $39.85  ✓ MAJORITY (2/3)
  ↓
Return $39.85
```

**Failure Case (5 calls):**
```
Call 1 → $39.85
Call 2 → $40.00
Call 3 → $41.50
Call 4 → $39.90
Call 5 → $40.25
  ↓
❌ ConsensusValidationError
   (no price appears ≥2 times)
```

---

## Implementation Details

### 1. Price Normalization

Before comparing prices, they are normalized to a standard format:

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#e8f4f8','primaryTextColor':'#1a1a1a','primaryBorderColor':'#0288d1','lineColor':'#0288d1','fontSize':'14px'}}}%%

flowchart LR
    subgraph inputs["Input Variations"]
        direction TB
        i1["$39.85"]
        i2["$39.8500"]
        i3["€1,234.56"]
        i4["45,99 €"]
    end
    
    subgraph process["Normalization Process"]
        direction TB
        step1["1. Extract currency<br/>symbol → code"]
        step2["2. Extract numeric<br/>value"]
        step3["3. Remove thousands<br/>separators"]
        step4["4. Format to 2<br/>decimals"]
        step5["5. Combine:<br/>value_currency"]
        
        step1 --> step2 --> step3 --> step4 --> step5
    end
    
    subgraph outputs["Normalized Output"]
        direction TB
        o1["39.85_USD"]
        o2["39.85_USD<br/>(same!)"]
        o3["1234.56_EUR"]
        o4["45.99_EUR"]
    end
    
    i1 --> process
    i2 --> process
    i3 --> process
    i4 --> process
    
    process --> o1
    process --> o2
    process --> o3
    process --> o4
    
    style i1 fill:#fff9c4,stroke:#f9a825,stroke-width:2px,color:#1a1a1a
    style i2 fill:#fff9c4,stroke:#f9a825,stroke-width:2px,color:#1a1a1a
    style i3 fill:#fff9c4,stroke:#f9a825,stroke-width:2px,color:#1a1a1a
    style i4 fill:#fff9c4,stroke:#f9a825,stroke-width:2px,color:#1a1a1a
    style step1 fill:#e3f2fd,stroke:#1976d2,stroke-width:2px,color:#1a1a1a
    style step2 fill:#e3f2fd,stroke:#1976d2,stroke-width:2px,color:#1a1a1a
    style step3 fill:#e3f2fd,stroke:#1976d2,stroke-width:2px,color:#1a1a1a
    style step4 fill:#e3f2fd,stroke:#1976d2,stroke-width:2px,color:#1a1a1a
    style step5 fill:#e3f2fd,stroke:#1976d2,stroke-width:2px,color:#1a1a1a
    style o1 fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a
    style o2 fill:#c8e6c9,stroke:#2e7d32,stroke-width:3px,color:#1a1a1a
    style o3 fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a
    style o4 fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a
    
    style inputs fill:#fafafa,stroke:#616161,stroke-width:2px,rx:10,ry:10
    style process fill:#fafafa,stroke:#616161,stroke-width:2px,rx:10,ry:10
    style outputs fill:#fafafa,stroke:#616161,stroke-width:2px,rx:10,ry:10
```

**Why normalization?** AI might format prices slightly differently even when they represent the same value. Normalization ensures we detect matching prices correctly.

### 2. Consensus Detection

After each API call (starting from call #2), check if any price appears ≥2 times:

```python
results = [
    ("39.85_USD", response1),
    ("39.85_USD", response2),  # Match found!
]

# Consensus: return response1 (first response with majority price)
```

**Algorithm:**
1. Count occurrences of each normalized price
2. Find any price that appears ≥2 times
3. Return the first `PriceResponse` with that price
4. If no price appears ≥2 times → return `None`

### 3. Main Logic

The `get_price()` method includes a fork for consensus vs. single-call mode:

```python
def get_price(self, query: str, document_path: str) -> PriceResponse:
    # Load document (cached)
    document_content = self._load_document(document_path)

    # Fork: consensus vs. single call
    if not ENABLE_CONSENSUS_VALIDATION:
        return self._call_ai_once(query, document_content)

    # Consensus mode
    results = []
    for attempt in range(max_attempts):
        if attempt > 0:
            time.sleep(delay_seconds)

        response = self._call_ai_once(query, document_content)
        normalized = normalize_price(response.price)
        results.append((normalized, response))

        if attempt >= 1:
            consensus = find_consensus(results)
            if consensus:
                return consensus  # Early exit!

    # No consensus
    raise ConsensusValidationError(...)
```

**Key points:**
- Document loaded **once** (cached)
- Delay applied **between** calls (not before first)
- Consensus checked after **each call** (from call #2 onwards)
- **Early exit** when consensus found (optimistic case)

---

## Configuration

### Environment Variables

Add to `.env` file:

```bash
# Enable/disable feature
ENABLE_CONSENSUS_VALIDATION=false  # Set to 'true' to enable

# Maximum number of API calls before giving up
CONSENSUS_MAX_ATTEMPTS=5

# Delay between API calls (seconds)
CONSENSUS_DELAY_SECONDS=2
```

### Configuration Values

| Variable | Type | Default | Valid Range | Description |
|----------|------|---------|-------------|-------------|
| `ENABLE_CONSENSUS_VALIDATION` | bool | `false` | `true`/`false` | Master toggle for feature |
| `CONSENSUS_MAX_ATTEMPTS` | int | `5` | 2-10 | Maximum API calls |
| `CONSENSUS_DELAY_SECONDS` | int | `2` | 0-10 | Delay between calls |

**Recommendations:**
- **Max attempts:** 5 is optimal (balance between accuracy and cost)
- **Delay:** 2 seconds prevents rate limiting and ensures independent AI responses
- **Too low delay:** AI might cache responses (less effective consensus)
- **Too high delay:** Slower response time for users

---

## Usage Examples

### Python API

```python
from price_lookup import get_price, get_price_details, ConsensusValidationError
import os

# Enable consensus validation
os.environ['ENABLE_CONSENSUS_VALIDATION'] = 'true'

# Example 1: Simple usage
try:
    price = get_price(
        "FedEx 2Day, Zone 5, 3 lb",
        document_path="data/processed/FedEx_Standard_List_Rates_2025.md"
    )
    print(f"Price: {price}")  # $39.85 (validated!)
except ConsensusValidationError as e:
    print(f"No consensus: {e}")
    # Access all results
    for norm_price, response in e.results:
        print(f"  {response.price}")

# Example 2: Detailed response
try:
    result = get_price_details(
        "Standard Overnight, Zone 2, 10 lb",
        document_path="data/processed/FedEx_Standard_List_Rates_2025.md"
    )
    print(f"Price: {result.price}")
    print(f"Details: {result.details}")
    print(f"Reference: {result.reference}")
except ConsensusValidationError as e:
    print(f"Error: {e}")

# Example 3: Configure at runtime
os.environ['CONSENSUS_MAX_ATTEMPTS'] = '3'  # Faster (less accurate)
os.environ['CONSENSUS_DELAY_SECONDS'] = '1'  # Faster delays

price = get_price("Ground, Zone 6, 12 lb", document_path="...")
```

### CLI Usage

```bash
# Enable in .env first
echo "ENABLE_CONSENSUS_VALIDATION=true" >> .env

# Use CLI normally - consensus happens automatically
python cli.py "FedEx 2Day, Zone 5, 3 lb" FedEx_Standard_List_Rates_2025.pdf

# Output will take longer (2-5 calls with delays)
# 🔍 Searching for: FedEx 2Day, Zone 5, 3 lb
# 💰 Price: $39.85 (validated by consensus!)
```

### API Server Usage

```bash
# Enable in .env
ENABLE_CONSENSUS_VALIDATION=true

# Start server
python api.py

# Make request (consensus happens server-side)
curl -X POST http://localhost:5000/price \
  -H "Content-Type: application/json" \
  -d '{"query": "FedEx 2Day, Zone 5, 3 lb", "document": "FedEx_Standard_List_Rates_2025.pdf"}'

# Response will take longer but is validated
# {"price": "$39.85"}
```

---

## Testing

### Test Script

Run the included test script:

```bash
python tests/test_consensus.py
```

**Output:**
```
============================================================
CONSENSUS VALIDATION TEST SUITE
============================================================

============================================================
TEST 1: Consensus Validation DISABLED
============================================================
✓ Price: $39.85
  Details: FedEx 2Day® for a 3 lb. package to Zone 5
  Reference: Page 11, U.S. package rates: Zone 5
  [Made 1 API call]

Run consensus validation tests? This will make multiple API calls (y/N): y

============================================================
TEST 2: Consensus Validation ENABLED
============================================================
This will make 2-5 API calls with 2-second delays...

✓ Consensus reached!
  Price: $39.85
  Details: FedEx 2Day, 3 lbs, Zone 5
  Reference: Page 11
  Time elapsed: 29.3s
  [Likely 4+ calls]

============================================================
TEST 3: Consensus Validation with SHORT delays (demo)
============================================================
Using 1-second delays for faster testing...

✓ Consensus reached!
  Price: $58.48
  Time elapsed: 31.7s
```

### Manual Testing

```python
# test_manual.py
import os
from price_lookup import get_price, ConsensusValidationError

os.environ['ENABLE_CONSENSUS_VALIDATION'] = 'true'
os.environ['CONSENSUS_MAX_ATTEMPTS'] = '3'
os.environ['CONSENSUS_DELAY_SECONDS'] = '1'

try:
    price = get_price("your query", document_path="your_document.md")
    print(f"SUCCESS: {price}")
except ConsensusValidationError as e:
    print(f"FAILED: {e}")
    print("All results:")
    for norm, resp in e.results:
        print(f"  {resp.price} (normalized: {norm})")
```

---

## Performance Analysis

### Time Complexity

| Scenario | Calls | Delays | Total Time |
|----------|-------|--------|------------|
| Single call (disabled) | 1 | 0 | ~1-3s |
| Optimistic (2 match) | 2 | 1×2s | ~4-8s |
| 3-call consensus | 3 | 2×2s | ~7-13s |
| 4-call consensus | 4 | 3×2s | ~10-18s |
| 5-call consensus | 5 | 4×2s | ~13-23s |
| Failure (no consensus) | 5 | 4×2s | ~13-23s |

**Formula:** `Total Time ≈ (num_calls × call_time) + (num_calls - 1) × delay`
- `call_time` = 1-3 seconds (AI processing)
- `delay` = 2 seconds (configurable)

### Cost Analysis

Assuming Gemini 2.5 Pro pricing (~$0.002-0.005 per call):

| Scenario | API Calls | Estimated Cost |
|----------|-----------|----------------|
| Single call | 1 | $0.002-0.005 |
| Optimistic case | 2 | $0.004-0.010 |
| Average consensus | 3 | $0.006-0.015 |
| Worst case | 5 | $0.010-0.025 |

**Monthly cost examples (using mid-range $0.003/call estimate):**
- 1,000 queries/month (single): ~$3
- 1,000 queries/month (consensus, avg 3 calls): ~$9
- 10,000 queries/month (consensus, avg 3 calls): ~$30

### Accuracy Analysis

**Hypothesis:** Consensus validation reduces AI hallucination errors.

**Test methodology:**
1. Run same query 100 times with consensus disabled
2. Count how many unique prices returned
3. Run same query 20 times with consensus enabled
4. Compare error rates

**Expected results:**
- Single call: 2-5% variation (AI non-determinism)
- Consensus: <1% variation (majority filtering)

---

## Error Handling

### ConsensusValidationError

Raised when no consensus reached after max attempts.

```python
class ConsensusValidationError(Exception):
    def __init__(self, message: str, results: List[Tuple[str, PriceResponse]]):
        super().__init__(message)
        self.results = results  # All attempted results
```

**Access error details:**
```python
try:
    price = get_price(query, document_path)
except ConsensusValidationError as e:
    print(f"Error: {e}")

    # Extract all prices found
    prices = [resp.price for _, resp in e.results]
    print(f"Conflicting prices: {prices}")

    # Use most common price as fallback
    from collections import Counter
    most_common = Counter(prices).most_common(1)[0][0]
    print(f"Fallback (most common): {most_common}")
```

### API Errors

If individual AI calls fail (network, API key, etc.), the error propagates immediately:

```python
try:
    price = get_price(query, document_path)
except ConsensusValidationError:
    # No consensus after max attempts
    pass
except ValueError as e:
    # API error, invalid document, etc.
    print(f"API error: {e}")
```

---

## Best Practices

### When to Enable Consensus

**Enable for:**
- Production pricing systems (billing, invoicing)
- Financial applications
- Legal/contractual pricing
- High-value transactions
- Audited systems

**Disable for:**
- Development/testing
- Interactive demos
- Low-stakes queries
- High-volume batch processing (cost)
- Real-time applications (latency)

### Configuration Recommendations

**Production (high accuracy):**
```bash
ENABLE_CONSENSUS_VALIDATION=true
CONSENSUS_MAX_ATTEMPTS=5
CONSENSUS_DELAY_SECONDS=2
```

**Development (fast iteration):**
```bash
ENABLE_CONSENSUS_VALIDATION=false
```

**Testing (quick validation):**
```bash
ENABLE_CONSENSUS_VALIDATION=true
CONSENSUS_MAX_ATTEMPTS=3
CONSENSUS_DELAY_SECONDS=1
```

### Monitoring

Track these metrics in production:

```python
import time
from price_lookup import get_price, ConsensusValidationError

start = time.time()
try:
    price = get_price(query, document_path)
    elapsed = time.time() - start

    # Log success
    log_metric("consensus_success", 1)
    log_metric("consensus_time", elapsed)

    # Estimate calls based on time
    estimated_calls = int(elapsed / 3)  # rough estimate
    log_metric("consensus_calls", estimated_calls)

except ConsensusValidationError as e:
    # Log failure
    log_metric("consensus_failure", 1)
    log_metric("consensus_calls", len(e.results))
```

---

## Technical Details

### Thread Safety

**Thread-safe when using separate instances** - each `PriceSearcher` instance has its own document cache.

For concurrent requests, create separate `PriceSearcher` instances per thread:

```python
from price_lookup.core import PriceSearcher

def worker(query, document):
    # Each thread gets its own instance with isolated cache
    searcher = PriceSearcher(api_key=..., model=...)
    return searcher.get_price(query, document)

# Use with thread pool
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor() as executor:
    results = executor.map(worker, queries, documents)
```

**Note:** Do not share a single `PriceSearcher` instance across threads without proper locking.

### Determinism

AI models are configured for maximum determinism:
- `temperature=0.0` - Most deterministic
- `seed=42` - Reproducible sampling

However, **AI is not 100% deterministic**. Even with same settings, responses can vary slightly. This is why consensus validation is useful.

### Caching

Document content is cached in memory (`self._document_cache`), so repeated calls with same document don't re-read from disk.

**Cache key:** Resolved document path (e.g., `data/processed/file.md`)

```python
searcher = PriceSearcher(...)

# First call: loads document
searcher.get_price("query1", "doc.md")  # Disk read

# Subsequent calls: use cache
searcher.get_price("query2", "doc.md")  # Memory read (fast!)
searcher.get_price("query3", "doc.md")  # Memory read (fast!)

# Clear cache if needed
searcher.clear_cache()
```

---

## Troubleshooting

### "No consensus after 5 attempts"

**Causes:**
1. AI is genuinely uncertain (ambiguous query)
2. Document has conflicting information
3. Query matches multiple prices
4. Model temperature too high (check settings)

**Solutions:**
- Refine query to be more specific
- Check document for errors
- Increase `CONSENSUS_MAX_ATTEMPTS` to 7-10
- Review all results in error to understand variation

### "Takes too long"

**Causes:**
- Consensus enabled with high `MAX_ATTEMPTS`
- Long `DELAY_SECONDS`
- Network latency to API

**Solutions:**
- Reduce `CONSENSUS_MAX_ATTEMPTS` to 3
- Reduce `CONSENSUS_DELAY_SECONDS` to 1
- Disable consensus for non-critical queries
- Use faster model (gemini-flash vs gemini-pro)

### "Different prices on each call"

**Expected behavior** - this is why consensus exists.

**Check:**
1. `temperature=0.0` in code (should be set)
2. Query is unambiguous
3. Document has clear pricing table
4. Results differ significantly (>10%) or just formatting

**Example of formatting variation (normal):**
- `$39.85`
- `$39.8500`
→ These normalize to same price ✓

**Example of value variation (concerning):**
- `$39.85`
- `$45.00`
→ These are different prices ✗

---

## Future Enhancements

Potential improvements to consensus validation:

1. **Weighted consensus** - Give more weight to responses with higher confidence
2. **Semantic comparison** - Compare meaning, not just exact price strings
3. **Adaptive attempts** - Stop early if high confidence, continue if low
4. **Parallel calls** - Make API calls in parallel instead of sequential (faster)
5. **Consensus metrics** - Return consensus strength (e.g., "3 out of 3")
6. **Configurable threshold** - Require 3+ matches instead of 2+
7. **Timeout** - Maximum total time before giving up

---

## Summary

**Consensus validation** is a powerful optional feature that:
- Improves accuracy by filtering AI non-determinism
- Transparent to existing code (uses same `get_price()` API)
- Configurable via environment variables
- Returns early when consensus found (optimistic case: 2 calls)
- Provides detailed error info when consensus fails

**Trade-offs:**
- ⏱️ 2-5× slower (4-25 seconds vs 1-3 seconds)
- 💰 2-5× more expensive ($0.002-0.005 vs $0.001)
- 🎯 Higher accuracy (reduces AI hallucination errors)

**Recommendation:** Enable for production pricing systems where accuracy is critical.