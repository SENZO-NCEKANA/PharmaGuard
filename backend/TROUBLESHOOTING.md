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
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Option 3: Using Virtual Environment
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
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

**Problem:** Port 8000 is already being used by another process.

**Solution 1 - Use a different port:**
```bash
python3 -m uvicorn app.main:app --reload --port 8001
```

**Solution 2 - Kill the process using port 8000:**
```bash
# Find the process
lsof -i :8000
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

### Issue 6: "OpenAI API key not configured"

**Problem:** OpenAI API key is missing or invalid.

**Solution:**
1. Check your `.env` file:
```bash
cat backend/.env | grep OPENAI_API_KEY
```

2. Add your API key:
```bash
OPENAI_API_KEY="sk-your-actual-api-key-here"
```

3. Restart the server.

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

### Issue 10: "Cannot find module 'openai'"

**Problem:** OpenAI SDK not installed.

**Solution:**
```bash
cd backend
pip install openai
```

## Verification Steps

### 1. Check Python Version
```bash
python3 --version
# Should be 3.12 or higher
```

### 2. Check Installed Packages
```bash
cd backend
pip list | grep -E "fastapi|uvicorn|openai"
```

### 3. Test Server Connection
```bash
# After starting the server
curl http://localhost:8000/health
```

### 4. Check API Documentation
Open in browser: http://localhost:8000/docs

### 5. Test OpenAI Integration
```bash
cd backend
python3 test_openai_api.py
```

## Environment Setup Checklist

- [ ] Python 3.12+ installed
- [ ] Virtual environment created (optional but recommended)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file configured with all required variables
- [ ] PostgreSQL running (if using database features)
- [ ] OpenAI API key added to `.env`
- [ ] Port 8000 available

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
curl http://localhost:8000/health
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

1. Visit http://localhost:8000/docs for API documentation
2. Test the OpenAI endpoints at `/api/v1/analysis/`
3. Review the [OpenAI Integration Guide](../docs/OPENAI_INTEGRATION.md)
4. Start building your frontend integration

---

**Last Updated:** 2026-05-16  
**Maintained by:** Healthcare AI Team