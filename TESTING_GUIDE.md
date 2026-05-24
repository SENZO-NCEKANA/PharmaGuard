# 🧪 Testing Guide - How to Check If Everything Is Working

## Quick Test (5 minutes)

### Step 1: Run the Automated Tests ✅

Open a new terminal and run:

```bash
cd backend
python3 test_pharmaceutical_platform.py
```

**Expected Result:**
```
✓ ALL TESTS PASSED (8/8)
Your pharmaceutical analysis platform is working correctly!
```

If you see this, **your platform is working!** 🎉

---

## Full Platform Test (10 minutes)

### Step 2: Start the Backend Server

In a new terminal:

```bash
cd backend
./start_server.sh
```

**Expected Output:**
```
🚀 Starting Healthcare AI Backend Server...
✅ Starting server on http://localhost:8000
📚 API Documentation: http://localhost:8000/docs
```

**Wait for:** `Application startup complete`

### Step 3: Test the API Endpoints

#### Option A: Using Your Browser

1. Open: http://localhost:8000/docs
2. You should see the **Swagger API Documentation**
3. Try the `/api/v1/analysis/health` endpoint:
   - Click on it
   - Click "Try it out"
   - Click "Execute"
   - You should see: `{"status": "healthy", "service": "pharmaceutical-analysis"}`

#### Option B: Using Terminal (cURL)

Open a new terminal and test each endpoint:

**1. Health Check:**
```bash
curl http://localhost:8000/health
```
Expected: `{"status":"ok"}`

**2. Analysis Health:**
```bash
curl http://localhost:8000/api/v1/analysis/health
```
Expected: `{"status":"healthy","service":"pharmaceutical-analysis","version":"1.0.0"}`

**3. Analyze Pharmaceutical Text:**
```bash
curl -X POST "http://localhost:8000/api/v1/analysis/analyze-text" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Paracetamol 500mg tablets for pain relief",
    "analysis_type": "general"
  }'
```

Expected: JSON response with analysis, entities, and keywords

**4. Extract Entities:**
```bash
curl -X POST "http://localhost:8000/api/v1/analysis/extract-entities" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Ibuprofen 400mg by MediPharm for inflammation"
  }'
```

Expected: JSON response with extracted entities

**5. Compare Products:**
```bash
curl -X POST "http://localhost:8000/api/v1/analysis/compare-products" \
  -H "Content-Type: application/json" \
  -d '{
    "product1_name": "Panadol",
    "product1_description": "Paracetamol 500mg tablets",
    "product2_name": "Panado",
    "product2_description": "Paracetamol 500mg for headache"
  }'
```

Expected: JSON response with similarity score and risk assessment

**6. Detect Similarity Risk:**
```bash
curl -X POST "http://localhost:8000/api/v1/analysis/detect-similarity" \
  -H "Content-Type: application/json" \
  -d '{
    "product_name": "Aspirin",
    "product_description": "Aspirin 100mg tablets",
    "existing_products": [
      {"name": "Aspro", "description": "Aspro 100mg tablets"}
    ]
  }'
```

Expected: JSON response with similar products and risk level

### Step 4: Check the Frontend

1. Open: http://localhost:3000
2. You should see your **Healthcare AI Platform** homepage
3. The page should be styled and responsive

---

## Troubleshooting

### If Backend Won't Start

**Problem:** Port 8000 already in use

**Solution:**
```bash
# Find what's using port 8000
lsof -i :8000

# Kill it (replace PID with actual number)
kill -9 PID

# Or use a different port
cd backend
python3 -m uvicorn app.main:app --reload --port 8001
```

### If Tests Fail

**Problem:** Import errors

**Solution:**
```bash
cd backend
pip install -r requirements.txt
```

**Problem:** OpenAI quota exceeded (if DEMO_MODE=false)

**Solution:**
```bash
# Edit backend/.env
# Change: DEMO_MODE=false
# To: DEMO_MODE=true
```

### If Frontend Won't Load

**Problem:** Frontend not running

**Solution:**
```bash
cd frontend
npm install
npm run dev
```

---

## What Each Test Means

### ✅ Configuration Check
- Verifies environment variables are set
- Checks DEMO_MODE status
- Confirms API keys (if needed)

### ✅ Service Initialization
- Tests that the analysis service starts correctly
- Verifies mock service in DEMO mode
- Checks OpenAI service in production mode

### ✅ Text Analysis
- Analyzes pharmaceutical product descriptions
- Extracts key information
- Generates summaries

### ✅ Entity Extraction
- Identifies drug names
- Finds dosages
- Detects manufacturers
- Recognizes indications

### ✅ Product Comparison
- Compares two products
- Calculates similarity score
- Assesses confusion risk

### ✅ Product Classification
- Categorizes products
- Determines regulatory class
- Provides confidence scores

### ✅ Similarity Detection
- Detects LASA risks
- Identifies similar products
- Generates recommendations

### ✅ Real-World Scenario
- Complete workflow test
- Simulates regulatory submission
- Tests all features together

---

## Success Criteria

Your platform is working correctly if:

1. ✅ All 8 automated tests pass
2. ✅ Backend server starts without errors
3. ✅ API documentation loads at http://localhost:8000/docs
4. ✅ Health check endpoints return success
5. ✅ Analysis endpoints return valid JSON responses
6. ✅ Frontend loads at http://localhost:3000

---

## Quick Commands Reference

```bash
# Run tests
cd backend && python3 test_pharmaceutical_platform.py

# Start backend
cd backend && ./start_server.sh

# Start frontend (if not running)
cd frontend && npm run dev

# Check backend health
curl http://localhost:8000/health

# View API docs
open http://localhost:8000/docs

# View frontend
open http://localhost:3000
```

---

## Demo Mode vs Production Mode

### Current Setup: DEMO MODE ✅

**Advantages:**
- ✅ Works without OpenAI credits
- ✅ Instant responses
- ✅ No API costs
- ✅ Perfect for testing

**How to Check:**
```bash
cd backend
grep DEMO_MODE .env
```

Should show: `DEMO_MODE=true`

### Switching to Production Mode

**When you have OpenAI credits:**

1. Edit `backend/.env`:
```bash
DEMO_MODE=false
```

2. Restart backend server

3. Run tests again to verify

---

## Need Help?

- **Troubleshooting Guide:** `backend/TROUBLESHOOTING.md`
- **OpenAI Integration:** `docs/OPENAI_INTEGRATION.md`
- **API Documentation:** http://localhost:8000/docs (when server running)

---

**Last Updated:** 2026-05-16  
**Platform Version:** 1.0.0  
**Status:** ✅ Fully Functional