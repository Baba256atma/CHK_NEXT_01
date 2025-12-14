#!/bin/bash

# Navigate to backend root directory
cd "$(dirname "$0")"

# Create virtual environment if missing
if [ ! -d ".venv" ]; then
  echo "⚠️  No .venv found. Creating virtual environment..."
  python3 -m venv .venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source .venv/bin/activate

# Install backend dependencies (if not installed)
echo "📦 Installing dependencies if needed..."
pip install -q fastapi uvicorn pydantic

# Start the Chakra backend server
echo "🚀 Starting Chakra Backend on http://127.0.0.1:8000 ..."
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000