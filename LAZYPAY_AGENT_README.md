# LazyPay Support Agent 🚀

An intelligent AI agent that orchestrates multiple MCP (Model Context Protocol) servers to provide comprehensive support for LazyPay queries and troubleshooting.

## 🎯 What It Does

The LazyPay Support Agent is your AI-powered support assistant that:

1. **Understands** natural language queries about LazyPay
2. **Searches** Confluence knowledge base for procedures and documentation
3. **Queries** MySQL database for real-time user/transaction data
4. **Combines** information from multiple sources
5. **Provides** comprehensive, actionable answers

## 🏗️ Architecture

```
                    LazyPay Support Agent
                 (Orchestrator - Claude Sonnet)
                             │
                             │
           ┌─────────────────┼─────────────────┐
           │                 │                 │
           ▼                 ▼                 ▼
    ┌───────────┐    ┌─────────────┐   ┌─────────────┐
    │Confluence │    │    MySQL    │   │   Kibana    │
    │    MCP    │    │     MCP     │   │ MCP (Future)│
    │           │    │             │   │             │
    │ Knowledge │    │  Real-time  │   │    Logs     │
    │   Base    │    │    Data     │   │   Search    │
    └───────────┘    └─────────────┘   └─────────────┘
```

## ⚡ Quick Start

### Prerequisites

- Python 3.9+
- AWS Credentials configured (for Bedrock)
- Both MCP servers configured

### Installation

```bash
# 1. Install dependencies
pip install strands mcp boto3

# 2. Verify MCP configurations are set up
#    - confluence-mcp-server/mcp.json
#    - mysql-mcp-server/mcp.json

# 3. Ensure Confluence is indexed
cd confluence-mcp-server
python3 client.py index ALPHA
cd ..

# 4. Run the agent
python3 lazypay_agent.py
```

That's it! Start asking questions.

## 💬 Example Queries

### Information Queries
```
What is LazyPay?
How does the credit approval process work?
Explain late payment fees
```

### User Queries
```
What is the credit limit for user 12345?
Show transaction history for user 67890
Is user 12345's account active?
```

### Troubleshooting
```
User 12345 is getting error 'Limit Exceeded', how to fix?
Why was transaction TXN001 declined?
User can't make purchase, diagnose the issue
```

### Analytics
```
Show all failed transactions in the last 24 hours
What's the average transaction amount today?
Show top 10 users by transaction volume
```

## 🔄 How It Works

### Workflow Example

**User asks**: "User 67890 is getting 'Transaction Failed' error"

1. **Agent queries Confluence** → Finds "Transaction Failed Troubleshooting Guide"
2. **Confluence says** → "Check user status, available limit, recent transactions"
3. **Agent queries MySQL** → Gets user data, credit limits, transaction history
4. **Agent analyzes data** → Identifies issue (e.g., insufficient limit)
5. **Agent responds** → Provides diagnosis, current status, and resolution steps

All in one seamless interaction!

## 📚 Documentation

- **[Complete Usage Guide](./LAZYPAY_AGENT_USAGE.md)** - Detailed examples and advanced usage
- **[Configuration Guide](#configuration)** - Setting up the agent
- **[Troubleshooting](#troubleshooting)** - Common issues and solutions

## 🔧 Configuration

### Confluence MCP (`confluence-mcp-server/mcp.json`)

```json
{
    "command": "python3",
    "args": ["server.py"],
    "env": {
        "CONFLUENCE_URL": "https://your-domain.atlassian.net",
        "CONFLUENCE_USERNAME": "your-email@domain.com",
        "CONFLUENCE_API_TOKEN": "your-api-token",
        "CONFLUENCE_SPACES": "ALPHA",
        "AWS_REGION": "ap-south-1",
        "BEDROCK_EMBEDDING_MODEL": "amazon.titan-embed-text-v2:0",
        "BEDROCK_LLM_MODEL": "apac.anthropic.claude-sonnet-4-20250514-v1:0"
    }
}
```

### MySQL MCP (`mysql-mcp-server/mcp.json`)

```json
{
    "command": "python",
    "args": ["server.py"],
    "env": {
        "MYSQL_HOST": "localhost",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "your-user",
        "MYSQL_PASSWORD": "your-password",
        "MYSQL_DATABASE": "lazypay"
    }
}
```

## 🐛 Troubleshooting

### Agent won't start

1. Check if MCP config files exist
2. Verify AWS credentials: `aws sts get-caller-identity`
3. Test MCP servers individually:
   ```bash
   cd mysql-mcp-server && python3 client.py
   cd confluence-mcp-server && python3 client.py
   ```

### Confluence returns no results

```bash
# Re-index Confluence pages
cd confluence-mcp-server
python3 client.py index ALPHA

# Check stats
python3 client.py
> stats
```

### Database errors

1. Verify MySQL is running: `mysql -u user -p`
2. Check credentials in `mysql-mcp-server/mcp.json`
3. Test connection: `cd mysql-mcp-server && python3 test_connection.py`

## 📊 Monitoring

### Log Files

- `lazypay_agent_logs.log` - Agent operations
- `confluence-mcp-server/app_logs.log` - Confluence queries
- `mysql-mcp-server/app_logs.log` - Database queries

### View logs in real-time

```bash
tail -f lazypay_agent_logs.log
```

## 🎯 Features

### Current Features ✅

- Natural language query understanding
- Confluence knowledge base search
- MySQL database queries
- Intelligent SQL generation
- Multi-source response synthesis
- Context-aware decision making
- Comprehensive error handling
- Detailed logging

### Future Features 🔮

- **Kibana MCP** - Log search and analysis
- **API Integration** - Trigger actions programmatically
- **Multi-turn conversations** - Remember context
- **Proactive alerts** - Anomaly detection
- **Auto-remediation** - Fix issues automatically

## 🎓 Learning Path

### Beginner Queries

Start with these to understand capabilities:

1. `help` - See available commands
2. `What is LazyPay?` - Test Confluence search
3. `What tables are in the database?` - Test MySQL connection

### Intermediate Queries

Once comfortable:

1. `What is the credit limit for user [USER_ID]?`
2. `Show transaction history for user [USER_ID]`
3. `Show all pending transactions`

### Advanced Queries

For power users:

1. `User [ID] is getting error '[ERROR]', how to fix?`
2. `Show all failed transactions in last 24 hours with failure reasons`
3. `Analyze transaction patterns for high-value users`

## 💡 Best Practices

### ✅ Do's

- Be specific with user IDs and transaction IDs
- Include error messages when troubleshooting
- Ask for explanations when needed
- Use natural language (no SQL required!)

### ❌ Don'ts

- Don't write SQL manually (agent does it)
- Don't skip context (be descriptive)
- Don't ask multiple unrelated questions together

## 🚀 Performance

- **Average Response Time**: 3-5 seconds
- **Confluence Search**: < 1 second
- **Database Query**: < 1 second
- **End-to-End**: 2-5 seconds

## 🔐 Security

- All database queries are read-only by default
- Confluence access uses API tokens (not passwords)
- AWS credentials managed through boto3 profiles
- No sensitive data logged

## 🤝 Contributing

### Adding New MCP Servers

To add a new MCP server (e.g., Kibana):

1. Create MCP server with proper tools
2. Add configuration to `lazypay_agent.py`
3. Update `ORCHESTRATOR_SYSTEM_PROMPT` with new capabilities
4. Test integration

### Enhancing Prompts

The agent's intelligence comes from well-crafted prompts. Key prompts:

- `ORCHESTRATOR_SYSTEM_PROMPT` - Main agent logic
- `generate_sql_from_requirements` - SQL generation
- Confluence MCP system prompt (in server.py)

## 📞 Support

### Getting Help

1. Check [LAZYPAY_AGENT_USAGE.md](./LAZYPAY_AGENT_USAGE.md) for detailed examples
2. Review logs for specific errors
3. Test individual MCP servers
4. Verify all configurations

### Common Issues

| Issue | Solution |
|-------|----------|
| "Could not load MCP configurations" | Check file paths and permissions |
| "Confluence returns no results" | Re-index pages |
| "Database connection failed" | Verify MySQL credentials |
| "Bedrock access denied" | Check AWS credentials |

## 📝 License

This project is part of the hackathon-humblers repository.

## 🎉 Acknowledgments

Built with:
- **Strands** - Agent framework
- **AWS Bedrock** - Claude Sonnet & Haiku models
- **MCP (Model Context Protocol)** - Tool integration
- **ChromaDB** - Vector storage for Confluence

---

## 📖 Additional Resources

- **[Complete Usage Guide](./LAZYPAY_AGENT_USAGE.md)** - Comprehensive examples and scenarios
- **Confluence MCP README** - `confluence-mcp-server/README.md`
- **MySQL MCP README** - `mysql-mcp-server/README.md`

---

Made with ❤️ for LazyPay Support Team
