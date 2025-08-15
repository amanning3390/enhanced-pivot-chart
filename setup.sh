#!/bin/bash
# Enhanced Pivot Chart System - Quick Setup Script

echo "🚀 Enhanced Pivot Chart System - Quick Setup"
echo "============================================="

# Check Python version
echo "📋 Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python 3 is required but not found. Please install Python 3.8 or higher."
    exit 1
fi

# Create virtual environment
echo "🔧 Creating virtual environment..."
python3 -m venv chart_env

if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment. Please install python3-venv:"
    echo "   Ubuntu/Debian: sudo apt install python3-venv"
    echo "   macOS: brew install python"
    exit 1
fi

# Activate virtual environment
echo "⚡ Activating virtual environment..."
source chart_env/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies. Please check your internet connection."
    exit 1
fi

# Test installation
echo "🧪 Testing installation..."
python3 -c "import numpy, pandas, matplotlib, requests, pytz; print('✅ All dependencies installed successfully!')"

if [ $? -ne 0 ]; then
    echo "❌ Installation test failed. Please check the error messages above."
    exit 1
fi

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "📊 Quick Start:"
echo "   source chart_env/bin/activate"
echo "   python3 eth_pivot_map.py --pair ETHUSDT --days 90"
echo ""
echo "📚 For more information, see:"
echo "   - README.md for overview and examples"
echo "   - USAGE_GUIDE.txt for comprehensive documentation"
echo ""
echo "Happy charting! 📈✨"