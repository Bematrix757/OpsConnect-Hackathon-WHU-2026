#!/bin/bash
# FieldReport Backend — quick start script
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$REPO_ROOT"

echo "📦 Installing dependencies..."
pip install -r backend/requirements.txt -q

echo "🚀 Starting FieldReport backend on http://localhost:8000"
echo "📋 API docs: http://localhost:8000/docs"
echo "Press Ctrl+C to stop"
echo ""

python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
