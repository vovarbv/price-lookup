#!/bin/bash
# Setup script for Universal Price Lookup Tool
# Alternative to Makefile for systems without 'make'

set -e  # Exit on error

echo "============================================"
echo "Universal Price Lookup Tool - Setup"
echo "============================================"
echo ""

# Detect Python command
if command -v python3 &> /dev/null; then
    PYTHON="python3"
elif command -v python &> /dev/null; then
    PYTHON="python"
else
    echo "❌ Error: Python not found"
    echo "Please install Python 3.9 or higher"
    exit 1
fi

echo "✓ Found Python: $PYTHON ($($PYTHON --version))"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if ! $PYTHON -m venv venv 2>/dev/null; then
    echo ""
    echo "❌ Error: Failed to create virtual environment"
    echo ""
    echo "You may need to install python3-venv:"
    echo "  Ubuntu/Debian: sudo apt install python3-venv"
    echo "  Fedora/RHEL:   sudo dnf install python3-virtualenv"
    echo ""
    exit 1
fi

echo "✓ Virtual environment created"
echo ""

# Determine activation script path
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    VENV_ACTIVATE="venv/Scripts/activate"
    VENV_PIP="venv/Scripts/pip"
else
    VENV_ACTIVATE="venv/bin/activate"
    VENV_PIP="venv/bin/pip"
fi

# Upgrade pip
echo "Upgrading pip..."
$VENV_PIP install --upgrade pip --quiet
echo "✓ Pip upgraded"
echo ""

# Install dependencies
echo "Installing dependencies..."
$VENV_PIP install -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Setup .env file
echo "Setting up environment file..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ Created .env from .env.example"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your API keys:"
    echo "   - OPENROUTER_API_KEY (get from https://openrouter.ai/keys)"
    echo "   - LLAMA_CLOUD_API_KEY (get from https://cloud.llamaindex.ai/)"
else
    echo "✓ .env already exists (skipping)"
fi

echo ""
echo "============================================"
echo "✅ Setup complete!"
echo "============================================"
echo ""
echo "Next steps:"
echo "  1. Edit .env and add your API keys"
echo "  2. Activate virtual environment:"
echo "     source $VENV_ACTIVATE"
echo "  3. Run a test query:"
echo "     python cli.py 'FedEx 2Day, Zone 5, 3 lb' FedEx_Standard_List_Rates_2025.pdf"
echo ""
