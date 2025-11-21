#!/bin/bash

echo "=========================================="
echo "Jira MCP Server Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python 3 found"
echo ""

# Install dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo "✅ Dependencies installed"
echo ""

# Check for Elasticsearch
echo "Checking Elasticsearch connection..."
ES_HOST="${ES_HOST:-http://localhost:9200}"

if curl -s "$ES_HOST" > /dev/null; then
    echo "✅ Elasticsearch is accessible at $ES_HOST"
else
    echo "⚠️  Warning: Elasticsearch not accessible at $ES_HOST"
    echo "   Make sure Elasticsearch is running before using the server"
fi

echo ""

# Configuration
echo "=========================================="
echo "Configuration Required"
echo "=========================================="
echo ""
echo "Please update mcp.json with your credentials:"
echo ""
echo "1. JIRA_SERVER: Your Jira URL"
echo "   Example: https://your-domain.atlassian.net"
echo ""
echo "2. JIRA_EMAIL: Your Jira email"
echo "   Example: your-email@example.com"
echo ""
echo "3. JIRA_API_TOKEN: Your Jira API token"
echo "   Get it from: https://id.atlassian.com/manage-profile/security/api-tokens"
echo ""
echo "4. JIRA_PROJECT_KEY: Your Jira project key"
echo "   Example: DEVOPS, PROJ, etc."
echo ""
echo "5. ES_HOST: Elasticsearch URL (default: http://localhost:9200)"
echo ""
echo "6. ES_INDEX: Elasticsearch index (default: application-logs)"
echo ""

# Check if mcp.json exists
if [ -f "mcp.json" ]; then
    echo "✅ mcp.json file found"
    echo ""
    echo "Current configuration:"
    cat mcp.json | python3 -m json.tool
else
    echo "❌ mcp.json not found"
    exit 1
fi

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next Steps:"
echo ""
echo "1. Update mcp.json with your Jira credentials"
echo "   vi mcp.json"
echo ""
echo "2. Start the MCP server:"
echo "   python3 server.py"
echo ""
echo "3. Or run the interactive client:"
echo "   python3 client.py"
echo ""
echo "4. Test Jira connection:"
echo "   python3 -c 'from jira_client import JiraClient; import os; c = JiraClient(os.getenv(\"JIRA_SERVER\"), os.getenv(\"JIRA_EMAIL\"), os.getenv(\"JIRA_API_TOKEN\")); print(\"✅ Connected\" if c.connect() else \"❌ Failed\")'"
echo ""
echo "For more information, see README.md"
echo ""

