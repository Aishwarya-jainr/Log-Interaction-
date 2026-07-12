#!/bin/bash
# Start the FastAPI backend from the project root

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check .env exists
if [ ! -f "backend/.env" ]; then
  echo "❌ Missing backend/.env — copying from .env.example"
  cp backend/.env.example backend/.env
fi

# Check API key
GROQ_KEY=$(grep GROQ_API_KEY backend/.env | cut -d= -f2 | tr -d ' ')
if [ "$GROQ_KEY" = "your_groq_api_key_here" ] || [ -z "$GROQ_KEY" ]; then
  echo "❌ ERROR: Please set your GROQ_API_KEY in backend/.env"
  echo "   Get a free key at: https://console.groq.com"
  exit 1
fi

# Activate venv
if [ -d "venv" ]; then
  source venv/bin/activate
  echo "✅ Virtual environment activated"
else
  echo "❌ No venv found. Run: python3 -m venv venv && source venv/bin/activate && pip install -r backend/requirements.txt"
  exit 1
fi

echo ""
echo "🚀 Starting PharmaFlow CRM Backend..."
echo "📖 API Docs:  http://localhost:8000/docs"
echo "🌐 Frontend:  http://localhost:5173  (run 'npm run dev' in frontend/)"
echo ""

# Run from project root so 'backend' is importable as a Python package
PYTHONPATH="$SCRIPT_DIR" uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
