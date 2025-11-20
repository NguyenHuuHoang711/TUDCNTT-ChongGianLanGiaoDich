#!/bin/bash
# Quick start commands for the Fraud Detection Dashboard

echo "🚀 Fraud Detection Dashboard - Quick Start"
echo "=========================================="
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8 or later."
    exit 1
fi

echo "1️⃣  Installing dependencies..."
pip install -r requirements.txt
echo "   ✓ Dependencies installed"
echo ""

echo "2️⃣  Verifying Django setup..."
python3 manage.py check
echo "   ✓ Django setup OK"
echo ""

echo "3️⃣  Starting development server..."
echo ""
echo "   Starting on http://127.0.0.1:8000/"
echo "   ⏱️  First load will take 1-2 minutes to train the model"
echo "   ⏱️  Subsequent loads will be instant (cached)"
echo ""
echo "   Press Ctrl+C to stop"
echo ""

python3 manage.py runserver
