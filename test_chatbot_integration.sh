#!/bin/bash
# Test script for Chatbot + LazyPay Agent Integration

echo "================================================================================"
echo "🧪 TESTING CHATBOT + LAZYPAY AGENT INTEGRATION"
echo "================================================================================"
echo ""

# Set base directory
BASE_DIR="/Users/sahil.jindal/Documents/hackathon/hackathon-humblers"
cd "$BASE_DIR"

# Test 1: Check if all MCP config files exist
echo "1️⃣  Checking MCP Configuration Files..."
echo ""

configs=(
    "confluence-mcp-server/mcp.json"
    "mysql-mcp-server/mcp.json"
    "elastic/mcp.json"
    "jira-mcp-server/mcp.json"
)

all_exist=true
for config in "${configs[@]}"; do
    if [ -f "$config" ]; then
        echo "   ✅ $config exists"
    else
        echo "   ❌ $config NOT FOUND"
        all_exist=false
    fi
done

echo ""

if [ "$all_exist" = false ]; then
    echo "❌ Some MCP configs are missing!"
    exit 1
fi

# Test 2: Check if chatbot app.py exists
echo "2️⃣  Checking Chatbot Files..."
echo ""

if [ -f "chatbot/app.py" ]; then
    echo "   ✅ chatbot/app.py exists"
else
    echo "   ❌ chatbot/app.py NOT FOUND"
    exit 1
fi

if [ -f "chatbot/auth.py" ]; then
    echo "   ✅ chatbot/auth.py exists"
else
    echo "   ❌ chatbot/auth.py NOT FOUND"
    exit 1
fi

echo ""

# Test 3: Check Python imports
echo "3️⃣  Testing Python Imports..."
echo ""

python3 -c "
import sys
sys.path.insert(0, '$BASE_DIR')
try:
    from strands import Agent, tool
    from strands.models import BedrockModel
    from strands.tools.mcp import MCPClient
    from mcp import stdio_client, StdioServerParameters
    print('   ✅ All Strands imports successful')
except ImportError as e:
    print(f'   ❌ Import error: {e}')
    sys.exit(1)

try:
    from flask import Flask
    from flask_cors import CORS
    print('   ✅ Flask imports successful')
except ImportError as e:
    print(f'   ❌ Import error: {e}')
    sys.exit(1)

try:
    import mysql.connector
    print('   ✅ MySQL connector import successful')
except ImportError as e:
    print(f'   ❌ Import error: {e}')
    sys.exit(1)

try:
    from jira import JIRA
    print('   ✅ Jira import successful')
except ImportError as e:
    print(f'   ❌ Import error: {e}')
    sys.exit(1)
"

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Python import test failed!"
    echo "Run: pip3 install flask flask-cors strands-agents mcp boto3 mysql-connector-python jira"
    exit 1
fi

echo ""

# Test 4: Verify AWS credentials
echo "4️⃣  Checking AWS Credentials..."
echo ""

if aws sts get-caller-identity &> /dev/null; then
    echo "   ✅ AWS credentials configured"
else
    echo "   ❌ AWS credentials not configured"
    echo "   Run: aws configure"
    exit 1
fi

echo ""

# Test 5: Check MySQL connection
echo "5️⃣  Testing MySQL Connection..."
echo ""

cd mysql-mcp-server
if python3 test_connection.py 2>&1 | grep -q "Connected to MySQL"; then
    echo "   ✅ MySQL connection successful"
else
    echo "   ⚠️  MySQL connection failed (optional)"
fi
cd ..

echo ""

# Test 6: Check Jira connection
echo "6️⃣  Testing Jira Connection..."
echo ""

cd jira-mcp-server
if python3 test_ticket.py 2>&1 | grep -q "Connected to Jira"; then
    echo "   ✅ Jira connection successful"
else
    echo "   ⚠️  Jira connection failed (optional)"
fi
cd ..

echo ""

# Test 7: Syntax check chatbot/app.py
echo "7️⃣  Checking Chatbot Syntax..."
echo ""

python3 -m py_compile chatbot/app.py 2>&1

if [ $? -eq 0 ]; then
    echo "   ✅ Chatbot syntax is valid"
else
    echo "   ❌ Chatbot syntax errors found"
    exit 1
fi

echo ""

# Summary
echo "================================================================================"
echo "✅ ALL TESTS PASSED!"
echo "================================================================================"
echo ""
echo "🚀 Ready to start the chatbot:"
echo ""
echo "   cd chatbot"
echo "   python3 app.py"
echo ""
echo "   Then open: http://localhost:5000"
echo ""
echo "================================================================================"

