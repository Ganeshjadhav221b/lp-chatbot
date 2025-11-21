# Jira MCP Integration in LazyPay Agent

## Overview
The LazyPay Agent now integrates with Jira MCP to automatically create tickets whenever log searches are required in Kibana/Elasticsearch.

## How It Works

### Automatic Ticket Creation Workflow

When the agent determines that logs need to be searched:

1. **User Query** → "Check logs for user ABC123" or "Transaction XYZ failed, investigate"
2. **Confluence Search** → Agent searches knowledge base for guidance
3. **Decision** → If logs need to be searched:
   - ✅ **Create Jira Ticket FIRST** with:
     - Summary: Brief issue description (max 80 chars)
     - Description: User's original query
     - Log Query: The search criteria to be used
   - ✅ **Then Search Logs** using Elastic MCP
   - ✅ **Analyze Results**
   - ✅ **Report with Ticket Reference** (e.g., "Created ticket PRSU-456")

## Configuration

### Jira MCP Config
File: `jira-mcp-server/mcp.json`

```json
{
    "command": "python3",
    "args": ["server.py"],
    "env": {
        "JIRA_SERVER": "https://payufin.atlassian.net",
        "JIRA_EMAIL": "YOUR_JIRA_EMAIL_HERE",
        "JIRA_API_TOKEN": "your-api-token",
        "JIRA_PROJECT_KEY": "PRSU"
    }
}
```

**Status:** ✅ Configured with credentials

## Agent System Prompt Updates

The orchestrator now follows these rules:

```
- If Confluence mentions "check logs" → Create Jira ticket FIRST, then use Elastic MCP
- If user reports errors/exceptions → Create Jira ticket FIRST, then check logs
- If debugging technical issues → Create Jira ticket, then check DB and logs
- IMPORTANT: Whenever you need to search logs in Kibana/Elastic, 
  create a Jira ticket FIRST to track the investigation
```

## Available Tools

When Jira MCP is loaded, the agent has access to:

### Jira Tools
- `create_jira_ticket` - Create new tickets (project_key, summary, description, priority, labels)
- `search_jira_tickets` - Search tickets using JQL
- `get_jira_ticket` - Get ticket details by key
- `add_ticket_comment` - Add comments to tickets

### Usage in Agent
The agent will automatically use `create_jira_ticket` when:
- User asks to check logs
- Confluence guidance mentions log analysis
- Error investigation is needed
- Transaction failures need debugging

## Example Use Cases

### Case 1: User Reports Error
```
User: "User ABC123 is getting payment failure error"

Agent Flow:
1. Search Confluence for payment failure procedures
2. 🎫 Create Jira ticket PRSU-456: "Investigate payment failure for user ABC123"
3. Search Elastic logs for user ABC123
4. Query database for transaction history
5. Report: "Found error in logs: 'Gateway timeout'. Created ticket PRSU-456 for tracking."
```

### Case 2: Transaction Investigation
```
User: "Check logs for transaction TXN789"

Agent Flow:
1. Search Confluence for log analysis guidance
2. 🎫 Create Jira ticket PRSU-457: "Log analysis for transaction TXN789"
   Description: "User query: Check logs for transaction TXN789
                Log query: transaction_id:TXN789"
3. Search Elastic for transaction logs
4. Report findings with ticket reference
```

### Case 3: Debugging Technical Issue
```
User: "API calls are failing for merchant M123"

Agent Flow:
1. Search Confluence for API failure procedures
2. 🎫 Create Jira ticket PRSU-458: "API failures for merchant M123"
3. Search logs for API errors related to M123
4. Query database for merchant configuration
5. Provide comprehensive analysis with ticket PRSU-458
```

## MCP Client Management

The agent handles 4 possible configurations:

| Configuration | Status |
|---------------|--------|
| Confluence + MySQL + Elastic + Jira | ✅ Full functionality |
| Confluence + MySQL + Elastic | ⚠️ No ticket tracking |
| Confluence + MySQL + Jira | ⚠️ No log search |
| Confluence + MySQL only | ⚠️ Basic only |

## Testing the Integration

### 1. Test Jira Connection
```bash
cd jira-mcp-server
python3 test_ticket.py
```

### 2. Run LazyPay Agent
```bash
cd /Users/sahil.jindal/Documents/hackathon/hackathon-humblers
./run_lazypay_agent.sh
```

### 3. Test Queries
```
# Query that should create Jira ticket
You: Check logs for user ABC123

Expected Output:
- Agent searches Confluence
- Creates Jira ticket (shows ticket key)
- Searches Elastic logs
- Reports findings with ticket reference
```

```
# Query that should NOT create Jira ticket
You: What is the credit limit for user 12345?

Expected Output:
- Agent searches Confluence
- Queries database
- Returns credit limit
- No Jira ticket created (no logs needed)
```

## Benefits

### 1. Automatic Tracking
- Every log investigation gets a Jira ticket
- No manual ticket creation needed
- Full audit trail

### 2. Better Collaboration
- Tickets can be assigned to team members
- Comments tracked in Jira
- Integration with existing workflow

### 3. Accountability
- Clear ownership of investigations
- SLA tracking possible
- Metrics on resolution time

### 4. Knowledge Building
- Historical record of similar issues
- Pattern recognition
- Improved troubleshooting

## Integration Details

### Files Modified
- ✏️ `lazypay_agent.py` - Main integration

### Changes Made
1. Added `JIRA_MCP_CONFIG` constant
2. Updated system prompt with Jira workflow rules
3. Added Jira MCP client initialization
4. Updated context managers to handle all MCP combinations
5. Added tool descriptions mentioning Jira

### Lines Changed
- Line 61: Added JIRA_MCP_CONFIG
- Lines 234-242: Updated log analysis workflow
- Line 253: Added ticket reference in response
- Lines 257-264: Updated decision rules
- Lines 273-278: Added Jira tools documentation
- Lines 295-307: Load Jira configuration
- Lines 352-361: Create Jira MCP client
- Lines 429-530: Handle all MCP combinations including Jira

## Troubleshooting

### "Jira MCP config not found"
- Check if `jira-mcp-server/mcp.json` exists
- Verify file path is correct

### "Jira client not connected"
- Verify JIRA_EMAIL and JIRA_API_TOKEN in mcp.json
- Test connection with `python3 jira-mcp-server/test_ticket.py`
- Check network access to Jira server

### "Project not found"
- Verify JIRA_PROJECT_KEY exists (currently: PRSU)
- Check user has permission to create tickets

### Agent doesn't create tickets
- Check if Elastic MCP is configured (tickets only created for log searches)
- Try queries like "Check logs for..." or "Investigate error..."
- Look for Confluence guidance mentioning log analysis

## Future Enhancements

### Potential Features
1. **Auto-assign tickets** to specific team members based on issue type
2. **Link related tickets** when similar issues occur
3. **Auto-close tickets** when issue is resolved
4. **Slack notifications** when tickets are created
5. **Ticket templates** for different issue types
6. **Priority detection** based on error severity

---

**Integration Status:** ✅ COMPLETE

The LazyPay Agent now automatically tracks all log investigations with Jira tickets!

**Next Steps:**
1. Test with real queries requiring log analysis
2. Monitor ticket creation in Jira
3. Consider adding Slack integration for notifications

