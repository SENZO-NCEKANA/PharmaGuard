# 🔧 Setup Issues & Fixes

## Issues You Encountered

Based on your error messages, here are the problems and solutions:

---

## Issue 1: psycopg2-binary Build Failure

**Error:**
```
ERROR: Failed to build 'psycopg2-binary' when getting requirements to build wheel
```

**Cause:** Missing PostgreSQL development libraries on macOS.

**Solution:**

### Option A: Install PostgreSQL with Homebrew (Recommended)
```bash
# Install PostgreSQL (includes development libraries)
brew install postgresql@15

# Add to PATH
echo 'export PATH="/opt/homebrew/opt/postgresql@15/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc

# Now install Python dependencies
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

### Option B: Use psycopg2-binary alternative
```bash
# Edit backend/requirements.txt
# Replace: psycopg2-binary==2.9.9
# With: psycopg[binary]==3.1.18

cd backend
source venv/bin/activate
pip install -r requirements.txt
```

---

## Issue 2: uvicorn Command Not Found

**Error:**
```
zsh: command not found: uvicorn
```

**Cause:** Virtual environment not activated or uvicorn not installed.

**Solution:**
```bash
cd backend

# Make sure virtual environment is activated
source venv/bin/activate

# You should see (venv) in your prompt
# If not, create it first:
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Verify uvicorn is installed
which uvicorn
# Should show: /Users/senzoncekana/Helthcare Ai/backend/venv/bin/uvicorn
```

---

## Issue 3: Directory Navigation Errors

**Error:**
```
cd: no such file or directory: frontend
```

**Cause:** You're in the wrong directory.

**Solution:**
```bash
# First, find out where you are
pwd

# You should be in: /Users/senzoncekana/Helthcare Ai

# If you're in backend/, go back first
cd ..

# Now go to frontend
cd frontend

# Or use absolute path
cd "/Users/senzoncekana/Helthcare Ai/frontend"
```

---

## Issue 4: npm Looking for package.json in Wrong Place

**Error:**
```
npm error path /Users/senzoncekana/Helthcare Ai/backend/package.json
```

**Cause:** You're running npm commands in the backend directory.

**Solution:**
```bash
# Make sure you're in the frontend directory
cd "/Users/senzoncekana/Helthcare Ai/frontend"

# Verify you're in the right place
ls package.json
# Should show: package.json

# Now run npm commands
npm install
```

---

## Issue 5: Missing .env.local.example

**Error:**
```
cp: .env.local.example: No such file or directory
```

**Cause:** File exists but you're in wrong directory.

**Solution:**
```bash
# Make sure you're in frontend directory
cd "/Users/senzoncekana/Helthcare Ai/frontend"

# Check if file exists
ls -la .env.local.example

# Copy it
cp .env.local.example .env.local
```

---

## ✅ Correct Step-by-Step Setup for macOS

### Step 1: Install System Dependencies

```bash
# Install Homebrew if you don't have it
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install PostgreSQL
brew install postgresql@15

# Install Node.js (if not installed)
brew install node@18

# Start PostgreSQL
brew services start postgresql@15
```

### Step 2: Set Up Database

```bash
# Create database
createdb pharma_db

# Or if that doesn't work:
psql postgres
CREATE DATABASE pharma_db;
\q
```

### Step 3: Set Up Backend

```bash
# Navigate to project root
cd "/Users/senzoncekana/Helthcare Ai"

# Go to backend
cd backend

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env if needed (optional for now)
# nano .env

# Verify uvicorn is installed
which uvicorn
```

### Step 4: Start Backend

```bash
# Make sure you're still in backend/ with venv activated
# You should see (venv) in your prompt

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Note:** This will fail initially because `app.main` doesn't exist yet. That's expected! The structure is ready for implementation.

### Step 5: Set Up Frontend (New Terminal)

```bash
# Navigate to project root
cd "/Users/senzoncekana/Helthcare Ai"

# Go to frontend
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.local.example .env.local

# Start development server
npm run dev
```

**Note:** This will also fail initially because the app structure isn't implemented yet.

---

## 🐳 Alternative: Use Docker (Easiest)

If the manual setup is too complex, use Docker:

```bash
# Navigate to project root
cd "/Users/senzoncekana/Helthcare Ai"

# Make sure Docker Desktop is running

# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.local.example frontend/.env.local

# Start everything
docker-compose -f docker/docker-compose.yml up -d

# Check status
docker-compose -f docker/docker-compose.yml ps

# View logs
docker-compose -f docker/docker-compose.yml logs -f
```

---

## 🔍 Verification Commands

### Check if PostgreSQL is installed
```bash
psql --version
# Should show: psql (PostgreSQL) 15.x
```

### Check if Python virtual environment is activated
```bash
which python
# Should show: /Users/senzoncekana/Helthcare Ai/backend/venv/bin/python
```

### Check if Node.js is installed
```bash
node --version
# Should show: v18.x or v20.x
```

### Check if you're in the right directory
```bash
pwd
# For backend work: /Users/senzoncekana/Helthcare Ai/backend
# For frontend work: /Users/senzoncekana/Helthcare Ai/frontend
```

---

## 📝 Complete Working Setup Script for macOS

Save this as `setup.sh` in the project root:

```bash
#!/bin/bash

echo "🚀 Setting up Pharmaceutical Similarity Detection Platform"

# Check if we're in the right directory
if [ ! -f "README.md" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    exit 1
fi

# Install system dependencies
echo "📦 Installing system dependencies..."
brew install postgresql@15 node@18

# Start PostgreSQL
echo "🗄️ Starting PostgreSQL..."
brew services start postgresql@15

# Create database
echo "🗄️ Creating database..."
createdb pharma_db 2>/dev/null || echo "Database already exists"

# Set up backend
echo "🐍 Setting up backend..."
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
cd ..

# Set up frontend
echo "⚛️ Setting up frontend..."
cd frontend
npm install
cp .env.local.example .env.local
cd ..

echo "✅ Setup complete!"
echo ""
echo "To start the backend:"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  uvicorn app.main:app --reload"
echo ""
echo "To start the frontend (in a new terminal):"
echo "  cd frontend"
echo "  npm run dev"
```

Make it executable and run:
```bash
chmod +x setup.sh
./setup.sh
```

---

## 🆘 Still Having Issues?

### Issue: "Permission denied" errors
```bash
# Fix permissions
sudo chown -R $(whoami) "/Users/senzoncekana/Helthcare Ai"
```

### Issue: "Command not found" for brew
```bash
# Install Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Add to PATH (for Apple Silicon Macs)
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zshrc
source ~/.zshrc
```

### Issue: Python version too old
```bash
# Install Python 3.12
brew install python@3.12

# Use it for the virtual environment
python3.12 -m venv venv
```

---

## ⚠️ Important Reminder

**The application code is not implemented yet!** This is just the project structure and configuration. You'll need to implement:

1. Backend API endpoints (`app/main.py`, `app/api/v1/endpoints/*.py`)
2. Database models (`app/models/*.py`)
3. Services (`app/services/*.py`)
4. Frontend pages (`frontend/src/app/**/page.tsx`)
5. Frontend components (`frontend/src/components/**/*.tsx`)

Follow the [IMPLEMENTATION_PLAN.md](./IMPLEMENTATION_PLAN.md) to build the actual application.

---

**Last Updated:** 2026-05-16  
**For:** macOS Setup Issues