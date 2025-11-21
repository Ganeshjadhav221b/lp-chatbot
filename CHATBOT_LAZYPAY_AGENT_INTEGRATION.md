# Chatbot Integration with LazyPay Agent

## Overview
The LazyPay chatbot has been integrated with the full LazyPay Agent, enabling access to **all 4 MCP servers** (Confluence, MySQL, Elastic, Jira) through the web interface.

## What Changed

### Before Integration
- Chatbot only had access to **MySQL MCP**
- Limited to database queries only
- No access to documentation, logs, or ticket tracking

### After Integration
- Chatbot now has access to **ALL 4 MCPs**:
  - ✅ **Confluence MCP** - Knowledge base & documentation
  - ✅ **MySQL MCP** - Database queries
  - ✅ **Elastic MCP** - Log search & analysis
  - ✅ **Jira MCP** - Ticket creation & tracking
- Full LazyPay Agent capabilities through web UI
- Automatically creates Jira tickets for log investigations
- Searches Confluence for guidance before answering

## Architecture

```
User → Web Browser → Chatbot UI
                      ↓
              Flask API (/api/chat)
                      ↓
           ChatbotService.query()
                      ↓
              LazyPay Agent
                      ↓
        ┌──────────────┼──────────────┐
        ↓              ↓              ↓
   Confluence      MySQL          Elastic
      MCP           MCP             MCP
                     ↓
                  Jira MCP
          (when logs needed)
```

## Key Features

### 1. Multi-Source Intelligence
- **Confluence**: Searches documentation for guidance
- **MySQL**: Queries database for user data, transactions, limits
- **Elastic**: Searches logs for errors, API traces, debugging
- **Jira**: Creates tickets automatically for log investigations

### 2. Automatic Workflow
```
User Query → Confluence Search → Determine Action Type
                ↓
        Database Query?  → Execute SQL → Return Results
                ↓
        Log Analysis?    → Create Jira Ticket → Search Logs → Return Results
                ↓
        Generic Info?    → Use Confluence → Return Answer
```

### 3. Jira Ticket Creation
When users ask to check logs, the chatbot:
1. Creates a Jira ticket (PRSU-XXX)
2. Includes user query and search criteria
3. Searches Elastic logs
4. Reports findings with ticket reference

## Configuration Changes

### File: `chatbot/app.py`

#### Added Multi-MCP Support
```python
# MCP Configuration Files
CONFLUENCE_MCP_CONFIG = './confluence-mcp-server/mcp.json'
MYSQL_MCP_CONFIG = './mysql-mcp-server/mcp.json'
ELASTIC_MCP_CONFIG = './elastic/mcp.json'
JIRA_MCP_CONFIG = './jira-mcp-server/mcp.json'
```

#### Updated ChatbotService Class
- Initializes all 4 MCP clients
- Uses LazyPay Agent's orchestrator system prompt
- Combines tools from all MCPs
- Handles graceful degradation if optional MCPs are unavailable

#### Added SQL Generation Tool
```python
@tool
def generate_sql_from_requirements(user_query, confluence_guidance, table_schema)
```

## Usage

### Starting the Chatbot

```bash
cd /Users/sahil.jindal/Documents/hackathon/hackathon-humblers/chatbot
python3 app.py
```

The chatbot will:
1. Load all MCP configurations
2. Initialize Confluence, MySQL, Elastic, Jira clients
3. Start Flask web server on port 5000
4. Pre-initialize agent for faster first response

### Accessing the Chatbot

```
http://localhost:5000
```

### Example Queries

#### 1. Information Query
```
User: What is LazyPay?

Chatbot:
- Searches Confluence for LazyPay information
- Returns comprehensive answer from documentation
```

#### 2. Database Query
```
User: What is the credit limit for user 12345?

Chatbot:
- Searches Confluence for guidance
- Generates SQL query
- Executes against MySQL database
- Returns: "User 12345 has a credit limit of ₹50,000"
```

#### 3. Log Analysis with Jira (NEW!)
```
User: Check logs for transaction TXN789

Chatbot:
- Searches Confluence for log analysis guidance
- Creates Jira ticket: PRSU-XXXXX
- Searches Elastic logs for TXN789
- Reports findings: "Found error: Gateway timeout. 
                     Created ticket PRSU-49899 for tracking."
```

#### 4. Error Investigation (NEW!)
```
User: User ABC123 is getting payment failure error

Chatbot:
- Searches Confluence for payment failure procedures
- Creates Jira ticket for investigation
- Searches Elastic logs for user ABC123
- Queries database for transaction history
- Provides comprehensive analysis with ticket reference
```

#### 5. Complex Query
```
User: Show me failed transactions for user 12345 in the last 7 days

Chatbot:
- Searches Confluence for guidance
- Generates SQL with date filters
- Executes query
- Returns transaction list with details
```

## Initialization Logs

When the chatbot starts, you'll see:

```
================================================================================
🚀 CHATBOT STARTUP INITIALIZATION
================================================================================
🔧 Initializing LazyPay Agent with all MCPs...
⏱️  MCP configs loaded in 5.23ms
✅ Elastic MCP configured
✅ Jira MCP configured
⏱️  MCP clients created in 120.45ms
✅ Confluence tools: 3
✅ MySQL tools: 4
✅ Elastic tools: 5
✅ Jira tools: 4
⏱️  Total tools loaded: 17 in 234.56ms
⏱️  Agent created in 89.12ms
✅ LazyPay Agent initialization complete in 449.36ms
   - Confluence: ✅ | MySQL: ✅ | Elastic: ✅ | Jira: ✅
================================================================================
✅ CHATBOT READY! Initialization: 449.36ms
⚡ All subsequent requests will use cached agent (0ms init time)
================================================================================
```

## API Endpoint

### POST `/api/chat`

**Request:**
```json
{
    "message": "Check logs for transaction TXN123",
    "session_id": "optional-session-id"
}
```

**Response:**
```json
{
    "success": true,
    "response": "Found error in logs: Gateway timeout at 2024-01-15 10:30:45. Created ticket PRSU-49899 for tracking. Recommended action: Check payment gateway status.",
    "timestamp": "2024-01-15T10:32:00",
    "metrics": {
        "total_ms": 3245.67,
        "init_ms": 0.00,
        "execution_ms": 3245.67
    }
}
```

## Performance

### First Request (Cold Start)
- Agent initialization: ~450ms
- Query execution: ~2-5 seconds
- **Total: ~2.5-5.5 seconds**

### Subsequent Requests (Warm)
- Agent initialization: 0ms (cached)
- Query execution: ~2-5 seconds
- **Total: ~2-5 seconds**

## Benefits

### For Users
1. **Single Interface**: Access all LazyPay systems through one chatbot
2. **Natural Language**: No need to know SQL or log query syntax
3. **Comprehensive Answers**: Combines data from multiple sources
4. **Automatic Tracking**: Jira tickets created automatically for investigations

### For Support Team
1. **Better Visibility**: All investigations tracked in Jira
2. **Faster Resolution**: Agent provides comprehensive analysis
3. **Knowledge Base**: Uses Confluence documentation for guidance
4. **Audit Trail**: Full history of queries and responses

### For Developers
1. **Easy Integration**: Single chatbot API for all capabilities
2. **Scalable**: Can add more MCPs easily
3. **Maintainable**: Centralized agent configuration
4. **Monitorable**: Detailed logging and metrics

## Troubleshooting

### Chatbot won't start
```bash
# Check if all MCP configs exist
ls confluence-mcp-server/mcp.json
ls mysql-mcp-server/mcp.json
ls elastic/mcp.json
ls jira-mcp-server/mcp.json

# Check if required packages are installed
pip3 install flask flask-cors strands-agents mcp boto3 mysql-connector-python jira
```

### "Could not load MCP configurations"
- Verify all mcp.json files have correct paths
- Check environment variables in mcp.json files
- Ensure AWS credentials are configured

### Slow responses
- First request is slower (agent initialization)
- Subsequent requests use cached agent
- Complex queries take longer (multiple MCP calls)

### Jira tickets not created
- Check if Jira MCP is configured in `jira-mcp-server/mcp.json`
- Verify JIRA_EMAIL and JIRA_API_TOKEN are set
- Test Jira connection: `cd jira-mcp-server && python3 test_ticket.py`

### No log search results
- Check if Elastic MCP is configured
- Verify Elasticsearch is running: `curl http://localhost:9200`
- Check ES_INDEX in elastic/mcp.json

## Security

### Authentication
- Chatbot requires login (mobile + password)
- JWT tokens for session management
- Token stored in session cookie

### Access Control
- Users can only access their own data (filtered by UUID)
- SQL queries validated for safety
- Security constraints enforced in system prompt

### Data Privacy
- All queries logged for audit
- Chat history stored per user
- Sensitive data masked in logs

## Deployment

### Production Checklist
1. ✅ All MCP configs have production credentials
2. ✅ AWS credentials configured
3. ✅ MySQL database accessible
4. ✅ Elasticsearch running and indexed
5. ✅ Jira credentials valid
6. ✅ Flask secret key changed from default
7. ✅ HTTPS enabled
8. ✅ Rate limiting configured
9. ✅ Logging to production log aggregator
10. ✅ Health check endpoint enabled

### Environment Variables
```bash
export FLASK_ENV=production
export FLASK_SECRET_KEY=your-production-secret
export MYSQL_HOST=production-mysql-host
export ES_HOST=production-elasticsearch-host
export AWS_PROFILE=production-profile
```

## Testing

### Test All Capabilities
```bash
# 1. Start chatbot
cd chatbot
python3 app.py

# 2. Open browser
open http://localhost:5000

# 3. Login with test user
# Mobile: 9876543210
# Password: YOUR_DEFAULT_PASSWORD_HERE

# 4. Test queries:
# - "What is LazyPay?"                    (Confluence)
# - "Show credit limit for user 1"         (MySQL)
# - "Check logs for transaction TXN123"    (Elastic + Jira)
# - "User 1 getting error, debug"          (All MCPs)
```

## Monitoring

### Logs Location
```
chatbot/app_logs.log - Chatbot application logs
lazypay_agent_logs.log - Agent execution logs
```

### Key Metrics
- Agent initialization time
- Query execution time
- MCP call times
- Success/failure rates
- Jira tickets created

---

## Summary

✅ **Integration Complete!**

The LazyPay chatbot now provides:
- Full LazyPay Agent capabilities through web UI
- Access to all 4 MCPs (Confluence, MySQL, Elastic, Jira)
- Automatic Jira ticket creation for log investigations
- Natural language interface for complex queries
- Comprehensive answers combining multiple data sources

**Ready to use! Start the chatbot and try it out.** 🚀

