# Confluence MCP Server - Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites Checklist

- [ ] Python 3.10+ installed
- [ ] AWS Account with Bedrock access
- [ ] Confluence Cloud instance
- [ ] Confluence API token

## Step 1: Install Dependencies (2 minutes)

```bash
cd confluence-mcp-server
pip install -r requirements.txt
```

## Step 2: Get Confluence API Token (2 minutes)

1. Go to: https://id.atlassian.com/manage-profile/security/api-tokens
2. Click "Create API token"
3. Name it "MCP Server"
4. Copy the token (save it somewhere safe)

## Step 3: Configure AWS (1 minute)

```bash
# Set your AWS credentials
export AWS_ACCESS_KEY_ID="your-key"
export AWS_SECRET_ACCESS_KEY="your-secret"
export AWS_DEFAULT_REGION="ap-south-1"

# Or use AWS CLI
aws configure
```

**Important**: In AWS Console, go to Bedrock and enable:
- Amazon Titan Embeddings V2
- Claude 3.5 Sonnet

## Step 4: Configure Confluence (2 minutes)

Edit `mcp.json`:

```json
{
    "command": "python3",
    "args": ["server.py"],
    "env": {
        "CONFLUENCE_URL": "https://YOUR-COMPANY.atlassian.net",
        "CONFLUENCE_USERNAME": "your-email@company.com",
        "CONFLUENCE_API_TOKEN": "paste-your-token-here",
        "CONFLUENCE_SPACES": "TECH",
        "AWS_REGION": "ap-south-1",
        "BEDROCK_EMBEDDING_MODEL": "amazon.titan-embed-text-v2:0",
        "BEDROCK_LLM_MODEL": "anthropic.claude-3-5-sonnet-20241022-v2:0"
    }
}
```

Replace:
- `YOUR-COMPANY` with your Confluence domain
- `your-email@company.com` with your Confluence email
- `paste-your-token-here` with your API token from Step 2
- `TECH` with your Confluence space key

## Step 5: Index Your First Space (3-5 minutes)

```bash
# Replace TECH with your actual space key
python client.py index TECH
```

This will:
- Fetch all pages from the space
- Generate embeddings
- Store in vector database

## Step 6: Start Querying! (Instant)

```bash
python client.py
```

Try these example queries:

```
> What is our deployment process?

> How do we handle authentication?

> Show me information about our API

> stats
(Shows indexing statistics)

> exit
(Quit)
```

## Troubleshooting

### "Failed to connect to Confluence"
- Check your Confluence URL (must include https://)
- Verify your API token is correct
- Ensure you have access to the space

### "Bedrock access denied"
```bash
# Check AWS credentials
aws sts get-caller-identity

# Check region
echo $AWS_DEFAULT_REGION
# Should be: ap-south-1
```

### "No results found"
- Make sure you indexed the space first
- Try rephrasing your question
- Check if the information exists in that space

## What's Next?

1. **Index more spaces**:
   ```bash
   python client.py index SPACE1,SPACE2,SPACE3
   ```

2. **Single query mode**:
   ```bash
   python client.py query "your question here"
   ```

3. **Read the full README** for advanced features

## Common Space Keys

Find your space key:
1. Go to your Confluence space
2. Look at the URL: `https://company.atlassian.net/wiki/spaces/TECH/...`
3. The space key is `TECH` in this example

## Cost Estimate

AWS Bedrock pricing (ap-south-1):
- **Titan Embeddings**: ~$0.0001 per 1K tokens
- **Claude 3.5 Sonnet**: ~$0.003 per 1K input tokens

Example: Indexing 100 pages (50K tokens total) + 10 queries:
- Indexing: ~$0.05
- Queries: ~$0.03
- **Total**: ~$0.08

(Prices are approximate, check AWS pricing for exact rates)

## Support

Need help?
- Check `app_logs.log` for detailed error messages
- Review the full README.md
- Ensure all prerequisites are met

---

**Ready to go!** 🎉

Start with simple questions and explore from there. The AI assistant will search your Confluence docs and provide answers with source citations.


