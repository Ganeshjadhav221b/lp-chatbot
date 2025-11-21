# Getting Started with Confluence MCP Server

## 🎯 What You Have

A complete **RAG (Retrieval Augmented Generation)** system that lets you ask questions about your Confluence documentation in natural language!

## 🏗️ System Overview

```
Your Question → AI Agent → Search Confluence Docs → AWS Bedrock → Get Answer with Sources
```

**Key Features:**
- 🔍 Semantic search (understands meaning, not just keywords)
- 🤖 AI-powered answers using AWS Bedrock Claude
- 📚 Searches across all your indexed Confluence spaces
- 🎯 Provides source citations with URLs
- 💬 Interactive chat interface

## 📦 What's Included

### Core Files (Don't modify unless you know what you're doing)
- `server.py` - MCP server that handles Confluence operations
- `client.py` - Interactive AI assistant
- `confluence_client.py` - Connects to Confluence API
- `vector_store.py` - Vector database for semantic search
- `embeddings.py` - AWS Bedrock integration for embeddings
- `utility.py` - Helper functions

### Configuration Files
- `mcp.json` - **YOU NEED TO EDIT THIS** with your credentials
- `mcp.json.template` - Template for reference
- `requirements.txt` - Python dependencies

### Documentation
- `README.md` - Complete documentation
- `QUICKSTART.md` - 5-minute setup guide
- `PROJECT_SUMMARY.md` - Technical overview
- `GETTING_STARTED.md` - This file

### Scripts
- `setup.sh` - Automated setup (run once)
- `test_setup.py` - Verify your configuration

## 🚀 Quick Start (3 Steps)

### Step 1: Get Your Credentials (5 minutes)

#### A. Confluence API Token
1. Go to: https://id.atlassian.com/manage-profile/security/api-tokens
2. Click "Create API token"
3. Name it: "MCP Server"
4. **Copy the token** (you won't see it again!)

#### B. AWS Credentials
1. Log into AWS Console
2. Go to IAM → Users → Your User → Security Credentials
3. Create Access Key
4. **Copy both** Access Key ID and Secret Access Key

#### C. Enable Bedrock Models
1. AWS Console → Bedrock → Model access (Mumbai/ap-south-1 region)
2. Click "Manage model access"
3. Enable:
   - ✅ Amazon Titan Embeddings V2
   - ✅ Claude 3.5 Sonnet
4. Save changes

### Step 2: Configure (2 minutes)

Edit `mcp.json` and replace these values:

```json
{
    "env": {
        "CONFLUENCE_URL": "https://YOUR-COMPANY.atlassian.net",
        "CONFLUENCE_USERNAME": "your-email@company.com",
        "CONFLUENCE_API_TOKEN": "paste-token-from-step-1A",
        "CONFLUENCE_SPACES": "TECH,DOCS",
        ...
    }
}
```

**Find your Confluence space key:**
- Go to your Confluence space
- Look at the URL: `https://company.atlassian.net/wiki/spaces/TECH/...`
- `TECH` is the space key

Set AWS credentials:
```bash
export AWS_ACCESS_KEY_ID="your-key-from-step-1B"
export AWS_SECRET_ACCESS_KEY="your-secret-from-step-1B"
export AWS_DEFAULT_REGION="ap-south-1"
```

### Step 3: Install & Test (3 minutes)

```bash
# Navigate to the directory
cd confluence-mcp-server

# Install dependencies
pip install -r requirements.txt

# Test your configuration
python test_setup.py
```

If you see "✅ All tests passed!" → You're ready!

## 🎮 How to Use

### First Time: Index Your Docs

Before you can query, you need to index (vectorize) your Confluence pages:

```bash
# Index a specific space
python client.py index TECH

# Index multiple spaces at once
python client.py index TECH,DOCS,PROJ
```

**What happens during indexing:**
1. Fetches all pages from the space(s)
2. Cleans and chunks the content
3. Generates embeddings using AWS Bedrock
4. Stores in local vector database

**Time:** 
- Small space (10 pages): ~1 minute
- Medium space (50 pages): ~5 minutes
- Large space (200+ pages): ~15 minutes

### Interactive Mode (Recommended)

```bash
python client.py
```

**Example conversation:**

```
> What is our deployment process?

Based on your Confluence documentation:

Our deployment process follows these steps:
1. Code review and approval
2. Merge to main branch
3. Automated CI/CD pipeline runs tests
4. Deployment to staging environment
5. QA validation
6. Production deployment

Sources:
- "Deployment Guide" (TECH space)
  https://company.atlassian.net/wiki/spaces/TECH/pages/123456

> How do we handle API authentication?

> exit
```

### Single Query Mode

Quick one-off questions:

```bash
python client.py query "What is our security policy?"
```

### Special Commands

```bash
# While in interactive mode:
> stats                    # Show indexing statistics
> index NEWSPACE          # Index another space
> exit                    # Quit
```

## 🔧 Common Tasks

### Re-index a Space (to get latest updates)

```bash
# This will fetch and re-index all pages
python client.py index TECH
```

Or in interactive mode:
```
> index TECH
```

### Check What's Indexed

```bash
python client.py

> stats

# Shows:
# - Total indexed chunks
# - Number of unique pages
# - Number of spaces
# - Which spaces are indexed
```

### Search Specific Space Only

In your query, mention the space:

```
> What is our deployment process in the TECH space?
```

The AI will automatically filter to that space.

## 💡 Tips for Better Results

### 1. Ask Clear, Specific Questions
✅ Good: "What are the steps for database migration?"
❌ Bad: "database"

### 2. Be Conversational
✅ Good: "How do we handle user authentication in our API?"
❌ Bad: "auth api"

### 3. Reference Topics
✅ Good: "Show me documentation about our CI/CD pipeline"
❌ Bad: "ci cd"

### 4. Follow Up Questions
The AI remembers context in the conversation:
```
> What is our deployment process?
> Which team is responsible for that?
> How often do we deploy?
```

### 5. Request Specific Formats
```
> Give me a bullet-point summary of our security policies
> List all the API endpoints we have
> Explain our onboarding process step by step
```

## 🐛 Troubleshooting

### "Failed to connect to Confluence"
**Fix:**
1. Check your `CONFLUENCE_URL` in `mcp.json` (must include https://)
2. Verify your API token is correct
3. Ensure you have access to the space

### "Bedrock access denied"
**Fix:**
1. Verify AWS credentials: `aws sts get-caller-identity`
2. Check you enabled models in Bedrock console
3. Confirm region is set to `ap-south-1`

### "No results found"
**Fix:**
1. Make sure you indexed the space first
2. Try rephrasing your question
3. Check if the information exists in your Confluence

### "Module not found" errors
**Fix:**
```bash
pip install -r requirements.txt
```

### Server won't start
**Fix:**
```bash
# Run the test script to diagnose
python test_setup.py
```

## 📊 Understanding Costs

### AWS Bedrock Pricing (Mumbai region)

**Indexing (one-time per space):**
- 100 pages ≈ $0.05
- 1000 pages ≈ $0.50

**Querying (ongoing):**
- Per query: ~$0.01-0.02
- 100 queries: ~$1-2

**Monthly estimate:**
- Index 500 pages once: $0.25
- 50 queries per day: $30-40/month

**Tip:** Index once, query many times to optimize costs!

## 🎓 Next Steps

### Beginner
1. ✅ Index your first space
2. ✅ Ask simple questions
3. ✅ Try different phrasings
4. ✅ Check source citations

### Intermediate
1. Index multiple spaces
2. Use space-specific queries
3. Experiment with follow-up questions
4. Monitor stats and re-index periodically

### Advanced
1. Integrate with your workflow (scripts)
2. Customize chunking strategy
3. Adjust similarity threshold
4. Build automation around it

## 📚 Documentation Reference

- **Quick Setup**: See `QUICKSTART.md`
- **Full Documentation**: See `README.md`
- **Technical Details**: See `PROJECT_SUMMARY.md`
- **This Guide**: `GETTING_STARTED.md`

## 🆘 Need Help?

1. **Check logs**: `cat app_logs.log`
2. **Run diagnostics**: `python test_setup.py`
3. **Review README**: Contains detailed troubleshooting
4. **AWS Bedrock Docs**: https://docs.aws.amazon.com/bedrock/
5. **Confluence API Docs**: https://developer.atlassian.com/cloud/confluence/

## ✅ Success Checklist

Before using:
- [ ] Credentials configured in `mcp.json`
- [ ] AWS credentials set (environment variables or `aws configure`)
- [ ] Bedrock models enabled in AWS Console
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Test setup passes (`python test_setup.py`)
- [ ] At least one space indexed

Ready to use:
- [ ] Interactive mode starts without errors
- [ ] Queries return relevant results
- [ ] Sources are cited with URLs
- [ ] Response time is acceptable

## 🎉 You're All Set!

Your Confluence MCP Server is ready to go. Start asking questions about your documentation!

```bash
python client.py
```

**Happy querying! 🚀**

---

**Pro Tip**: Bookmark this file for quick reference. You'll come back to it!


