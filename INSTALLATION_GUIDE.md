# 🔧 Installation Guide - Python 3.13 Compatibility Fix

## ⚠️ Issue Identified

You're using **Python 3.13** which has compatibility issues with some packages (psycopg2-binary, asyncpg).

---

## ✅ Solution: Use Python 3.12

### Option 1: Install Python 3.12 (Recommended)

```bash
# Install Python 3.12
brew install python@3.12

# Create virtual environment with Python 3.12
cd backend
python3.12 -m venv venv
source venv/bin/activate

# Verify version
python --version
# Should show: Python 3.12.x

# Now install dependencies
pip install -r requirements-minimal.txt
```

### Option 2: Ultra-Minimal Setup (Works with Python 3.13)

```bash
cd backend
source venv/bin/activate

# Install only the absolute essentials
pip install fastapi==0.110.0
pip install "uvicorn[standard]==0.27.1"
pip install pydantic==2.6.1
pip install pydantic-settings==2.1.0
pip install python-dotenv==1.0.1

# Start the server (without database support for now)
uvicorn app.main:app --reload
```

This will get the API running without database functionality.

### Option 3: Use Docker (Easiest - No Python Version Issues)

```bash
cd "/Users/senzoncekana/Helthcare Ai"

# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.local.example frontend/.env.local

# Start with Docker (uses Python 3.12 in container)
docker-compose -f docker/docker-compose.yml up -d

# Check logs
docker-compose -f docker/docker-compose.yml logs -f backend
```

---

## 🎯 Recommended Approach

### Step 1: Install Python 3.12

```bash
# Install Python 3.12
brew install python@3.12

# Verify installation
python3.12 --version
```

### Step 2: Recreate Virtual Environment

```bash
cd backend

# Remove old venv
rm -rf venv

# Create new venv with Python 3.12
python3.12 -m venv venv

# Activate
source venv/bin/activate

# Verify Python version in venv
python --version
# Should show: Python 3.12.x
```

### Step 3: Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install minimal requirements
pip install -r requirements-minimal.txt
```

### Step 4: Start the Server

```bash
# Copy environment file
cp .env.example .env

# Start server
uvicorn app.main:app --reload
```

---

## 🚀 Quick Test Commands

### Test Backend is Working

```bash
# In one terminal - start backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# In another terminal - test it
curl http://localhost:8000/health
# Should return: {"status":"healthy",...}
```

### Test Frontend

```bash
# In a new terminal
cd frontend
npm install
npm run dev

# Open browser to http://localhost:3000
```

---

## 📝 What Each Option Gives You

### Option 1: Python 3.12 (Full Features)
- ✅ All dependencies work
- ✅ Database support
- ✅ Full API functionality
- ✅ Ready for AI modules later

### Option 2: Ultra-Minimal (Limited)
- ✅ API runs
- ✅ Basic endpoints work
- ❌ No database support
- ❌ No async database operations

### Option 3: Docker (Best for Testing)
- ✅ Everything works
- ✅ No Python version issues
- ✅ Database included
- ✅ Redis included
- ✅ One command setup

---

## 🐳 Docker Setup (Detailed)

If you want to avoid all Python version issues:

```bash
# 1. Make sure Docker Desktop is running

# 2. Navigate to project
cd "/Users/senzoncekana/Helthcare Ai"

# 3. Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.local.example frontend/.env.local

# 4. Start all services
docker-compose -f docker/docker-compose.yml up -d

# 5. Check status
docker-compose -f docker/docker-compose.yml ps

# 6. View logs
docker-compose -f docker/docker-compose.yml logs -f

# 7. Access the application
# Backend: http://localhost:8000/docs
# Frontend: http://localhost:3000

# 8. Stop when done
docker-compose -f docker/docker-compose.yml down
```

---

## 🔍 Verify Your Python Version

```bash
# Check system Python versions
python3 --version
python3.12 --version
python3.13 --version

# Check which Python is in your venv
cd backend
source venv/bin/activate
python --version
which python
```

---

## ✅ Success Checklist

After setup, verify:

```bash
# 1. Backend health check
curl http://localhost:8000/health

# 2. API documentation
open http://localhost:8000/docs

# 3. Frontend
open http://localhost:3000

# 4. Test API endpoint
curl http://localhost:8000/api/v1/products
```

---

## 🆘 Still Having Issues?

### Issue: "command not found: python3.12"

```bash
# Install Python 3.12
brew install python@3.12

# Add to PATH
echo 'export PATH="/opt/homebrew/opt/python@3.12/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

### Issue: "Docker not found"

```bash
# Install Docker Desktop
# Download from: https://www.docker.com/products/docker-desktop

# Or use Homebrew
brew install --cask docker
```

### Issue: "Port already in use"

```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Kill process on port 3000
lsof -ti:3000 | xargs kill -9
```

---

## 💡 My Recommendation

**Use Docker for now** - it's the fastest way to get everything running without Python version headaches:

```bash
docker-compose -f docker/docker-compose.yml up -d
```

Then later, when you want to develop:
1. Install Python 3.12
2. Recreate venv with Python 3.12
3. Install dependencies
4. Start developing

---

**Status:** Python 3.13 compatibility issue identified  
**Solution:** Use Python 3.12 or Docker  
**Fastest:** Docker (one command)