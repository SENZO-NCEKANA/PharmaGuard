# OpenAI GPT Integration for Pharmaceutical Analysis

## Overview

This document describes the integration of OpenAI's GPT models into the Healthcare AI platform for pharmaceutical text analysis, product comparison, and similarity detection.

## Features

The OpenAI integration provides the following capabilities:

1. **Pharmaceutical Text Analysis** - Analyze product descriptions for safety, efficacy, and regulatory insights
2. **Entity Extraction** - Extract pharmaceutical entities (drugs, ingredients, dosages, manufacturers, indications)
3. **Product Comparison** - Compare two products to identify similarities, differences, and confusion risks
4. **Product Classification** - Classify products into categories and therapeutic areas
5. **Similarity Detection** - Detect similarity risks between products for regulatory compliance

## Setup

### 1. Obtain OpenAI API Key

1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign in or create an account
3. Navigate to API Keys section
4. Click "Create new secret key"
5. Copy the generated key (starts with `sk-`)

### 2. Configure Environment

Add your OpenAI API key to `backend/.env`:

```bash
# OpenAI Configuration
OPENAI_API_KEY="sk-your-api-key-here"
OPENAI_MODEL="gpt-4"
OPENAI_MAX_TOKENS=2000
OPENAI_TEMPERATURE=0.7
```

**Configuration Options:**

- `OPENAI_API_KEY` - Your OpenAI API key (required)
- `OPENAI_MODEL` - Model to use (default: "gpt-4", alternatives: "gpt-3.5-turbo")
- `OPENAI_MAX_TOKENS` - Maximum tokens in response (default: 2000)
- `OPENAI_TEMPERATURE` - Sampling temperature 0-2 (default: 0.7, lower = more focused)

### 3. Install Dependencies

```bash
cd backend
pip install openai
```

### 4. Test Integration

Run the test script to verify everything is working:

```bash
cd backend
python3 test_openai_api.py
```

Expected output:
```
✓ Stage 1: Checking credentials
✓ Stage 2: Checking OpenAI SDK installation
✓ Stage 3: Initializing OpenAI service
✓ Stage 4: Testing API call
✓ All tests passed!
```

## API Endpoints

All endpoints are available under `/api/v1/analysis/`

### 1. Analyze Pharmaceutical Text

**Endpoint:** `POST /api/v1/analysis/analyze-text`

Analyze pharmaceutical text for insights, entities, and keywords.

**Request:**
```json
{
  "text": "Paracetamol 500mg tablets manufactured by PharmaCorp for pain relief",
  "analysis_type": "general"
}
```

**Response:**
```json
{
  "success": true,
  "analysis": "This is a common over-the-counter analgesic...",
  "key_findings": [
    "Drug name: Paracetamol",
    "Dosage: 500mg",
    "Manufacturer: PharmaCorp"
  ],
  "recommendations": [
    "Review: pain relief",
    "Review: analgesic"
  ],
  "error": null
}
```

### 2. Extract Pharmaceutical Entities

**Endpoint:** `POST /api/v1/analysis/extract-entities`

Extract structured pharmaceutical entities from text.

**Request:**
```json
{
  "text": "Ibuprofen 400mg tablets by MediPharm for inflammation and pain"
}
```

**Response:**
```json
{
  "success": true,
  "entities": {
    "drug_names": ["Ibuprofen"],
    "dosages": ["400mg"],
    "manufacturers": ["MediPharm"],
    "indications": ["inflammation", "pain"]
  },
  "error": null
}
```

### 3. Compare Products

**Endpoint:** `POST /api/v1/analysis/compare-products`

Compare two pharmaceutical products for similarity and confusion risk.

**Request:**
```json
{
  "product1_name": "Panadol",
  "product1_description": "Paracetamol 500mg tablets for pain relief",
  "product2_name": "Panado",
  "product2_description": "Paracetamol 500mg tablets for headache"
}
```

**Response:**
```json
{
  "success": true,
  "comparison": "Both products contain the same active ingredient...",
  "similarities": [
    "Same active ingredient",
    "Same dosage/strength"
  ],
  "differences": [
    "Different brand names",
    "Different indicated uses"
  ],
  "risk_assessment": "Similarity: 85%, Confusion risk: high",
  "error": null
}
```

### 4. Classify Product

**Endpoint:** `POST /api/v1/analysis/classify-product`

Classify a pharmaceutical product into categories.

**Request:**
```json
{
  "product_name": "Vitamin C",
  "product_description": "1000mg ascorbic acid supplement for immune support"
}
```

**Response:**
```json
{
  "success": true,
  "category": "Dietary supplement",
  "subcategory": null,
  "therapeutic_area": null,
  "regulatory_class": "Dietary supplement",
  "confidence": 0.95,
  "error": null
}
```

### 5. Detect Similarity

**Endpoint:** `POST /api/v1/analysis/detect-similarity`

Detect similarity between a new product and existing products.

**Request:**
```json
{
  "product_name": "NewMed",
  "product_description": "Paracetamol 500mg for pain",
  "existing_products": [
    {
      "name": "Panadol",
      "description": "Paracetamol 500mg tablets"
    },
    {
      "name": "Tylenol",
      "description": "Acetaminophen 500mg"
    }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "similar_products": [
    {
      "name": "Panadol",
      "similarity_score": 85,
      "risk_level": "high",
      "concerns": ["Name similarity", "Same ingredient"]
    }
  ],
  "risk_level": "high",
  "recommendations": [
    "Found 1 similar product(s)",
    "Review naming and packaging to avoid confusion",
    "Consider alternative product name"
  ],
  "error": null
}
```

### 6. Health Check

**Endpoint:** `GET /api/v1/analysis/health`

Check if the analysis service is operational.

**Response:**
```json
{
  "status": "healthy",
  "service": "pharmaceutical-analysis",
  "version": "1.0.0"
}
```

## Usage Examples

### Python Example

```python
import requests

# Analyze pharmaceutical text
response = requests.post(
    "http://localhost:8000/api/v1/analysis/analyze-text",
    json={
        "text": "Aspirin 100mg tablets for cardiovascular protection",
        "analysis_type": "general"
    }
)

result = response.json()
print(f"Analysis: {result['analysis']}")
print(f"Key findings: {result['key_findings']}")
```

### cURL Example

```bash
curl -X POST "http://localhost:8000/api/v1/analysis/analyze-text" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Metformin 500mg for type 2 diabetes",
    "analysis_type": "general"
  }'
```

### JavaScript/TypeScript Example

```typescript
const response = await fetch('http://localhost:8000/api/v1/analysis/analyze-text', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    text: 'Insulin glargine 100 units/mL for diabetes management',
    analysis_type: 'general'
  })
});

const result = await response.json();
console.log('Analysis:', result.analysis);
```

## Best Practices

### 1. API Key Security

- **Never commit API keys to version control**
- Store keys in environment variables
- Use `.env` files (excluded from git)
- Rotate keys regularly
- Use separate keys for development and production

### 2. Rate Limiting

OpenAI has rate limits based on your plan:
- Free tier: 3 requests/minute
- Pay-as-you-go: Higher limits based on usage

Implement rate limiting in your application:
```python
import time
from functools import wraps

def rate_limit(calls_per_minute):
    min_interval = 60.0 / calls_per_minute
    last_called = [0.0]
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            left_to_wait = min_interval - elapsed
            if left_to_wait > 0:
                time.sleep(left_to_wait)
            ret = func(*args, **kwargs)
            last_called[0] = time.time()
            return ret
        return wrapper
    return decorator
```

### 3. Error Handling

Always handle API errors gracefully:
```python
try:
    result = analyze_product_text(text)
except Exception as e:
    logger.error(f"OpenAI API error: {e}")
    # Fallback to alternative analysis method
    result = fallback_analysis(text)
```

### 4. Cost Optimization

- Use `gpt-3.5-turbo` for simpler tasks (cheaper)
- Use `gpt-4` for complex analysis (more accurate)
- Set appropriate `max_tokens` limits
- Cache results when possible
- Batch similar requests

### 5. Prompt Engineering

For better results:
- Be specific in your prompts
- Provide context and examples
- Use structured output formats (JSON)
- Set appropriate temperature values
- Test and iterate on prompts

## Troubleshooting

### Issue: "OpenAI API key not configured"

**Solution:** Ensure `OPENAI_API_KEY` is set in `backend/.env`

```bash
# Check if key is set
cd backend
python3 -c "from app.core.config import settings; print(settings.OPENAI_API_KEY)"
```

### Issue: "Rate limit exceeded"

**Solution:** Implement rate limiting or upgrade your OpenAI plan

```python
# Add delays between requests
import time
time.sleep(1)  # Wait 1 second between requests
```

### Issue: "Invalid API key"

**Solution:** Verify your API key is correct and active

1. Check the key in `.env` file
2. Verify on OpenAI platform
3. Generate a new key if needed

### Issue: "Model not found"

**Solution:** Ensure you have access to the specified model

```bash
# Try using gpt-3.5-turbo instead
OPENAI_MODEL="gpt-3.5-turbo"
```

### Issue: "Timeout errors"

**Solution:** Increase timeout or reduce max_tokens

```python
# In openai_service.py
response = self.client.chat.completions.create(
    model=self.model,
    messages=messages,
    timeout=60  # Increase timeout to 60 seconds
)
```

## Performance Considerations

### Response Times

Typical response times:
- Text analysis: 2-5 seconds
- Entity extraction: 1-3 seconds
- Product comparison: 3-6 seconds
- Classification: 1-2 seconds

### Caching Strategy

Implement caching for repeated queries:

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_analysis(text: str) -> dict:
    return analyze_product_text(text)
```

### Async Processing

For high-volume applications, consider async processing:

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

async def analyze_batch(texts: list):
    with ThreadPoolExecutor() as executor:
        loop = asyncio.get_event_loop()
        tasks = [
            loop.run_in_executor(executor, analyze_product_text, text)
            for text in texts
        ]
        return await asyncio.gather(*tasks)
```

## Monitoring and Logging

### Enable Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Track Usage

Monitor API usage and costs:
- Log all API calls
- Track token usage
- Monitor response times
- Set up alerts for errors

### Metrics to Track

- Total API calls per day
- Average response time
- Error rate
- Token usage
- Cost per analysis

## Security Considerations

1. **API Key Protection**
   - Never expose keys in client-side code
   - Use environment variables
   - Implement key rotation

2. **Input Validation**
   - Sanitize user inputs
   - Limit text length
   - Validate request formats

3. **Rate Limiting**
   - Implement per-user limits
   - Prevent abuse
   - Monitor unusual patterns

4. **Data Privacy**
   - Don't send sensitive patient data
   - Anonymize data when possible
   - Follow POPIA compliance

## Support and Resources

- [OpenAI Documentation](https://platform.openai.com/docs)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [OpenAI Community Forum](https://community.openai.com/)
- [Rate Limits](https://platform.openai.com/docs/guides/rate-limits)
- [Pricing](https://openai.com/pricing)

## License

This integration is part of the Healthcare AI platform and follows the same license terms.

---

**Last Updated:** 2026-05-16  
**Version:** 1.0.0  
**Maintained by:** Healthcare AI Team