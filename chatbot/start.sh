#!/bin/bash

# MySQL Chatbot - Startup Script

echo "🚀 Starting MySQL Chatbot Service..."
echo ""

# Check if port 5001 is already in use
if lsof -Pi :5001 -sTCP:LISTEN -t >/dev/null ; then
    echo "⚠️  Port 5001 is already in use"
    echo "   Killing existing process..."
    lsof -ti:5001 | xargs kill -9
    sleep 2
fi

# Navigate to chatbot directory
cd "$(dirname "$0")"

# Check if virtual environment exists for mysql-mcp-server
if [ -d "../mysql-mcp-server/venv" ]; then
    echo "✓ Found MySQL MCP Server virtual environment"
else
    echo "❌ MySQL MCP Server virtual environment not found"
    echo "   Please set up mysql-mcp-server first"
    exit 1
fi

# Install requirements if needed
if ! python -c "import flask" 2>/dev/null; then
    echo "📦 Installing Flask requirements..."
    pip install -r requirements.txt
fi

echo ""
echo "═══════════════════════════════════════════════════════════"
echo "  MySQL Chatbot Service"
echo "═══════════════════════════════════════════════════════════"
echo ""
echo "  🌐 URL: http://localhost:5001"
echo "  📊 Database: lazypay (134 tables)"
echo "  💾 Memory: MySQL Database (Persistent)"
echo "  🤖 AI Models:"
echo "     • Claude Sonnet 4 (Reasoning)"
echo "     • Claude Haiku (SQL Generation)"
echo "     • Nova Lite (Responses)"
echo ""
echo "═══════════════════════════════════════════════════════════"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Activate virtual environment and start the Flask app
source ../mysql-mcp-server/venv/bin/activate
python app.py

