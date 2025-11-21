# LazyPay Agent Orchestrator Workflow Update

## Overview
Updated the orchestrator system prompt in both `lazypay_agent.py` and `chatbot/app.py` to implement a more structured, sequential workflow for handling user queries.

## Date
November 21, 2025

## Changes Made

### 1. Updated Files
- `/lazypay_agent.py` - Main orchestrator prompt (line 203-280)
- `/chatbot/app.py` - Web service orchestrator prompt (line 56-113)
- `/chatbot/app.py` - Fixed model variable names in performance endpoint (line 925-927)

### 2. New Workflow Logic

The updated workflow follows a **strict sequential pattern**:

```
User Query
    ↓
STEP 1: Search Confluence Vector DB (ALWAYS FIRST)
    ↓
STEP 2: Analyze Confluence Result
    ↓
    ├─→ A) Simple Explanation → Return result directly
    ├─→ B) Database Query Required → STEP 3
    └─→ C) Kibana Logs Required → STEP 4
```

### 3. Detailed Workflow Steps

#### **STEP 1: ALWAYS START WITH CONFLUENCE**
- **EVERY** user query must first search Confluence vector database
- Use `search_confluence` tool
- Confluence is the primary knowledge source for all procedures and troubleshooting

#### **STEP 2: ANALYZE CONFLUENCE RESULT**
Based on Confluence response, route to one of three paths:

##### **A) SIMPLE EXPLANATION**
- If Confluence provides complete answer (definitions, procedures, general info)
- **Action**: Return Confluence result directly
- No further tool calls needed

##### **B) DATABASE QUERY REQUIRED**
- Triggered when Confluence mentions:
  - "check database"
  - "query user data"
  - "check transaction status"
  - "verify limits"
  - References to `user_id`, `transaction_id`, etc.
- **Action**: Execute STEP 3 (Database Query Workflow)

##### **C) KIBANA LOG EXPLORATION REQUIRED**
- Triggered when Confluence mentions:
  - "check Kibana logs"
  - "search logs"
  - "check error logs"
  - "investigate in Elastic"
  - "trace requests"
  - "check API logs"
- **Action**: Execute STEP 4 (Kibana Log Workflow)

#### **STEP 3: DATABASE QUERY WORKFLOW**
1. Use `query_builder_helper` or `get_tables` to understand schema
2. Use `generate_sql_from_requirements` with:
   - User's original query
   - Confluence guidance
   - Table schema information
3. Execute SQL using `execute_query` (MySQL MCP)
4. Analyze query results
5. Combine Confluence guidance + database results
6. Provide actionable insights

#### **STEP 4: KIBANA LOG EXPLORATION WORKFLOW**
**Important**: Changed from "create ticket FIRST" to "create ticket AFTER"

1. **Search logs FIRST** using Elastic MCP tools:
   - Apply filters (time range, user_id, transaction_id, error codes)
   - Search for errors, exceptions, API traces
   - Look for patterns and root causes

2. **Analyze log findings** thoroughly

3. **AFTER log exploration completes**, create Jira PRSU ticket:
   - Project: PRSU
   - Summary: Brief issue description
   - Description includes:
     * User's original query
     * Confluence guidance summary
     * Key log findings
     * Root cause analysis (if identified)
   - Issue Type: Task or Bug

4. **Final response** includes:
   - Log findings explanation
   - Root cause analysis
   - Jira ticket key (e.g., "PRSU-123")
   - Message: "A ticket PRSU-XXX has been created to track this investigation"

### 4. Key Changes from Previous Version

| Aspect | Old Behavior | New Behavior |
|--------|-------------|--------------|
| **Confluence** | Mentioned but not strictly enforced | ALWAYS search first, no exceptions |
| **Decision Making** | Multiple decision points | Single decision point after Confluence |
| **Jira Ticket Timing** | Create BEFORE log search | Create AFTER log search completes |
| **Workflow Structure** | Flexible, multiple paths | Strict sequential steps |
| **Clarity** | Mixed decision rules | Clear A/B/C routing based on Confluence |

### 5. Important Rules

✅ **DO:**
- ALWAYS search Confluence FIRST - no exceptions
- Let Confluence guidance determine your next action
- For Kibana logs: Search logs FIRST, create Jira ticket AFTER (at completion)
- Always cite sources (Confluence pages, database tables, log entries)
- Be thorough but concise

❌ **DON'T:**
- Skip Confluence search
- Make assumptions without Confluence guidance
- Create Jira ticket before searching logs (changed from old behavior)
- Proceed without clear direction from Confluence

### 6. Tools Available

**Primary Tool (Always Use First):**
- `search_confluence` - Search Confluence vector database

**Database Tools:**
- `execute_query` - Execute SQL queries
- `get_tables` - List all tables
- `get_table_schema` - Get table schema
- `query_builder_helper` - Get table info for SQL generation
- `generate_sql_from_requirements` - Generate SQL from requirements

**Log Analysis Tools:**
- Elastic MCP tools - Search Kibana/Elastic logs, analyze errors, trace requests

**Ticket Management Tools:**
- `create_jira_ticket` - Create PRSU tickets (use AFTER log exploration)
- Jira MCP tools - Search tickets, add comments, update tickets

## Benefits of This Update

1. **Clear Sequential Flow**: No ambiguity in decision-making
2. **Confluence-Driven**: Single source of truth determines all actions
3. **Better Ticket Creation**: Tickets include actual findings, not just intent
4. **Reduced Complexity**: Simplified from multiple decision rules to simple A/B/C routing
5. **Consistent Behavior**: Same logic across CLI and web interfaces

## Testing Recommendations

Test these scenarios to verify the workflow:

1. **Simple Query**: "What is LazyPay?"
   - Should search Confluence → Return explanation directly

2. **Database Query**: "Show me user details for user_id 123"
   - Should search Confluence → Recognize DB query needed → Execute SQL

3. **Log Investigation**: "User getting 500 error on payment"
   - Should search Confluence → Recognize log search needed → Search logs → Create PRSU ticket

## Files Modified

1. `lazypay_agent.py` - Lines 203-280 (ORCHESTRATOR_SYSTEM_PROMPT)
2. `chatbot/app.py` - Lines 56-113 (ORCHESTRATOR_SYSTEM_PROMPT)
3. `chatbot/app.py` - Lines 925-927 (Fixed model variable names)

## Rollback Instructions

If needed, revert using:
```bash
git checkout HEAD~1 lazypay_agent.py chatbot/app.py
```

---
**Author**: AI Assistant  
**Date**: November 21, 2025  
**Status**: ✅ Complete

