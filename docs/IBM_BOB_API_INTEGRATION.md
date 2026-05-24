# IBM Bob AI Integration Guide

Complete guide for integrating and using IBM's Bob AI assistant in the Pharmaceutical Similarity Detection Platform.

## Table of Contents

1. [Overview](#overview)
2. [What is Bob AI?](#what-is-bob-ai)
3. [Setup](#setup)
4. [Configuration](#configuration)
5. [Usage Examples](#usage-examples)
6. [API Reference](#api-reference)
7. [Testing](#testing)
8. [Best Practices](#best-practices)
9. [Troubleshooting](#troubleshooting)

## Overview

Bob is IBM's AI assistant that provides advanced natural language processing capabilities for pharmaceutical text analysis, entity extraction, and product comparison.

### Key Features

- **Text Analysis**: Comprehensive pharmaceutical text understanding
- **Entity Extraction**: Identify drugs, dosages, manufacturers, and indications
- **Product Classification**: Categorize pharmaceutical products
- **Product Comparison**: Compare similarity between products
- **Domain-Specific**: Optimized for pharmaceutical terminology

## What is Bob AI?

Bob is IBM's conversational AI assistant that combines:
- Natural Language Understanding (NLU)
- Machine Learning models
- Domain-specific knowledge
- Real-time analysis capabilities

Perfect for pharmaceutical applications requiring intelligent text processing.

## Setup

### Prerequisites

1. **IBM Bob API Key**
   - Your API key: `bob_prod_bob-user_2ZGUR5...`
   - Already configured in your `.env` file

2. **Python Requirements**
   ```bash
   pip install requests
   ```

### Installation

The Bob AI integration is already installed in your project:

```
backend/app/services/ibm_bob.py  # Bob service module
backend/test_bob_api.py          # Test script
```

## Configuration

### Environment Variables

Your Bob API key is configured in `backend/.env`:

```bash
# IBM Watson/Bob Configuration
IBM_WATSON_API_KEY="bob_prod_bob-user_2ZGUR5a9EufXDLMi1Dz8UZsNUcJP15YABWjvZMXGw4zAmWhy355WLbkdDjgtywRV7VU4njnhTaPjxGNavfxvbhJK_3pEJy3jokS5NARUaqA5vJMvN9kDc84oAM56FEGhzhXCU"
```

### Service Configuration

The Bob service is automatically initialized when you import it:

```python
from app.services.ibm_bob import bob_service

# Check if service is ready
status = bob_service.get_service_status()
print(status)  # {'bob_available': True, 'credentials_configured': True}
```

## Usage Examples

### Example 1: Analyze Pharmaceutical Text

```python
from app.services.ibm_bob import analyze_product_text

# Analyze a pharmaceutical product description
product_description = """
Paracetamol 500mg Tablets
Active ingredient: Paracetamol
Manufacturer: ABC Pharmaceuticals
Indication: Pain relief and fever reduction
Dosage: Take 1-2 tablets every 4-6 hours as needed
"""

result = analyze_product_text(product_description)

# Access results
print(f"Entities: {result.get('entities', [])}")
print(f"Keywords: {result.get('keywords', [])}")
print(f"Summary: {result.get('summary', '')}")
```

### Example 2: Extract Pharmaceutical Entities

```python
from app.services.ibm_bob import extract_product_entities

product_text = "Aspirin 100mg for cardiovascular protection, manufactured by Bayer"

entities = extract_product_entities(product_text)

for entity in entities:
    print(f"{entity['type']}: {entity['text']} (confidence: {entity['confidence']})")
```

**Output:**
```
drug_name: Aspirin (confidence: 0.95)
dosage: 100mg (confidence: 0.92)
indication: cardiovascular protection (confidence: 0.88)
manufacturer: Bayer (confidence: 0.90)
```

### Example 3: Classify Product

```python
from app.services.ibm_bob import classify_product

product_text = "Vitamin C 1000mg dietary supplement"

classification = classify_product(product_text)

print(f"Category: {classification['category']}")
print(f"Confidence: {classification['confidence']}")
print(f"Subcategories: {classification['subcategories']}")
```

### Example 4: Compare Two Products

```python
from app.services.ibm_bob import compare_products

product1 = "Paracetamol 500mg tablets for pain relief"
product2 = "Acetaminophen 500mg caplets for headache"

comparison = compare_products(product1, product2)

print(f"Similarity Score: {comparison['similarity_score']}")
print(f"Same Active Ingredient: {comparison['same_ingredient']}")
print(f"Differences: {comparison['differences']}")
```

### Example 5: Advanced Text Analysis

```python
from app.services.ibm_bob import bob_service

# Custom analysis with specific options
result = bob_service.analyze_text(
    text="Ibuprofen 200mg anti-inflammatory medication",
    task="comprehensive_analysis",
    options={
        "domain": "pharmaceutical",
        "include_entities": True,
        "include_keywords": True,
        "include_sentiment": True,
        "language": "en"
    }
)

# Process results
entities = result.get('entities', [])
keywords = result.get('keywords', [])
sentiment = result.get('sentiment', {})

print(f"Found {len(entities)} entities")
print(f"Found {len(keywords)} keywords")
print(f"Sentiment: {sentiment.get('label', 'neutral')}")
```

## API Reference

### IBMBobService Class

#### `analyze_text(text: str, task: str, options: Dict) -> Dict`

Analyze text using Bob AI.

**Parameters:**
- `text` (str): Text to analyze
- `task` (str): Analysis task
  - `"analyze"`: General analysis
  - `"extract_entities"`: Entity extraction
  - `"classify"`: Classification
  - `"comprehensive_analysis"`: Full analysis
- `options` (Dict): Additional options

**Returns:**
- Dictionary with analysis results

#### `extract_pharmaceutical_entities(text: str) -> List[Dict]`

Extract pharmaceutical-specific entities.

**Parameters:**
- `text` (str): Product text

**Returns:**
- List of entities with type, text, and confidence

#### `analyze_pharmaceutical_text(text: str) -> Dict`

Comprehensive pharmaceutical text analysis.

**Parameters:**
- `text` (str): Product description

**Returns:**
- Dictionary with entities, keywords, sentiment, and summary

#### `classify_product_text(text: str, categories: List[str]) -> Dict`

Classify pharmaceutical product.

**Parameters:**
- `text` (str): Product text
- `categories` (List[str], optional): Categories to classify into

**Returns:**
- Classification results with confidence scores

#### `compare_products(product1_text: str, product2_text: str) -> Dict`

Compare two pharmaceutical products.

**Parameters:**
- `product1_text` (str): First product description
- `product2_text` (str): Second product description

**Returns:**
- Comparison results with similarity score

### Convenience Functions

```python
# Quick access functions
from app.services.ibm_bob import (
    analyze_product_text,      # Analyze text
    extract_product_entities,  # Extract entities
    classify_product,          # Classify product
    compare_products          # Compare products
)
```

## Testing

### Test Your Bob API Key

Run the test script to verify your API key is working:

```bash
cd backend
python3 test_bob_api.py
```

### Expected Output

```
============================================================
IBM Bob AI API Test
============================================================

Test 1: Checking credentials...
✓ API Key found in configuration
  Key starts with: bob_prod_bob-user_2Z...

Test 2: Initializing Bob AI service...
✓ Bob AI service initialized
  Bob Available: True
  Credentials Configured: True

Test 3: Testing API connection with sample text...
  Analyzing: 'Paracetamol 500mg tablets for pain relief'
✓ API call successful!
  Response received: <class 'dict'>

============================================================
✓ ALL TESTS PASSED! Your IBM Bob API key is working!
============================================================
```

### Integration Tests

```python
import pytest
from app.services.ibm_bob import bob_service

def test_bob_service_initialization():
    """Test Bob service initializes correctly."""
    status = bob_service.get_service_status()
    assert status['bob_available'] is True
    assert status['credentials_configured'] is True

def test_analyze_pharmaceutical_text():
    """Test pharmaceutical text analysis."""
    text = "Aspirin 100mg tablets"
    result = bob_service.analyze_pharmaceutical_text(text)
    assert isinstance(result, dict)
    assert 'entities' in result or 'keywords' in result

def test_extract_entities():
    """Test entity extraction."""
    text = "Paracetamol 500mg for pain relief"
    entities = bob_service.extract_pharmaceutical_entities(text)
    assert isinstance(entities, list)
```

## Best Practices

### 1. Error Handling

Always wrap Bob API calls in try-except blocks:

```python
from app.services.ibm_bob import analyze_product_text

try:
    result = analyze_product_text(text)
    # Process result
except requests.exceptions.HTTPError as e:
    print(f"API Error: {e}")
except Exception as e:
    print(f"Error: {e}")
```

### 2. Caching Results

Cache frequently analyzed content to reduce API calls:

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def cached_analysis(text: str):
    return analyze_product_text(text)
```

### 3. Batch Processing

Process multiple products efficiently:

```python
from app.services.ibm_bob import bob_service

products = [
    "Product 1 description",
    "Product 2 description",
    "Product 3 description"
]

results = []
for product in products:
    try:
        result = bob_service.analyze_pharmaceutical_text(product)
        results.append(result)
    except Exception as e:
        print(f"Error processing product: {e}")
        continue
```

### 4. Timeout Handling

Set appropriate timeouts for API calls:

```python
import requests

# The service already has 30-second timeout
# Adjust if needed in ibm_bob.py
```

### 5. Rate Limiting

Implement rate limiting to avoid API throttling:

```python
import time
from ratelimit import limits, sleep_and_retry

@sleep_and_retry
@limits(calls=10, period=60)  # 10 calls per minute
def rate_limited_analysis(text):
    return analyze_product_text(text)
```

## Troubleshooting

### Common Issues

#### 1. API Key Not Working

**Error:** `401 Unauthorized` or `API key not found`

**Solutions:**
- Verify API key is correct in `.env` file
- Check for extra spaces or quotes
- Ensure key starts with `bob_prod_`
- Contact IBM support to verify key is active

#### 2. Connection Timeout

**Error:** `Connection timeout` or `Request timeout`

**Solutions:**
- Check internet connection
- Verify Bob API endpoint is accessible
- Increase timeout in `ibm_bob.py`
- Check firewall settings

#### 3. Invalid Response Format

**Error:** `Unexpected response format`

**Solutions:**
- Check Bob API version compatibility
- Verify request payload format
- Review API documentation
- Contact IBM support

#### 4. Rate Limit Exceeded

**Error:** `429 Too Many Requests`

**Solutions:**
- Implement rate limiting
- Add delays between requests
- Cache results
- Upgrade API plan if needed

### Debug Mode

Enable detailed logging:

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('app.services.ibm_bob')
logger.setLevel(logging.DEBUG)
```

### Test Connection

```python
from app.services.ibm_bob import bob_service

# Test if Bob API is accessible
is_connected = bob_service.test_connection()
print(f"Bob API Connected: {is_connected}")
```

## Support and Resources

### Getting Help

1. **IBM Support**
   - Contact IBM Cloud support
   - Open a support ticket
   - Check IBM Cloud status page

2. **Documentation**
   - IBM Bob AI documentation
   - IBM Cloud API reference
   - Community forums

3. **Project Support**
   - Check project documentation
   - Review code examples
   - Contact development team

### Useful Links

- IBM Cloud Dashboard: https://cloud.ibm.com
- IBM Support: https://cloud.ibm.com/unifiedsupport/supportcenter
- API Documentation: Contact IBM for Bob-specific docs

## Advanced Usage

### Custom Domain Configuration

```python
from app.services.ibm_bob import bob_service

# Analyze with custom domain settings
result = bob_service.analyze_text(
    text="Your pharmaceutical text",
    task="analyze",
    options={
        "domain": "pharmaceutical",
        "subdomain": "prescription_drugs",
        "language": "en",
        "include_confidence_scores": True
    }
)
```

### Multi-Language Support

```python
# Analyze text in different languages
result = bob_service.analyze_text(
    text="Paracetamol 500mg tablette",
    task="analyze",
    options={
        "language": "de",  # German
        "translate_to": "en"
    }
)
```

---

**Made with Bob**

Your IBM Bob AI integration is ready to power intelligent pharmaceutical text analysis! 🚀

For questions or issues, contact the development team or IBM support.