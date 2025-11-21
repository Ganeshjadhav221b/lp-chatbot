#!/bin/bash
# Setup script for Confluence MCP Server

echo "🚀 Setting up Confluence MCP Server..."

# Check Python version
echo "Checking Python version..."
python3 --version
if [ $? -ne 0 ]; then
    echo "❌ Python 3 is not installed. Please install Python 3.10 or higher."
    exit 1
fi

# Create virtual environment (optional but recommended)
echo ""
echo "Would you like to create a virtual environment? (y/n)"
read -r create_venv

if [ "$create_venv" = "y" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    echo "✅ Virtual environment created and activated"
fi

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi
echo "✅ Dependencies installed"

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p vector_db
echo "✅ Directories created"

# Check AWS credentials
echo ""
echo "Checking AWS credentials..."
aws sts get-caller-identity > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✅ AWS credentials found"
else
    echo "⚠️  AWS credentials not configured. Please run 'aws configure'"
fi

# Configuration
echo ""
echo "📝 Configuration needed:"
echo ""
echo "1. Edit mcp.json with your Confluence credentials:"
echo "   - CONFLUENCE_URL: Your Confluence instance URL"
echo "   - CONFLUENCE_USERNAME: Your email"
echo "   - CONFLUENCE_API_TOKEN: Your API token (from Atlassian)"
echo "   - CONFLUENCE_SPACES: Comma-separated list of space keys"
echo ""
echo "2. Ensure AWS credentials are configured:"
echo "   - Run: aws configure"
echo "   - Region should be: ap-south-1 (Mumbai)"
echo ""
echo "3. Enable Bedrock models in AWS Console:"
echo "   - Amazon Titan Embeddings V2"
echo "   - Claude 3.5 Sonnet"
echo ""

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Configure mcp.json with your credentials"
echo "2. Run: python client.py index SPACE_KEY    (to index a space)"
echo "3. Run: python client.py                     (to start interactive mode)"
echo ""


