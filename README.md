# 🚀 LazyPay AI Support Platform

**An intelligent, multi-source AI agent platform for LazyPay customer support and operations.**

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue)](https://www.python.org/)
[![AWS Bedrock](https://img.shields.io/badge/AWS-Bedrock-orange)](https://aws.amazon.com/bedrock/)
[![MCP Protocol](https://img.shields.io/badge/Protocol-MCP-green)](https://modelcontextprotocol.io/)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Components](#components)
- [Usage Examples](#usage-examples)
- [Configuration](#configuration)
- [Development](#development)
- [Deployment](#deployment)
- [Documentation](#documentation)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

LazyPay AI Support Platform is an enterprise-grade AI orchestration system that intelligently routes queries across multiple data sources (Confluence, MySQL, Elasticsearch, Jira) to provide comprehensive support assistance. Built using the Model Context Protocol (MCP), it seamlessly integrates knowledge bases, databases, logs, and ticketing systems.

### What Can It Do?

- 💬 **Natural Language Queries**: Ask questions in plain English
- 📚 **Knowledge Base Search**: Semantic search across Confluence documentation
- 🗄️ **Database Queries**: Automatic SQL generation and execution
- 📊 **Log Analysis**: Search and analyze Elasticsearch/Kibana logs
- 🎫 **Ticket Management**: Create and manage Jira tickets
- 🤖 **Multi-Model AI**: Claude Sonnet 4, Claude Haiku, Amazon Nova Lite
- 🌐 **Web Interface**: Beautiful, modern chatbot UI
- 🔒 **Secure**: JWT authentication, role-based access

---

## ✨ Key Features

### For Support Teams
- ✅ **Instant Answers** from knowledge base and database
- ✅ **Troubleshooting Assistance** with log analysis
- ✅ **Automated Ticket Creation** for issues
- ✅ **User Account Insights** - limits, transactions, status
- ✅ **Historical Context** - chat history and past queries

### For Developers
- ✅ **Modular Architecture** - Easy to extend
- ✅ **MCP Protocol** - Standard integration pattern
- ✅ **Pre-defined Queries** - Fast path for common requests
- ✅ **Comprehensive Logging** - Debug and monitoring
- ✅ **Production-Ready** - Error handling, authentication

### Technical Highlights
- **Orchestration**: Claude Sonnet 4 for intelligent routing
- **SQL Generation**: Claude Haiku for accurate query building
- **Response Formatting**: Amazon Nova Lite for concise answers
- **Vector Search**: ChromaDB for semantic knowledge retrieval
- **Real-time Data**: MySQL integration with proper schema handling
- **Log Intelligence**: Elasticsearch integration for trace analysis

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Web Interface (Flask)                     │
│                   http://localhost:5001                      │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              LazyPay Agent (Orchestrator)                    │
│           Claude Sonnet 4 + Custom Tools                     │
│                                                              │
│  • Query Understanding  • Intent Classification              │
│  • Tool Selection       • Multi-Source Synthesis             │
│  • Response Generation  • Error Handling                     │
└─────┬────────────┬───────────────┬────────────────┬─────────┘
      │            │               │                │
      │ MCP        │ MCP           │ MCP            │ MCP
      │            │               │                │
┌─────▼────┐ ┌────▼─────┐  ┌──────▼────┐   ┌──────▼──────┐
│Confluence│ │  MySQL   │  │  Elastic  │   │    Jira     │
│   MCP    │ │   MCP    │  │    MCP    │   │     MCP     │
└─────┬────┘ └────┬─────┘  └──────┬────┘   └──────┬──────┘
      │           │               │                │
┌─────▼────┐ ┌────▼─────┐  ┌──────▼────┐   ┌──────▼──────┐
│Confluence│ │  MySQL   │  │Elasticsearch│  │    Jira     │
│ (Vector  │ │Database  │  │   Logs    │   │  Tickets    │
│  Store)  │ │lazypaydb │  │           │   │             │
└──────────┘ └──────────┘  └───────────┘   └─────────────┘
```

### Workflow

1. **User Query** → Web interface or CLI
2. **Confluence Search** → Get SOPs, procedures, guidance
3. **Route Based on Guidance**:
   - Database query needed? → MySQL MCP
   - Log analysis needed? → Elastic MCP
   - Ticket creation needed? → Jira MCP
4. **Synthesize Response** → Combine all sources
5. **Return to User** → Formatted, comprehensive answer

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.9+**
- **MySQL** running on localhost:3306
- **Elasticsearch** running on localhost:9200 (optional)
- **AWS Credentials** configured for Bedrock access
- **Confluence** API token (for knowledge base)
- **Jira** API token (optional, for ticket management)

### Installation

```bash
# Clone repository
cd /Users/sahil.jindal/Documents/hackathon/hackathon-humblers

# Install dependencies
pip install strands mcp boto3 flask flask-cors mysql-connector-python pyjwt

# Configure database credentials (already centralized in db_config.py)
# Default: user=root, password=YOUR_MYSQL_PASSWORD_HERE, database=lazypaydb

# Start Elasticsearch (optional, for log analysis)
cd elastic
docker-compose up -d
```

### Start the Platform

**Option 1: Web Interface (Recommended)**
```bash
cd chatbot
./start.sh
# Opens on http://localhost:5001
```

**Option 2: CLI Interface**
```bash
python lazypay_agent.py
```

### First Test

```bash
# Open browser: http://localhost:5001
# Login with credentials (default: test user)
# Ask: "What is my outstanding?"
```

---

## 📦 Components

### 1. **LazyPay Agent** (`lazypay_agent.py`)
- Main orchestrator
- Intelligent query routing
- Multi-source synthesis
- Predefined query optimization

### 2. **Chatbot Service** (`chatbot/`)
- Flask web application
- JWT authentication
- Session management
- Beautiful modern UI
- Voice input support

### 3. **Confluence MCP** (`confluence-mcp-server/`)
- Semantic search over docs
- Vector store (ChromaDB)
- AWS Bedrock embeddings
- Page indexing

### 4. **MySQL MCP** (`mysql-mcp-server/`)
- SQL query execution
- Schema introspection
- Query building helper
- Result formatting

### 5. **Elastic MCP** (`elastic/`)
- Log search and analysis
- Error pattern detection
- Trace analysis
- Log generation utilities

### 6. **Jira MCP** (`jira-mcp-server/`)
- Ticket creation (PRSU)
- Ticket search
- Comment management
- Status updates

---

## 💬 Usage Examples

### Example 1: Account Information
```
User: What is my outstanding?

Agent Response:
Your Current Dues:
• Outstanding Amount: ₹660.00
• Credit Limit: ₹10,000.00
• Available Credit: ₹9,340.00

You have an outstanding balance of ₹660 that needs to be cleared.
```

### Example 2: Transaction History
```
User: Show my last 5 transactions

Agent Response:
Your Recent Transactions:

| ID | Type | Amount | Status | Date |
|----|------|--------|--------|------|
| TXN976171 | EMI | ₹330.00 | ❌ FAILED | Nov 21, 2025 |
| TXN976162 | REFUND | ₹1.00 | ❌ FAILED | Jun 23, 2025 |
| TXN976163 | SALE | ₹1.00 | ❌ FAILED | Jun 23, 2025 |
| TXN976164 | SALE | ₹660.00 | ✅ SUCCESS | Jun 23, 2025 |
```

### Example 3: Troubleshooting
```
User: Why did my COF transaction fail?

Agent: 
🔍 Searching logs for COF transaction failures...
📊 Analyzing error patterns...

**Issue Found:**
Error: com.lazypay.cof.COFEligibilityException
Reason: User not on 30-day cycle

**Root Cause:**
Your account needs to be on the 30-day payment cycle to use 
the Cash on Finance (COF) feature.

**Resolution:**
1. Switch to 30-day cycle in settings
2. Contact support for eligibility review

Would you like me to create a ticket for this?
```

### Example 4: Predefined Queries (Fast Path)
```
User: What is my credit limit?

Agent Response (< 500ms):
Your Credit Details:
• Credit Limit: ₹10,000.00
• Outstanding: ₹660.00
• Available: ₹9,340.00
```

---

## ⚙️ Configuration

### Database Configuration (`db_config.py`)

```python
# Centralized database credentials
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "YOUR_MYSQL_PASSWORD_HERE"
MYSQL_DATABASE = "lazypaydb"
```

### MCP Configurations

- **Confluence**: `confluence-mcp-server/mcp.json`
- **MySQL**: `mysql-mcp-server/mcp.json`
- **Elastic**: `elastic/mcp.json`
- **Jira**: `jira-mcp-server/mcp.json`

### AWS Configuration

```bash
# Set AWS credentials
export AWS_PROFILE=default
export AWS_REGION=ap-south-1

# Or use aws configure
aws configure
```

### Environment Variables

```bash
# Optional overrides
export MYSQL_HOST=localhost
export MYSQL_USER=root
export MYSQL_PASSWORD=YOUR_MYSQL_PASSWORD_HERE
export MYSQL_DATABASE=lazypaydb

# JWT Secret
export JWT_SECRET=your-secret-key-change-in-production
```

---

## 🔧 Development

### Project Structure

```
hackathon-humblers/
├── README.md                 # This file
├── ARCHITECTURE.md           # System architecture documentation
├── db_config.py              # Centralized database configuration
├── lazypay_agent.py          # Main orchestrator agent
├── run_lazypay_agent.sh      # CLI launcher script
│
├── chatbot/                  # Web interface
│   ├── app.py               # Flask application
│   ├── auth.py              # Authentication module
│   ├── start.sh             # Web service launcher
│   ├── templates/           # HTML templates
│   └── static/              # CSS, JS, images
│
├── confluence-mcp-server/    # Confluence integration
│   ├── server.py            # MCP server
│   ├── client.py            # Test client
│   ├── vector_store.py      # ChromaDB integration
│   └── mcp.json             # Configuration
│
├── mysql-mcp-server/         # MySQL integration
│   ├── server.py            # MCP server
│   ├── setup_database.py    # Database setup
│   └── mcp.json             # Configuration
│
├── elastic/                  # Elasticsearch integration
│   ├── server.py            # MCP server
│   ├── log_generator.py     # Test log generator
│   └── docker-compose.yml   # Elasticsearch setup
│
└── jira-mcp-server/          # Jira integration
    ├── server.py            # MCP server
    └── mcp.json             # Configuration
```

### Adding New Features

1. **New Predefined Query**:
   - Edit `PREDEFINED_QUERIES` in `chatbot/app.py` and `lazypay_agent.py`
   - Add regex pattern and SQL template
   - Test with sample queries

2. **New MCP Server**:
   - Create server following MCP protocol
   - Add configuration JSON
   - Update agent initialization
   - Add tools to orchestrator prompt

3. **UI Customization**:
   - Edit `chatbot/static/css/style.css` for styling
   - Edit `chatbot/static/js/app.js` for behavior
   - Edit `chatbot/templates/` for structure

### Running Tests

```bash
# Test MySQL MCP
cd mysql-mcp-server
python test_connection.py

# Test Confluence MCP
cd confluence-mcp-server
python client.py
> stats

# Test Elastic MCP
cd elastic
./test_search.sh

# Generate test logs
cd elastic
python log_generator.py
```

---

## 🚢 Deployment

### Production Checklist

- [ ] Change JWT_SECRET in production
- [ ] Use production MySQL credentials
- [ ] Enable HTTPS (SSL certificates)
- [ ] Set up reverse proxy (Nginx)
- [ ] Configure proper CORS origins
- [ ] Enable rate limiting
- [ ] Set up monitoring (CloudWatch)
- [ ] Configure log aggregation
- [ ] Use production WSGI server (Gunicorn)
- [ ] Set up backup strategy

### Production Deployment (Recommended)

```bash
# Use Gunicorn for production
pip install gunicorn

# Run with Gunicorn
cd chatbot
gunicorn -w 4 -b 0.0.0.0:5001 app:app

# Or with systemd service
sudo systemctl start lazypay-chatbot
```

### Docker Deployment (Future)

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d
```

---

## 📚 Documentation

### Core Documentation
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design
- **[db_config.py](db_config.py)** - Database configuration reference

### Component-Specific
- **[mysql-mcp-server/README.md](mysql-mcp-server/README.md)** - MySQL MCP documentation
- **[chatbot/README.md](chatbot/README.md)** - Web interface documentation

### Quick References
- **Database Schema**: Check `mysql-mcp-server/setup_database.py`
- **API Endpoints**: See `chatbot/README.md`
- **Predefined Queries**: See `PREDEFINED_QUERIES_FIXED.md`

---

## 🐛 Troubleshooting

### Common Issues

**Issue: Database connection failed**
```bash
# Check MySQL is running
mysql -u root -p

# Verify credentials in db_config.py
python -c "from db_config import get_mysql_config; print(get_mysql_config())"

# Test connection
cd mysql-mcp-server
python test_connection.py
```

**Issue: Port 5001 already in use**
```bash
# Kill existing process
lsof -ti:5001 | xargs kill -9

# Or use different port
export FLASK_PORT=5002
./chatbot/start.sh
```

**Issue: Elastic MCP tools not available**
```bash
# Check if Elastic MCP is enabled in chatbot/app.py
grep -A 5 "Elastic MCP Client" chatbot/app.py

# Start Elasticsearch
cd elastic
docker-compose up -d

# Verify Elasticsearch is running
curl http://localhost:9200
```

**Issue: AWS Bedrock errors**
```bash
# Check AWS credentials
aws sts get-caller-identity

# Check Bedrock access
aws bedrock list-foundation-models --region ap-south-1
```

**Issue: Confluence returns no results**
```bash
# Re-index Confluence
cd confluence-mcp-server
python client.py
> index_specific_pages
```

### Debug Mode

```bash
# Enable detailed logging
export LOG_LEVEL=DEBUG

# View logs
tail -f lazypay_agent_logs.log
tail -f chatbot/app_logs.log
```

### Getting Help

1. Check relevant documentation in component folders
2. Review logs for error messages
3. Test individual components separately
4. Verify all configurations are correct
5. Check database and external service connectivity

---

## 🤝 Contributing

### Development Workflow

1. Create feature branch
2. Make changes
3. Test thoroughly
4. Update documentation
5. Submit pull request

### Code Style

- Follow PEP 8 for Python code
- Use meaningful variable names
- Add docstrings to functions
- Comment complex logic
- Keep functions focused and small

---

## 📊 Performance

### Current Performance
- **Average Response Time**: 2-5 seconds
- **Predefined Queries**: < 500ms
- **Confluence Search**: < 1 second
- **Database Query**: < 1 second
- **Log Analysis**: 2-3 seconds

### Optimization Tips
- Use predefined queries for common requests
- Keep Confluence index updated
- Add database indexes for frequent queries
- Enable caching for repeated queries
- Use connection pooling

---

## 🔐 Security

### Current Security Measures
- ✅ JWT authentication for web interface
- ✅ Environment-based credential management
- ✅ Centralized database configuration
- ✅ Read-only database access (recommended)
- ✅ API token authentication (Confluence, Jira)
- ✅ No sensitive data in logs

### Security Best Practices
- Rotate API tokens regularly
- Use read-only database users in production
- Enable HTTPS in production
- Implement rate limiting
- Monitor for suspicious queries
- Keep dependencies updated

---

## 📝 License

Internal tool for LazyPay support operations.

---

## 👥 Team & Support

**Project**: LazyPay AI Support Platform  
**Built with**: AWS Bedrock, MCP Protocol, Flask, MySQL, Elasticsearch  
**Powered by**: Claude Sonnet 4, Claude Haiku, Amazon Nova Lite

For questions or support, check the documentation or review the logs.

---

## 🎯 Roadmap

### ✅ Completed
- Multi-source orchestration (Confluence, MySQL, Elastic, Jira)
- Web interface with authentication
- Predefined query optimization
- Log analysis capabilities
- Ticket creation workflow
- Comprehensive documentation

### 🔄 In Progress
- Performance optimizations
- Enhanced error handling
- Mobile responsiveness improvements

### 🔮 Future
- Multi-turn conversation context
- Proactive monitoring and alerts
- Auto-remediation capabilities
- Advanced analytics dashboard
- Mobile application
- Voice interface improvements

---

**Made with ❤️ for LazyPay Support Excellence**

*Last Updated: November 2025*

