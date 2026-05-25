# Backend Server Troubleshooting Guide

## Quick Start

### Option 1: Using the Start Script (Recommended)
```bash
cd backend
./start_server.sh
```

### Option 2: Manual Start
```bash
cd backend
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

### Option 3: Using Virtual Environment
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

## Common Issues and Solutions

### Issue 1: "No module named uvicorn"

**Problem:** Uvicorn is not installed.

**Solution:**
```bash
cd backend
pip install uvicorn
# Or install all dependencies
pip install -r requirements.txt
```

### Issue 2: "No module named 'app'"

**Problem:** Python can't find the app module.

**Solution:** Make sure you're in the backend directory:
```bash
cd backend
python3 -m uvicorn app.main:app --reload
```

### Issue 3: "Address already in use"

**Problem:** Port 8080 is already being used by another process.

**Solution 1 - Use a different port:**
```bash
python3 -m uvicorn app.main:app --reload --port 8081
```

**Solution 2 - Kill the process using port 8080:**
```bash
# Find the process
lsof -i :8080
# Kill it (replace PID with actual process ID)
kill -9 PID
```

### Issue 4: "ModuleNotFoundError: No module named 'fastapi'"

**Problem:** FastAPI and dependencies are not installed.

**Solution:**
```bash
cd backend
pip install -r requirements.txt
```

### Issue 5: Database Connection Error

**Problem:** Can't connect to PostgreSQL database.

**Solution:**
1. Check if PostgreSQL is running:
```bash
# macOS
brew services list | grep postgresql

# Linux
sudo systemctl status postgresql
```

2. Verify database credentials in `.env`:
```bash
DATABASE_URL="postgresql://user:password@localhost:5432/pharma_db"
```

3. Create the database if it doesn't exist:
```bash
createdb pharma_db
```

### Issue 6: "Gemini API key not configured"

**Problem:** `GEMINI_API_KEY` is missing or invalid (only matters when `DEMO_MODE=false`).

**Solution:**
1. Check your `.env` file:
```bash
cat backend/.env | grep GEMINI_API_KEY
```

2. Add your API key (get one free at https://aistudio.google.com/app/apikey):
```bash
GEMINI_API_KEY="your-key-here"
```

3. Or run in demo mode with no key:
```bash
DEMO_MODE=true
```

4. Restart the server.

### Issue 7: Import Errors

**Problem:** Python can't import certain modules.

**Solution:**
```bash
cd backend
# Reinstall all dependencies
pip install --upgrade -r requirements.txt

# If using virtual environment
deactivate
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Issue 8: Permission Denied

**Problem:** Can't execute start_server.sh

**Solution:**
```bash
chmod +x backend/start_server.sh
./start_server.sh
```

### Issue 9: Slow Startup

**Problem:** Server takes a long time to start.

**Cause:** Large dependencies like PaddleOCR and PyTorch are being loaded.

**Solution:** This is normal. First startup may take 30-60 seconds. Subsequent starts will be faster.

### Issue 10: Gemini Rate Limit Error

**Problem:** `ResourceExhausted` or `429` error from Gemini API.

**Solution:** Switch to demo mode temporarily:
```bash
# Edit backend/.env
DEMO_MODE=true
```

Restart the server. All AI features will return realistic mock responses with no API calls.

## Verification Steps

### 1. Check Python Version
```bash
python3 --version
# Should be 3.12 or higher
```

### 2. Check Installed Packages
```bash
cd backend
pip list | grep -E "fastapi|uvicorn|google-generativeai"
```

### 3. Test Server Connection
```bash
# After starting the server
curl http://localhost:8080/health
```

### 4. Check API Documentation
Open in browser: http://localhost:8080/docs

### 5. Test AI Integration
```bash
cd backend
python3 test_pharmaceutical_platform.py
```

## Environment Setup Checklist

- [ ] Python 3.12+ installed
- [ ] Virtual environment created (optional but recommended)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file configured with all required variables
- [ ] PostgreSQL running (if using database features)
- [ ] Gemini API key added to `.env` (or `DEMO_MODE=true`)
- [ ] Port 8080 available

## Getting Help

If you're still experiencing issues:

1. Check the terminal output for specific error messages
2. Review the logs in `backend/logs/` (if logging is configured)
3. Verify all environment variables in `.env`
4. Try running with verbose output:
```bash
python3 -m uvicorn app.main:app --reload --log-level debug
```

## Useful Commands

### Check if server is running
```bash
curl http://localhost:8080/health
```

### View server logs
```bash
# If using the start script
tail -f backend/logs/app.log
```

### Stop the server
Press `Ctrl+C` in the terminal where the server is running

### Restart the server
1. Stop with `Ctrl+C`
2. Run start command again

## Performance Tips

1. **Use a virtual environment** to avoid dependency conflicts
2. **Enable caching** for faster subsequent starts
3. **Use SSD storage** for better I/O performance
4. **Allocate sufficient RAM** (minimum 4GB recommended)
5. **Close unnecessary applications** to free up resources

## Development Mode vs Production

### Development (Current Setup)
- Auto-reload enabled (`--reload`)
- Debug mode active
- Detailed error messages
- No performance optimizations

### Production (Future)
- No auto-reload
- Optimized for performance
- Error messages sanitized
- Multiple workers
- Behind reverse proxy (nginx)

## Next Steps

Once the server is running successfully:

1. Visit http://localhost:8080/docs for API documentation
2. Test the analysis endpoints at `/api/v1/analysis/`
3. Run the full platform test: `python3 test_pharmaceutical_platform.py`
4. Start building your frontend integration

---

**Last Updated:** 2026-05-16  
**Maintained by:** Healthcare AI Team