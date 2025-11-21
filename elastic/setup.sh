#!/bin/bash

# Elasticsearch Log Analysis System - Setup Script
# This script automates the entire setup process

set -e  # Exit on error

echo "=========================================="
echo "Elasticsearch Log Analysis System Setup"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Step 1: Check prerequisites
echo -e "${BLUE}[1/6] Checking prerequisites...${NC}"

if ! command -v docker &> /dev/null; then
    echo -e "${RED}✗ Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker found${NC}"

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 is not installed. Please install Python 3.9+ first.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python 3 found${NC}"

echo ""

# Step 2: Start Docker containers
echo -e "${BLUE}[2/6] Starting Elasticsearch and Kibana...${NC}"
docker compose up -d

echo -e "${YELLOW}Waiting for services to be healthy (this may take 1-2 minutes)...${NC}"
sleep 10

# Wait for Elasticsearch
for i in {1..30}; do
    if curl -s http://localhost:9200/_cluster/health > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Elasticsearch is ready${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}✗ Elasticsearch failed to start${NC}"
        docker compose logs elasticsearch
        exit 1
    fi
    sleep 2
    echo -n "."
done

# Wait for Kibana
for i in {1..30}; do
    if curl -s http://localhost:5601/api/status > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Kibana is ready${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}✗ Kibana failed to start${NC}"
        docker compose logs kibana
        exit 1
    fi
    sleep 2
    echo -n "."
done

echo ""

# Step 3: Install Python dependencies
echo -e "${BLUE}[3/6] Installing Python dependencies...${NC}"

if command -v pip3 &> /dev/null; then
    pip3 install --break-system-packages -r requirements.txt > /dev/null 2>&1 || \
    pip3 install --user -r requirements.txt > /dev/null 2>&1 || \
    pip3 install -r requirements.txt
    echo -e "${GREEN}✓ Python packages installed${NC}"
else
    echo -e "${RED}✗ pip3 not found${NC}"
    exit 1
fi

echo ""

# Step 4: Generate sample logs
echo -e "${BLUE}[4/6] Generating sample logs...${NC}"
echo -e "${YELLOW}This will generate 50 transactions of historical data...${NC}"

# Create a simple Python script to generate logs
cat > /tmp/generate_logs_temp.py << 'PYEOF'
import sys
sys.path.insert(0, '.')
from log_generator import LogGenerator

try:
    generator = LogGenerator()
    print('Generating batch logs...')
    generator.generate_batch_logs(num_transactions=50, time_range_hours=24)
    print('Done!')
except Exception as e:
    print(f'Note: {e}')
    print('You can run log_generator.py manually later.')
PYEOF

# Run the log generator
python3 /tmp/generate_logs_temp.py || echo -e "${YELLOW}⚠ Log generation skipped (run log_generator.py manually)${NC}"
rm -f /tmp/generate_logs_temp.py

echo -e "${GREEN}✓ Sample log generation attempted${NC}"
echo ""

# Step 5: Verify setup
echo -e "${BLUE}[5/6] Verifying setup...${NC}"

# Check Elasticsearch
ES_COUNT=$(curl -s http://localhost:9200/application-logs/_count | python3 -c "import sys, json; print(json.load(sys.stdin)['count'])" 2>/dev/null || echo "0")
if [ "$ES_COUNT" -gt 0 ]; then
    echo -e "${GREEN}✓ Logs indexed: $ES_COUNT entries${NC}"
else
    echo -e "${YELLOW}⚠ No logs found in index. You may need to run log_generator.py manually.${NC}"
fi

# Check MCP config
if [ -f "mcp.json" ]; then
    echo -e "${GREEN}✓ MCP configuration found${NC}"
else
    echo -e "${RED}✗ MCP configuration missing${NC}"
    exit 1
fi

echo ""

# Step 6: Display summary
echo -e "${BLUE}[6/6] Setup complete!${NC}"
echo ""
echo "=========================================="
echo -e "${GREEN}✓ Setup Successful!${NC}"
echo "=========================================="
echo ""
echo "📊 Elasticsearch: http://localhost:9200"
echo "📈 Kibana: http://localhost:5601"
echo "📝 Logs indexed: $ES_COUNT entries"
echo ""
echo "Next steps:"
echo "1. Run the client:"
echo "   ${YELLOW}python3 client.py${NC}"
echo ""
echo "2. Generate more logs:"
echo "   ${YELLOW}python3 log_generator.py${NC}"
echo ""
echo "3. View logs in Kibana:"
echo "   ${YELLOW}open http://localhost:5601${NC}"
echo ""
echo "For detailed usage, see README.md"
echo ""

