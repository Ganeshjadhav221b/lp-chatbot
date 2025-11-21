# LazyPay Agent - Quick Start Guide ⚡

## 🚀 Launch in 3 Steps

### Option 1: Using the Launch Script (Recommended)

```bash
cd /Users/sahil.jindal/Documents/hackathon/hackathon-humblers
./run_lazypay_agent.sh
```

The script will:
- ✅ Check all prerequisites
- ✅ Verify configurations
- ✅ Install missing packages
- ✅ Launch the agent

### Option 2: Direct Launch

```bash
cd /Users/sahil.jindal/Documents/hackathon/hackathon-humblers
python3 lazypay_agent.py
```

---

## 🎯 First Time Setup

### 1. Install Dependencies

```bash
pip install strands mcp boto3
```

### 2. Configure AWS

```bash
aws configure
# Enter your AWS credentials
```

### 3. Index Confluence (One Time)

```bash
cd confluence-mcp-server
python3 client.py index ALPHA
cd ..
```

### 4. Verify MySQL

```bash
cd mysql-mcp-server
python3 test_connection.py
cd ..
```

---

## 💬 Example Queries

Copy-paste these to try:

### Basic Information
```
What is LazyPay?
```

### Check Database
```
What tables are in the database?
```

### User Query (Replace USER_ID with actual ID)
```
What is the credit limit for user 12345?
```

### Troubleshooting
```
Show me all failed transactions in the last 24 hours
```

---

## 📋 Command Reference

| Command | Description |
|---------|-------------|
| `help` or `?` | Show example queries |
| `exit`, `quit`, or `q` | Exit the agent |
| Any natural language query | Ask about LazyPay |

---

## 🔧 Troubleshooting

### "Could not load MCP configurations"

```bash
# Check if config files exist
ls confluence-mcp-server/mcp.json
ls mysql-mcp-server/mcp.json
```

### "AWS credentials not configured"

```bash
aws configure
# OR
export AWS_PROFILE=your-profile
```

### "Confluence returns no results"

```bash
cd confluence-mcp-server
python3 client.py index ALPHA
```

### "Database connection failed"

```bash
cd mysql-mcp-server
python3 test_connection.py
```

---

## 📊 What the Agent Can Do

### ✅ Supported Query Types

- **Information**: "What is LazyPay?", "How does X work?"
- **User Data**: "Show user X's credit limit", "User X's status"
- **Transactions**: "Show failed transactions", "Transaction X details"
- **Troubleshooting**: "User getting error Y, how to fix?"
- **Analytics**: "Top 10 users", "Average transaction amount"

### 🔮 Coming Soon

- Kibana log search
- API calls for actions
- Proactive monitoring
- Auto-remediation

---

## 📁 Project Structure

```
hackathon-humblers/
├── lazypay_agent.py              # Main agent script
├── run_lazypay_agent.sh          # Launch script
├── LAZYPAY_AGENT_README.md       # Full documentation
├── LAZYPAY_AGENT_USAGE.md        # Detailed examples
├── QUICKSTART_LAZYPAY_AGENT.md   # This file
├── confluence-mcp-server/        # Confluence MCP
│   ├── mcp.json                  # Confluence config
│   ├── server.py                 # Confluence server
│   └── client.py                 # Confluence client
└── mysql-mcp-server/             # MySQL MCP
    ├── mcp.json                  # MySQL config
    ├── server.py                 # MySQL server
    └── client.py                 # MySQL client
```

---

## 📞 Need Help?

1. **Full Documentation**: Read [LAZYPAY_AGENT_README.md](./LAZYPAY_AGENT_README.md)
2. **Detailed Examples**: Check [LAZYPAY_AGENT_USAGE.md](./LAZYPAY_AGENT_USAGE.md)
3. **Logs**: View `lazypay_agent_logs.log`
4. **Test MCPs**: Run individual MCP clients to isolate issues

---

## 🎓 Learning Path

### Day 1: Basics
1. `help` - Understand capabilities
2. `What is LazyPay?` - Test Confluence
3. `What tables are in the database?` - Test MySQL

### Day 2: User Queries
1. Get user credit limits
2. Check transaction history
3. Verify account status

### Day 3: Troubleshooting
1. Debug failed transactions
2. Investigate user issues
3. Analyze patterns

---

## ⚡ Performance Tips

- Be specific with IDs (user_id, transaction_id)
- Include context in queries
- Use exact error messages for troubleshooting
- Ask one main question per query (agent can handle complex ones too)

---

## 🎯 Most Common Queries

```bash
# Copy these and customize with actual IDs

# 1. Check user limit
What is the credit limit for user [USER_ID]?

# 2. Show transactions
Show recent transactions for user [USER_ID]

# 3. Debug error
User [USER_ID] is getting error "[ERROR_MESSAGE]", how to fix?

# 4. Failed transactions
Show all failed transactions in the last 24 hours

# 5. User status
Is user [USER_ID]'s account active?

# 6. How-to query
How do I increase a user's credit limit?
```

---

## 🚨 Emergency Debugging

If nothing works:

```bash
# 1. Check logs
tail -f lazypay_agent_logs.log

# 2. Test Confluence MCP
cd confluence-mcp-server
python3 client.py
> stats

# 3. Test MySQL MCP
cd mysql-mcp-server
python3 client.py
> What tables are in the database?

# 4. Verify AWS
aws sts get-caller-identity

# 5. Re-install packages
pip install --upgrade strands mcp boto3
```

---

## 💡 Pro Tips

1. **Use the launch script** - It checks everything automatically
2. **Start simple** - Try basic queries first
3. **Read responses carefully** - Agent provides source citations
4. **Check logs for debugging** - Very detailed logging enabled
5. **Update Confluence regularly** - Re-index when docs change

---

Happy querying! 🎉

For complete documentation, see [LAZYPAY_AGENT_README.md](./LAZYPAY_AGENT_README.md)

