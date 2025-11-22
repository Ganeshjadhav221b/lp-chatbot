# LazyPay Assistant - Dockerfile
FROM python:3.13-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    default-libmysqlclient-dev \
    pkg-config \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy all project files
COPY . .

# Install Python dependencies from all services
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r hackathon-humblers/chatbot/requirements.txt && \
    pip install --no-cache-dir -r hackathon-humblers/confluence-mcp-server/requirements.txt && \
    pip install --no-cache-dir -r hackathon-humblers/mysql-mcp-server/requirements.txt && \
    pip install --no-cache-dir -r hackathon-humblers/elastic/requirements.txt && \
    pip install --no-cache-dir -r hackathon-humblers/jira-mcp-server/requirements.txt

# Create necessary directories
RUN mkdir -p hackathon-humblers/confluence-mcp-server/vector_db && \
    mkdir -p logs

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV FLASK_APP=hackathon-humblers/chatbot/app.py
ENV FLASK_ENV=production
ENV PORT=5001

# Expose the Flask app port
EXPOSE 5001

# Make entrypoint script executable
RUN chmod +x docker-entrypoint.sh || echo "Entrypoint script will be created"

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:5001/health || exit 1

# Run the entrypoint script
ENTRYPOINT ["/app/docker-entrypoint.sh"]

