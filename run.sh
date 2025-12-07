#!/bin/bash

# Universal Web Scraper - Setup and Run Script
# This script sets up the environment and starts the server on http://localhost:8000

set -e  # Exit on error

echo "🚀 Universal Web Scraper - Starting Setup"
echo "=========================================="

# Check Python version
echo "📌 Checking Python version..."
python_version=$(python --version 2>&1 | awk '{print $2}')
echo "   Found Python $python_version"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
    echo "   ✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    # Windows (Git Bash)
    source venv/Scripts/activate
else
    # Linux/Mac
    source venv/bin/activate
fi
echo "   ✓ Virtual environment activated"

# Install dependencies
echo "📚 Installing dependencies..."
# Use the venv's python directly to avoid pip upgrade issues
venv/Scripts/python.exe -m pip install --upgrade pip --quiet 2>/dev/null || true
venv/Scripts/python.exe -m pip install -r requirements.txt --quiet
echo "   ✓ Dependencies installed"

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
if ! venv/Scripts/playwright.exe install chromium --quiet 2>/dev/null; then
    echo "   Installing Playwright browsers (this may take a moment)..."
    venv/Scripts/playwright.exe install chromium
fi
echo "   ✓ Playwright browsers ready"

echo ""
echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "🌟 Starting server on http://localhost:8000"
echo "   Press Ctrl+C to stop the server"
echo ""

# Start the server
venv/Scripts/python.exe main.py