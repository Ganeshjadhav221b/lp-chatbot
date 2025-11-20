#!/bin/bash

# MySQL MCP Server Demo Script
# This script helps you set up and run the MySQL MCP server

set -e

echo "╔════════════════════════════════════════════════════╗"
echo "║    MySQL MCP Server with AWS Bedrock Demo         ║"
echo "╚════════════════════════════════════════════════════╝"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 is not installed. Please install Python 3.10 or higher.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python 3 found${NC}"

# Check Python version
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${BLUE}  Python version: ${PYTHON_VERSION}${NC}"

# Check if MySQL is installed
if ! command -v mysql &> /dev/null; then
    echo -e "${YELLOW}⚠ MySQL client not found. Make sure MySQL is installed and accessible.${NC}"
else
    echo -e "${GREEN}✓ MySQL found${NC}"
fi

# Check if AWS CLI is configured
if ! command -v aws &> /dev/null; then
    echo -e "${YELLOW}⚠ AWS CLI not found. Make sure AWS credentials are configured.${NC}"
else
    echo -e "${GREEN}✓ AWS CLI found${NC}"
    if aws sts get-caller-identity &> /dev/null; then
        echo -e "${GREEN}✓ AWS credentials configured${NC}"
    else
        echo -e "${YELLOW}⚠ AWS credentials not configured properly${NC}"
    fi
fi

echo ""
echo "════════════════════════════════════════════════════"
echo "Installation Options:"
echo "════════════════════════════════════════════════════"
echo "1. Install dependencies"
echo "2. Setup sample database"
echo "3. Run MCP client"
echo "4. Test MCP server only"
echo "5. View configuration"
echo "6. Exit"
echo ""

read -p "Select an option (1-6): " option

case $option in
    1)
        echo -e "\n${BLUE}Installing Python dependencies...${NC}"
        pip install -r requirements.txt
        echo -e "${GREEN}✓ Dependencies installed${NC}"
        ;;
    2)
        echo -e "\n${BLUE}Setting up sample database...${NC}"
        echo "Please enter your MySQL credentials:"
        read -p "MySQL Host [localhost]: " MYSQL_HOST
        MYSQL_HOST=${MYSQL_HOST:-localhost}
        
        read -p "MySQL Port [3306]: " MYSQL_PORT
        MYSQL_PORT=${MYSQL_PORT:-3306}
        
        read -p "MySQL User [root]: " MYSQL_USER
        MYSQL_USER=${MYSQL_USER:-root}
        
        read -sp "MySQL Password: " MYSQL_PASSWORD
        echo ""
        
        read -p "Database Name [testdb]: " MYSQL_DATABASE
        MYSQL_DATABASE=${MYSQL_DATABASE:-testdb}
        
        export MYSQL_HOST MYSQL_PORT MYSQL_USER MYSQL_PASSWORD MYSQL_DATABASE
        
        python3 setup_database.py
        
        echo -e "\n${GREEN}✓ Sample database created${NC}"
        echo -e "${YELLOW}Don't forget to update mcp.json with these credentials!${NC}"
        ;;
    3)
        echo -e "\n${BLUE}Starting MCP Client...${NC}"
        echo -e "${YELLOW}Make sure mcp.json is configured with your MySQL credentials${NC}"
        echo ""
        python3 client.py
        ;;
    4)
        echo -e "\n${BLUE}Testing MCP Server...${NC}"
        echo -e "${YELLOW}Make sure environment variables are set:${NC}"
        echo "  export MYSQL_HOST=localhost"
        echo "  export MYSQL_USER=root"
        echo "  export MYSQL_PASSWORD=your_password"
        echo "  export MYSQL_DATABASE=testdb"
        echo ""
        read -p "Press Enter to continue..."
        python3 server.py
        ;;
    5)
        echo -e "\n${BLUE}Current Configuration:${NC}"
        echo ""
        if [ -f mcp.json ]; then
            cat mcp.json
        else
            echo -e "${RED}mcp.json not found${NC}"
        fi
        ;;
    6)
        echo -e "\n${BLUE}Goodbye!${NC}"
        exit 0
        ;;
    *)
        echo -e "${RED}Invalid option${NC}"
        exit 1
        ;;
esac

