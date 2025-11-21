#!/bin/bash
# LazyPay Agent Launcher Script

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${MAGENTA}========================================${NC}"
echo -e "${MAGENTA}   LazyPay Support Agent Launcher${NC}"
echo -e "${MAGENTA}========================================${NC}"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Error: Python 3 is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Python 3 found${NC}"

# Check if required directories exist
if [ ! -d "confluence-mcp-server" ]; then
    echo -e "${RED}❌ Error: confluence-mcp-server directory not found${NC}"
    exit 1
fi

if [ ! -d "mysql-mcp-server" ]; then
    echo -e "${RED}❌ Error: mysql-mcp-server directory not found${NC}"
    exit 1
fi

echo -e "${GREEN}✅ MCP server directories found${NC}"

# Check if MCP configuration files exist
if [ ! -f "confluence-mcp-server/mcp.json" ]; then
    echo -e "${RED}❌ Error: confluence-mcp-server/mcp.json not found${NC}"
    echo -e "${YELLOW}   Please configure Confluence MCP first${NC}"
    exit 1
fi

if [ ! -f "mysql-mcp-server/mcp.json" ]; then
    echo -e "${RED}❌ Error: mysql-mcp-server/mcp.json not found${NC}"
    echo -e "${YELLOW}   Please configure MySQL MCP first${NC}"
    exit 1
fi

echo -e "${GREEN}✅ MCP configurations found${NC}"

# Check if lazypay_agent.py exists
if [ ! -f "lazypay_agent.py" ]; then
    echo -e "${RED}❌ Error: lazypay_agent.py not found${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Agent script found${NC}"

# Check for required Python packages
echo ""
echo -e "${CYAN}Checking required Python packages...${NC}"

MISSING_PACKAGES=()

if ! python3 -c "import strands" 2>/dev/null; then
    MISSING_PACKAGES+=("strands")
fi

if ! python3 -c "import mcp" 2>/dev/null; then
    MISSING_PACKAGES+=("mcp")
fi

if ! python3 -c "import boto3" 2>/dev/null; then
    MISSING_PACKAGES+=("boto3")
fi

if [ ${#MISSING_PACKAGES[@]} -gt 0 ]; then
    echo -e "${YELLOW}⚠️  Missing packages: ${MISSING_PACKAGES[*]}${NC}"
    echo -e "${CYAN}Installing missing packages...${NC}"
    pip install "${MISSING_PACKAGES[@]}"
    
    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Failed to install required packages${NC}"
        exit 1
    fi
    echo -e "${GREEN}✅ Packages installed successfully${NC}"
else
    echo -e "${GREEN}✅ All required packages are installed${NC}"
fi

# Check AWS credentials
echo ""
echo -e "${CYAN}Checking AWS credentials...${NC}"

if aws sts get-caller-identity &> /dev/null; then
    echo -e "${GREEN}✅ AWS credentials configured${NC}"
else
    echo -e "${YELLOW}⚠️  Warning: AWS credentials not configured or invalid${NC}"
    echo -e "${YELLOW}   The agent requires AWS Bedrock access${NC}"
    echo -e "${YELLOW}   Please run: aws configure${NC}"
fi

# Check if Confluence vector DB is indexed
echo ""
echo -e "${CYAN}Checking Confluence vector database...${NC}"

if [ -d "confluence-mcp-server/vector_db" ] && [ "$(ls -A confluence-mcp-server/vector_db)" ]; then
    echo -e "${GREEN}✅ Confluence vector database exists${NC}"
else
    echo -e "${YELLOW}⚠️  Warning: Confluence vector database may not be indexed${NC}"
    echo -e "${YELLOW}   You may want to index Confluence pages first:${NC}"
    echo -e "${CYAN}   cd confluence-mcp-server && python3 client.py index ALPHA${NC}"
    echo ""
    echo -e "${YELLOW}Continue anyway? (y/n)${NC}"
    read -r response
    if [[ ! "$response" =~ ^[Yy]$ ]]; then
        echo -e "${BLUE}Exiting...${NC}"
        exit 0
    fi
fi

# All checks passed, launch the agent
echo ""
echo -e "${MAGENTA}========================================${NC}"
echo -e "${GREEN}✨ All checks passed! Launching agent...${NC}"
echo -e "${MAGENTA}========================================${NC}"
echo ""

# Run the agent
python3 lazypay_agent.py

# Cleanup and exit message
echo ""
echo -e "${BLUE}Agent terminated. Goodbye! 👋${NC}"

