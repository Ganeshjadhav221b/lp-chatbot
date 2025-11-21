#!/bin/bash

echo "=========================================="
echo "Screen Analyzer Setup"
echo "=========================================="
echo ""

# Check Python
echo "Checking Python..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python 3 not found"
    exit 1
fi

echo "✅ Python 3 found"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip3 install --break-system-packages -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo "✅ Dependencies installed"
echo ""

echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Usage:"
echo ""
echo "1. Quick screenshot analysis:"
echo "   python3 analyze.py"
echo ""
echo "2. Quick file analysis:"
echo "   python3 analyze.py /path/to/image.png"
echo ""
echo "3. Interactive mode (choose screenshot or file):"
echo "   python3 client.py"
echo ""
echo "Supported formats: PNG, JPG, JPEG, GIF, BMP, WEBP"
echo ""
echo "Make sure your AWS credentials are configured!"
echo ""

