# 🎯 Getting Started - Step by Step

A beginner-friendly guide to get your Pharmaceutical Similarity Detection Platform running.

---

## ⚠️ Important First Step

**This is currently a project template.** The actual application code needs to be implemented. However, you can set up the development environment and verify everything works.

---

## 🚦 Choose Your Path

### 🟢 Beginner Path: Docker (5 minutes)
**Best for:** Quick setup, testing, demos  
**Requirements:** Docker Desktop only

### 🟡 Intermediate Path: Manual Setup (15 minutes)
**Best for:** Learning, customization  
**Requirements:** Python, Node.js, PostgreSQL

### 🔴 Advanced Path: Development Mode (20 minutes)
**Best for:** Active development, debugging  
**Requirements:** All tools, multiple terminals

---

## 🟢 BEGINNER PATH: Docker Setup

### Step 1: Install Docker Desktop
Download and install from: https://www.docker.com/products/docker-desktop

### Step 2: Open Terminal
```bash
# Navigate to project directory
cd "Helthcare Ai"
```

### Step 3: Copy Environment Files
```bash
# Copy backend environment
cp backend/.env.example backend/.env

# Copy frontend environment
cp frontend/.env.local.example frontend/.env.local
```

### Step 4: Start Everything
```bash
docker-compose -f docker/docker-compose.yml up -d
```

### Step 5: Wait for Services to Start (2-3 minutes)
```bash
# Check status
docker-compose -f docker/docker-compose.yml ps
```

### Step 6: Open Your Browser
- Frontend: http://localhost:3000
- Backend API Docs: http://localhost:8000/docs

### Step 7: Stop When Done
```bash
docker-compose -f docker/docker-compose.yml down
```

✅ **Done! That's it for Docker setup.**

---

## 🟡 INTERMEDIATE PATH: Manual Setup

### Prerequisites Check
```bash
# Check Python version (need 3.12+)
python --version

# Check Node.js version (need 18+)
node --version

# Check PostgreSQL (need 15+)
psql --version
```

### Part A: Database Setup (5 minutes)

#### Step 1: Start PostgreSQL
```bash
# macOS
brew services start postgresql@15

# Ubuntu/Debian
sudo systemctl start postgresql

# Windows
# Start from Services or pgAdmin
```

#### Step 2: Create Database
```bash
# Open PostgreSQL
psql -U postgres

# Run these commands:
CREATE DATABASE pharma_db;
CREATE USER pharma_user WITH PASSWORD 'pharma_password';
GRANT ALL PRIVILEGES ON DATABASE pharma_db TO pharma_user;
\q
```

### Part B: Backend Setup (5 minutes)

#### Step 1: Navigate to Backend
```bash
cd backend
```

#### Step 2: Create Virtual Environment
```bash
# Create venv
python -m venv venv

# Activate it
# macOS/Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

#### Step 3: Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### Step 4: Configure Environment
```bash
# Copy environment file
cp .env.example .env

# Edit .env file with your favorite editor
# Make sure DATABASE_URL is correct:
# DATABASE_URL=postgresql://pharma_user:pharma_password@localhost:5432/pharma_db
```

#### Step 5: Start Backend
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Keep this terminal open!**

### Part C: Frontend Setup (5 minutes)

#### Step 1: Open New Terminal
Navigate to frontend directory:
```bash
cd frontend
```

#### Step 2: Install Dependencies
```bash
npm install
```

#### Step 3: Configure Environment
```bash
# Copy environment file
cp .env.local.example .env.local

# Edit .env.local
# Make sure API URL is correct:
# NEXT_PUBLIC_API_URL=http://localhost:8000
```

#### Step 4: Start Frontend
```bash
npm run dev
```

**Keep this terminal open too!**

### Part D: Verify Everything Works

#### Open Your Browser:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs

✅ **Done! You're running manually.**

---

## 🔴 ADVANCED PATH: Development Mode

This is for active development with hot-reloading and debugging.

### Terminal 1: Database
```bash
# Option A: Use Docker for database only
docker run -d \
  --name pharma-postgres \
  -e POSTGRES_USER=pharma_user \
  -e POSTGRES_PASSWORD=pharma_password \
  -e POSTGRES_DB=pharma_db \
  -p 5432:5432 \
  postgres:15-alpine

# Option B: Use local PostgreSQL
brew services start postgresql@15  # macOS
sudo systemctl start postgresql    # Linux
```

### Terminal 2: Redis (Optional)
```bash
# Option A: Docker
docker run -d --name pharma-redis -p 6379:6379 redis:7-alpine

# Option B: Local Redis
redis-server
```

### Terminal 3: Backend
```bash
cd backend
source venv/bin/activate

# Development mode with auto-reload
uvicorn app.main:app --reload --log-level debug

# Or with debugger
python -m debugpy --listen 5678 -m uvicorn app.main:app --reload
```

### Terminal 4: Frontend
```bash
cd frontend

# Development mode
npm run dev

# Or with specific port
PORT=3001 npm run dev
```

### Terminal 5: Tests (Optional)
```bash
cd backend
source venv/bin/activate

# Watch mode for tests
pytest --watch
```

✅ **Done! Full development environment ready.**

---

## 🎨 Visual Verification Checklist

After setup, verify these:

### ✅ Backend Running
```bash
curl http://localhost:8000/health
# Should return: {"status": "ok"} (once implemented)
```

### ✅ Frontend Running
Open browser to: http://localhost:3000
- Should see the application (once implemented)

### ✅ API Documentation
Open browser to: http://localhost:8000/docs
- Should see Swagger UI (once implemented)

### ✅ Database Connected
```bash
psql -U pharma_user -d pharma_db -h localhost
\dt  # List tables (once migrations run)
\q   # Exit
```

### ✅ Redis Connected (if using)
```bash
redis-cli ping
# Should return: PONG
```

---

## 🆘 Common Issues & Quick Fixes

### Issue: "Port already in use"
```bash
# Find what's using the port
# macOS/Linux:
lsof -ti:8000 | xargs kill -9  # Backend
lsof -ti:3000 | xargs kill -9  # Frontend

# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Issue: "Module not found" (Python)
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: "Module not found" (Node)
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Issue: "Database connection failed"
```bash
# Check PostgreSQL is running
pg_isready

# Check credentials in backend/.env
# DATABASE_URL=postgresql://pharma_user:pharma_password@localhost:5432/pharma_db
```

### Issue: "Docker containers won't start"
```bash
# Check Docker is running
docker ps

# Restart Docker Desktop

# View logs
docker-compose -f docker/docker-compose.yml logs

# Rebuild
docker-compose -f docker/docker-compose.yml up --build
```

---

## 📊 What You Should See

### Backend (http://localhost:8000/docs)
Once implemented, you'll see:
- Interactive API documentation
- List of all endpoints
- Try-it-out functionality

### Frontend (http://localhost:3000)
Once implemented, you'll see:
- Dashboard
- Name analysis form
- Packaging upload interface
- Results visualization

### Currently (Template Phase)
You'll see:
- Basic structure
- Configuration files
- Empty modules ready for implementation

---

## 🎯 Next Steps

1. ✅ **Verify Setup** - All services running
2. 📖 **Read Documentation** - Understand the architecture
3. 💻 **Start Coding** - Follow implementation plan
4. 🧪 **Write Tests** - Test as you build
5. 🚀 **Deploy** - When ready for production

---

## 📚 Quick Reference

### Start Everything (Docker)
```bash
docker-compose -f docker/docker-compose.yml up -d
```

### Start Backend (Manual)
```bash
cd backend && source venv/bin/activate && uvicorn app.main:app --reload
```

### Start Frontend (Manual)
```bash
cd frontend && npm run dev
```

### Run Tests
```bash
# Backend
cd backend && pytest

# Frontend
cd frontend && npm test
```

### Stop Everything (Docker)
```bash
docker-compose -f docker/docker-compose.yml down
```

---

## 🎓 Learning Resources

- **FastAPI Tutorial:** https://fastapi.tiangolo.com/tutorial/
- **Next.js Tutorial:** https://nextjs.org/learn
- **PostgreSQL Tutorial:** https://www.postgresqltutorial.com/
- **Docker Tutorial:** https://docs.docker.com/get-started/

---

## 💡 Pro Tips

1. **Use Docker for quick testing** - Fastest way to verify setup
2. **Use manual setup for learning** - Understand each component
3. **Use dev mode for coding** - Best for active development
4. **Keep terminals organized** - Label each terminal window
5. **Check logs frequently** - Catch errors early
6. **Commit often** - Save your progress regularly

---

## ✨ You're Ready!

Choose your path above and get started. The project structure is ready for implementation!

**Need help?** Check [QUICKSTART.md](./QUICKSTART.md) for detailed troubleshooting.

---

**Last Updated:** 2026-05-16  
**Version:** 1.0.0  
**Status:** Template Ready for Implementation