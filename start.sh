#!/bin/bash

# Quick Start Script for AI Watermark Remover
# This script sets up and runs the application locally

echo "🎬 AI Watermark Remover - Quick Start"
echo "======================================"
echo ""

# Check Python version
echo "📋 Checking Python version..."
python --version

if [ $? -ne 0 ]; then
    echo "❌ Python not found. Please install Python 3.9 or higher."
    exit 1
fi

echo ""
echo "📦 Creating virtual environment..."
python -m venv venv

echo ""
echo "🔧 Activating virtual environment..."
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

echo ""
echo "📥 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "📁 Creating necessary directories..."
mkdir -p uploads outputs static

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 Starting server..."
echo "   Access at: http://localhost:8000"
echo "   API docs at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python main.py
