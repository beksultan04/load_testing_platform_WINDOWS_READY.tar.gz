#!/bin/bash

# Load Testing Platform - Quick Start Script

echo "======================================"
echo "Load Testing Platform - Quick Start"
echo "======================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install/Update dependencies
echo "Installing dependencies..."
pip install -r requirements.txt --quiet

# Install Playwright browsers if not already installed
if [ ! -d "$HOME/.cache/ms-playwright" ]; then
    echo "Installing Playwright browsers..."
    playwright install chromium
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo ""
    echo "⚠️  Warning: .env file not found!"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    
    echo ""
    echo "Please edit .env file and set your configuration."
    echo "You can generate keys using: python utils/generate_keys.py"
    echo ""
    read -p "Press Enter to continue or Ctrl+C to exit..."
fi

# Create necessary directories
echo "Creating directories..."
mkdir -p storage/sessions storage/contexts storage/screenshots data logs

# Start the server
echo ""
echo "======================================"
echo "Starting Load Testing Platform..."
echo "======================================"
echo ""
echo "API will be available at: http://localhost:8000"
echo "Web Interface: Open frontend/index.html in your browser"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python -m app.main
