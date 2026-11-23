#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

echo "🚀 PROJECT ORACLE — Launching..."

# Check Python
if ! command -v python3 &> /dev/null; then
  echo "❌ Python 3 not found. Install it and try again."
  exit 1
fi

# Check Node
if ! command -v node &> /dev/null; then
  echo "❌ Node.js not found. Install it and try again."
  exit 1
fi

# Backend setup
echo "📦 Setting up backend..."
cd backend
if [ ! -d "venv" ]; then
  python3 -m venv venv
fi

# Activate venv (cross-platform)
if [ -f "venv/Scripts/activate" ]; then
  source venv/Scripts/activate
else
  source venv/bin/activate
fi

pip install --break-system-packages -q -r requirements-dev.txt

# Check for .env
if [ ! -f ".env" ]; then
  echo "⚠️  Backend .env not found. Copying .env.example..."
  cp .env.example .env
  echo "🔧 Edit backend/.env and set DATABASE_URL, SECRET_KEY, and optional AI keys."
  read -p "Press Enter when ready..."
fi

# Run migrations
echo "🗄️  Running migrations..."
alembic upgrade head

# Frontend setup
echo "📦 Setting up frontend..."
cd ../frontend
if [ ! -d "node_modules" ]; then
  npm install
fi

if [ ! -f ".env" ]; then
  cp .env.example .env
fi

# Launch
echo "✅ Setup complete. Starting services..."
cd ../backend
uvicorn app.main:app --reload --port 8000 &
BACKEND_PID=$!

cd ../frontend
npm run dev &
FRONTEND_PID=$!

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎯 PROJECT ORACLE is running"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "   Backend:   http://localhost:8000"
echo "   Frontend:  http://localhost:5173"
echo "   API docs:  http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo ''; echo '👋 Stopped.'; exit 0" INT
wait
