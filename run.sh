#!/bin/bash
# Quick start script for Swing Trading Assistant

echo "🚀 Starting Swing Trading Assistant..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt --quiet

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo "📝 Copying sample.env to .env..."
    cp sample.env .env
    echo "✅ Please edit .env with your API keys before running!"
    exit 1
fi

# Initialize database directory
mkdir -p data

# Run the application
echo "🏃 Starting Streamlit app..."
echo ""
echo "👉 Open your browser to: http://localhost:8501"
echo ""

streamlit run app/main.py
