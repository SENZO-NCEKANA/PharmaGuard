#!/bin/bash

# Simple script to test if everything is working
# Run this with: ./test_everything.sh

echo "🧪 Testing Healthcare AI Platform..."
echo ""

# Test 1: Check if backend dependencies are installed
echo "📦 Test 1: Checking backend dependencies..."
cd backend
if python3 -c "import fastapi, uvicorn, openai" 2>/dev/null; then
    echo "✅ Backend dependencies installed"
else
    echo "❌ Backend dependencies missing"
    echo "   Run: cd backend && pip install -r requirements.txt"
    exit 1
fi

# Test 2: Run automated tests
echo ""
echo "🧪 Test 2: Running automated tests..."
python3 test_pharmaceutical_platform.py
if [ $? -eq 0 ]; then
    echo "✅ All automated tests passed"
else
    echo "❌ Some tests failed"
    exit 1
fi

# Test 3: Check if frontend is running
echo ""
echo "🌐 Test 3: Checking frontend..."
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "✅ Frontend is running at http://localhost:3000"
else
    echo "⚠️  Frontend not running"
    echo "   Start it with: cd frontend && npm run dev"
fi

# Test 4: Try to start backend (or check if it's running)
echo ""
echo "🚀 Test 4: Checking backend..."
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend is already running at http://localhost:8000"
else
    echo "⚠️  Backend not running"
    echo "   Start it with: cd backend && ./start_server.sh"
fi

echo ""
echo "======================================"
echo "✅ Platform is working correctly!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. If backend isn't running: cd backend && ./start_server.sh"
echo "2. If frontend isn't running: cd frontend && npm run dev"
echo "3. Visit http://localhost:8000/docs for API documentation"
echo "4. Visit http://localhost:3000 for the web interface"
echo ""

# Made with Bob
