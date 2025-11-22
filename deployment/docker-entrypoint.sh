#!/bin/bash
set -e

echo "========================================="
echo "LazyPay Assistant - Starting Setup"
echo "========================================="

# Wait for MySQL to be ready
echo "Waiting for MySQL to be ready..."
while ! nc -z ${DB_HOST:-mysql} ${DB_PORT:-3306}; do
  sleep 1
done
echo "✓ MySQL is ready"

# Wait for Elasticsearch to be ready
echo "Waiting for Elasticsearch to be ready..."
while ! curl -s http://${ELASTIC_HOST:-elasticsearch}:${ELASTIC_PORT:-9200}/_cluster/health > /dev/null; do
  sleep 2
done
echo "✓ Elasticsearch is ready"

# Setup MySQL database and tables
echo "Setting up MySQL database..."
cd /app/hackathon-humblers/mysql-mcp-server
python3 setup_database.py || echo "Database setup skipped (may already exist)"
cd /app

# Setup chat tables
echo "Setting up chat tables..."
cd /app/hackathon-humblers/chatbot
python3 setup_chat_db.py || echo "Chat tables setup skipped (may already exist)"
cd /app

# Create default user if not exists
echo "Creating default test user..."
cd /app/hackathon-humblers
python3 create_user.py || echo "User creation skipped"
cd /app

# Generate sample logs for Elasticsearch
echo "Generating sample logs for Elasticsearch..."
cd /app/hackathon-humblers/elastic
python3 log_generator.py || echo "Log generation skipped"
cd /app

# Index Confluence pages (if credentials are provided)
if [ ! -z "$CONFLUENCE_URL" ] && [ "$CONFLUENCE_URL" != "https://your-confluence-url.atlassian.net" ]; then
    echo "Indexing Confluence pages..."
    cd /app/hackathon-humblers/confluence-mcp-server
    python3 index_pages.py || echo "Confluence indexing skipped"
    cd /app
else
    echo "⚠ Confluence credentials not provided, skipping indexing"
fi

echo "========================================="
echo "✓ Setup complete!"
echo "========================================="
echo ""
echo "Starting LazyPay Assistant..."
echo "Access the application at: http://localhost:5001"
echo ""
echo "Default login credentials:"
echo "  Mobile: 9876543210"
echo "  Password: password123"
echo ""
echo "Other services:"
echo "  - Kibana: http://localhost:5601"
echo "  - Elasticsearch: http://localhost:9200"
echo "  - MySQL: localhost:3306"
echo ""
echo "========================================="

# Start the Flask application
cd /app/hackathon-humblers/chatbot
exec python3 app.py

