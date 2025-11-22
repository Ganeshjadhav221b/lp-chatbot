#!/bin/bash

# LazyPay Assistant - Quick Start Script
# This script helps you start the entire stack with minimal effort

set -e

echo "╔════════════════════════════════════════════════════════════╗"
echo "║        🚀 LazyPay Assistant - Docker Quick Start         ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed${NC}"
    echo "Please install Docker from: https://www.docker.com/get-started"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed${NC}"
    echo "Please install Docker Compose from: https://docs.docker.com/compose/install/"
    exit 1
fi

echo -e "${GREEN}✓ Docker installed${NC} ($(docker --version))"
echo -e "${GREEN}✓ Docker Compose installed${NC} ($(docker-compose --version))"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running${NC}"
    echo "Please start Docker Desktop and try again"
    exit 1
fi

echo -e "${GREEN}✓ Docker is running${NC}"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠ .env file not found${NC}"
    echo ""
    echo "Creating .env from template..."
    
    if [ -f env.example ]; then
        cp env.example .env
        echo -e "${GREEN}✓ .env file created${NC}"
        echo ""
        echo -e "${YELLOW}⚠ IMPORTANT: Please edit .env file with your actual credentials:${NC}"
        echo "  - AWS_ACCESS_KEY_ID"
        echo "  - AWS_SECRET_ACCESS_KEY"
        echo "  - CONFLUENCE_URL, CONFLUENCE_USERNAME, CONFLUENCE_API_TOKEN"
        echo "  - JIRA_URL, JIRA_USERNAME, JIRA_API_TOKEN"
        echo "  - FLASK_SECRET_KEY, JWT_SECRET_KEY"
        echo ""
        read -p "Press Enter after you've updated the .env file..."
    else
        echo -e "${RED}❌ env.example template not found${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✓ .env file exists${NC}"
fi
echo ""

# Check for required environment variables
if ! grep -q "AWS_ACCESS_KEY_ID=your-aws-access-key-id" .env; then
    echo -e "${GREEN}✓ Environment variables configured${NC}"
else
    echo -e "${YELLOW}⚠ Please update .env with your actual credentials${NC}"
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi
echo ""

# Check available disk space
available_space=$(df -h . | awk 'NR==2 {print $4}')
echo "Available disk space: $available_space"
echo ""

# Stop any existing containers
echo "Checking for existing containers..."
if docker-compose ps | grep -q "Up"; then
    echo -e "${YELLOW}Stopping existing containers...${NC}"
    docker-compose down
    echo -e "${GREEN}✓ Containers stopped${NC}"
fi
echo ""

# Start services
echo "════════════════════════════════════════════════════════════"
echo "Starting services... This may take a few minutes."
echo "════════════════════════════════════════════════════════════"
echo ""

docker-compose up -d

echo ""
echo "════════════════════════════════════════════════════════════"
echo "Waiting for services to be healthy..."
echo "════════════════════════════════════════════════════════════"
echo ""

# Wait for services to be healthy
max_attempts=60
attempt=0

while [ $attempt -lt $max_attempts ]; do
    attempt=$((attempt + 1))
    
    # Check MySQL
    mysql_status=$(docker-compose ps mysql | grep "healthy" || echo "not_healthy")
    if [[ $mysql_status == *"healthy"* ]]; then
        mysql_ready="✓"
    else
        mysql_ready="..."
    fi
    
    # Check Elasticsearch
    es_status=$(docker-compose ps elasticsearch | grep "healthy" || echo "not_healthy")
    if [[ $es_status == *"healthy"* ]]; then
        es_ready="✓"
    else
        es_ready="..."
    fi
    
    # Check Kibana
    kibana_status=$(docker-compose ps kibana | grep "healthy" || echo "not_healthy")
    if [[ $kibana_status == *"healthy"* ]]; then
        kibana_ready="✓"
    else
        kibana_ready="..."
    fi
    
    # Check LazyPay App
    app_status=$(docker-compose ps lazypay_app | grep "healthy" || echo "not_healthy")
    if [[ $app_status == *"healthy"* ]]; then
        app_ready="✓"
    else
        app_ready="..."
    fi
    
    # Print status
    echo -ne "\r${BLUE}MySQL: $mysql_ready  |  Elasticsearch: $es_ready  |  Kibana: $kibana_ready  |  LazyPay App: $app_ready${NC}  (Attempt $attempt/$max_attempts)"
    
    # Check if all are ready
    if [[ $mysql_status == *"healthy"* ]] && [[ $es_status == *"healthy"* ]] && [[ $kibana_status == *"healthy"* ]] && [[ $app_status == *"healthy"* ]]; then
        echo ""
        echo ""
        break
    fi
    
    sleep 2
done

echo ""

# Final health check
if ! curl -s http://localhost:5001/health > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠ Application may still be initializing...${NC}"
    echo "Please wait a few more seconds and try accessing http://localhost:5001"
    echo ""
    echo "To view logs, run: docker-compose logs -f lazypay_app"
else
    echo -e "${GREEN}✓ All services are healthy!${NC}"
fi

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                  🎉 Setup Complete!                       ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo -e "${GREEN}LazyPay Assistant is running!${NC}"
echo ""
echo "🌐 Access the application:"
echo "   └─ Main App:        ${BLUE}http://localhost:5001${NC}"
echo "   └─ Kibana (Logs):   ${BLUE}http://localhost:5601${NC}"
echo "   └─ Elasticsearch:   ${BLUE}http://localhost:9200${NC}"
echo ""
echo "🔑 Default login credentials:"
echo "   └─ Mobile:    9876543210"
echo "   └─ Password:  password123"
echo ""
echo "📊 View logs:"
echo "   └─ All services:    docker-compose logs -f"
echo "   └─ Application:     docker-compose logs -f lazypay_app"
echo ""
echo "🛑 Stop services:"
echo "   └─ Stop:            docker-compose stop"
echo "   └─ Stop & remove:   docker-compose down"
echo ""
echo "📚 For more info, see: DOCKER_README.md"
echo ""

