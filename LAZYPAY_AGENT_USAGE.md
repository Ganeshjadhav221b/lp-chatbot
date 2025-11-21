# LazyPay Agent - Complete Usage Guide

## 🚀 Getting Started

### Quick Start

1. **Navigate to project directory**:
   ```bash
   cd /Users/sahil.jindal/Documents/hackathon/hackathon-humblers
   ```

2. **Make sure both MCP servers are configured** (check mcp.json files)

3. **Run the agent**:
   ```bash
   python3 lazypay_agent.py
   ```

4. **Start asking questions**!

---

## 💬 Interaction Examples

### Example 1: Generic Information Query

**User Question**: "What is LazyPay?"

**Agent Workflow**:
1. ✅ Search Confluence for "LazyPay overview"
2. ✅ Find relevant documentation
3. ✅ Return formatted answer with sources

**Expected Response**:
```
Assistant:
LazyPay is a Buy Now Pay Later (BNPL) service that allows users to make purchases 
and pay for them at a later date. It provides instant credit limits to users based 
on their credit profile.

Key Features:
- Instant credit approval
- Pay later options (15-30 days)
- Zero interest on timely payments
- Works across multiple merchants

Source: "LazyPay Overview" - Confluence
```

---

### Example 2: Database Query Required

**User Question**: "What is the current credit limit for user ID 12345?"

**Agent Workflow**:
1. ✅ Search Confluence for "check user credit limit"
2. ✅ Confluence guidance: "Query users table for credit_limit"
3. ✅ Get database schema (users table)
4. ✅ Generate SQL: `SELECT user_id, credit_limit, available_limit FROM users WHERE user_id = 12345`
5. ✅ Execute query
6. ✅ Format and return results

**Expected Response**:
```
Assistant:
Based on the database query, here is the credit information for user 12345:

User ID: 12345
Total Credit Limit: ₹50,000
Available Limit: ₹32,500
Used Amount: ₹17,500

This information was retrieved from the users table in the LazyPay database.
You can find more information about credit limits in the Confluence documentation: 
"Credit Limit Management Guide"
```

---

### Example 3: Troubleshooting with Multiple Steps

**User Question**: "User 67890 is getting 'Transaction Failed' error, help me debug this"

**Agent Workflow**:
1. ✅ Search Confluence for "Transaction Failed error"
2. ✅ Confluence guidance provides troubleshooting steps:
   - Check user status
   - Check available limit
   - Check recent transactions
   - Check merchant status
3. ✅ Agent decides to query database for diagnostics
4. ✅ Gets user info, recent transactions, available balance
5. ✅ Analyzes data and provides diagnosis

**Expected Response**:
```
Assistant:
I've investigated the transaction failure for user 67890. Here's what I found:

**User Status**: Active ✅
**Credit Limit**: ₹100,000
**Available Limit**: ₹2,500 ⚠️
**Failed Transaction Amount**: ₹5,000

**Diagnosis**: 
The transaction failed because the purchase amount (₹5,000) exceeds the available 
credit limit (₹2,500).

**Resolution Steps**:
1. Inform the user about their available limit
2. Suggest paying down existing balance to free up credit
3. Alternatively, user can request a credit limit increase

**Recent Transactions** (Last 5):
- ₹15,000 on 2024-11-15 - Flipkart (Pending)
- ₹25,000 on 2024-11-12 - Amazon (Completed)
- ₹18,500 on 2024-11-10 - Swiggy (Completed)

For more details, refer to Confluence: "Transaction Failure Troubleshooting Guide"
```

---

### Example 4: Multiple Data Points

**User Question**: "Show me all failed transactions in the last 24 hours"

**Agent Workflow**:
1. ✅ Search Confluence for "failed transactions query"
2. ✅ Get transactions table schema
3. ✅ Generate SQL with date filters and status conditions
4. ✅ Execute query
5. ✅ Format results in readable table

**Expected Response**:
```
Assistant:
Here are all failed transactions from the last 24 hours:

Transaction ID | User ID | Amount   | Merchant | Failure Reason      | Timestamp
---------------|---------|----------|----------|---------------------|-------------------
TXN001234      | 12345   | ₹5,000   | Amazon   | Insufficient Limit  | 2024-11-21 10:30
TXN001256      | 67890   | ₹3,500   | Flipkart | User Account Frozen | 2024-11-21 12:15
TXN001278      | 23456   | ₹8,000   | Swiggy   | Merchant Unavailable| 2024-11-21 14:45
TXN001289      | 34567   | ₹2,000   | Zomato   | Network Timeout     | 2024-11-21 16:20

Total Failed Transactions: 4
Total Failed Amount: ₹18,500

**Common Issues**:
- 50% due to insufficient limits
- 25% due to account issues
- 25% due to technical problems

Refer to "Transaction Monitoring Dashboard" in Confluence for real-time tracking.
```

---

## 🎯 Query Types the Agent Can Handle

### 1. **Informational Queries**
- "What is LazyPay?"
- "How does the credit approval process work?"
- "What are the payment terms?"
- "Explain the late payment fee structure"

### 2. **User-Specific Queries**
- "What is the credit limit for user [ID]?"
- "Show user [ID]'s transaction history"
- "Is user [ID]'s account active?"
- "When is user [ID]'s next payment due?"

### 3. **Transaction Queries**
- "Show all pending transactions"
- "Get details for transaction [ID]"
- "Show failed transactions in last [X] days"
- "What transactions are overdue?"

### 4. **Troubleshooting Queries**
- "User getting error '[ERROR_MESSAGE]', how to fix?"
- "Why was transaction [ID] declined?"
- "User can't make purchase, diagnose the issue"
- "Account is frozen for user [ID], why?"

### 5. **Analytics Queries**
- "Show top 10 users by transaction volume"
- "What's the average transaction amount today?"
- "How many new users registered this week?"
- "What's the default rate for [time period]?"

### 6. **Operational Queries**
- "How to increase a user's credit limit?"
- "Steps to manually verify a user"
- "How to process a refund?"
- "How to unfreeze an account?"

---

## 🔧 Advanced Usage

### Using Help Command

```
You: help

Example queries:
- What is LazyPay?
- How do I check a user's current limit?
- User is getting error XYZ, how to fix?
- Show me recent failed transactions
- How to increase credit limit?
```

### Handling Complex Multi-Step Queries

The agent can handle complex queries that require multiple steps:

```
You: User 12345 has been complaining about charges. Show me their transaction 
history, current balance, and any pending disputes.

Agent will:
1. Search Confluence for "dispute resolution process"
2. Query transactions table for user's history
3. Query users table for current balance
4. Query disputes table (if exists) for pending disputes
5. Combine all information into comprehensive response
```

---

## 🐛 Troubleshooting

### Agent Not Responding

**Issue**: Agent hangs or doesn't respond

**Solutions**:
1. Check if both MCP servers are running
2. Verify AWS credentials for Bedrock access
3. Check network connectivity
4. Review logs in `lazypay_agent_logs.log`

### "Could not load MCP configurations" Error

**Issue**: Agent can't find or load mcp.json files

**Solutions**:
1. Verify file paths in `lazypay_agent.py`:
   ```python
   CONFLUENCE_MCP_CONFIG = './confluence-mcp-server/mcp.json'
   MYSQL_MCP_CONFIG = './mysql-mcp-server/mcp.json'
   ```
2. Make sure you're running from the correct directory
3. Check file permissions

### Database Connection Errors

**Issue**: Agent can't query database

**Solutions**:
1. Verify MySQL server is running
2. Check credentials in `mysql-mcp-server/mcp.json`
3. Test MySQL MCP independently:
   ```bash
   cd mysql-mcp-server
   python3 client.py
   ```

### Confluence Search Returns No Results

**Issue**: Agent can't find information in Confluence

**Solutions**:
1. Ensure Confluence pages are indexed:
   ```bash
   cd confluence-mcp-server
   python3 client.py index ALPHA
   ```
2. Check vector store stats:
   ```bash
   python3 client.py
   > stats
   ```
3. Verify Confluence credentials in mcp.json

---

## 📊 Monitoring & Logs

### Log Files

- **Agent Logs**: `lazypay_agent_logs.log`
  - All agent activities
  - Tool calls
  - Errors and exceptions

- **Confluence MCP Logs**: `confluence-mcp-server/app_logs.log`
  - Confluence queries
  - Vector search operations
  - Indexing activities

- **MySQL MCP Logs**: `mysql-mcp-server/app_logs.log`
  - Database queries
  - Connection status
  - Query results

### Viewing Logs in Real-Time

```bash
# Agent logs
tail -f lazypay_agent_logs.log

# Confluence logs
tail -f confluence-mcp-server/app_logs.log

# MySQL logs
tail -f mysql-mcp-server/app_logs.log
```

---

## 🔮 Future Enhancements

### Planned Features

1. **Kibana MCP Integration**
   - Search application logs
   - Debug production issues
   - Trace request flows

2. **API Call Capability**
   - Trigger actions via APIs
   - Update user limits programmatically
   - Process refunds automatically

3. **Multi-turn Conversations**
   - Remember context across queries
   - Follow-up questions
   - Clarification requests

4. **Proactive Monitoring**
   - Alert on anomalies
   - Suggest preventive actions
   - Trend analysis

---

## 💡 Best Practices

### 1. **Be Specific in Queries**
❌ Bad: "Show transactions"
✅ Good: "Show all failed transactions for user 12345 in the last 7 days"

### 2. **Include Context**
❌ Bad: "Error occurred"
✅ Good: "User 67890 is getting 'Insufficient Limit' error when trying to purchase ₹5000 item"

### 3. **Ask One Thing at a Time** (initially)
❌ Bad: "Show user info, transactions, limits, and disputes for users 1,2,3,4,5"
✅ Good: "Show me the credit limit and available balance for user 12345"

(The agent can handle complex queries, but start simple to understand capabilities)

### 4. **Use Proper IDs**
Always specify user IDs, transaction IDs, or other identifiers when asking specific questions

---

## 📞 Support

For issues or questions:
1. Check logs first (`lazypay_agent_logs.log`)
2. Test individual MCP servers
3. Verify configurations
4. Review this documentation

---

## 🎓 Learning the Agent

### Start with These Queries

1. `help` - See available examples
2. `What is LazyPay?` - Test Confluence search
3. `What tables are in the database?` - Test MySQL connection
4. `What is the credit limit for user [VALID_USER_ID]?` - Test integrated workflow

### Gradually Progress to Complex Queries

Once comfortable, try:
- Multi-condition queries
- Troubleshooting scenarios
- Analytics queries
- Complex joins

---

## 🏁 Summary

The LazyPay Support Agent is designed to be your intelligent assistant for all LazyPay-related queries. It combines the power of:

- **Knowledge Base** (Confluence) for procedures and documentation
- **Real-time Data** (MySQL) for current status and information
- **AI Intelligence** (Claude) for understanding and orchestration

Ask natural language questions, and the agent will figure out the best way to help you!

Happy querying! 🚀

