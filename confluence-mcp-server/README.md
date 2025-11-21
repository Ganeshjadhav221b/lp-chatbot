# Confluence MCP Server with AWS Bedrock

An intelligent RAG (Retrieval Augmented Generation) system for querying Confluence documentation using natural language, powered by Model Context Protocol (MCP), AWS Bedrock, and vector search.

## 🌟 Features

- **Natural Language Queries**: Ask questions about your Confluence docs in plain English
- **Vector Search**: Semantic search using AWS Bedrock Titan Embeddings
- **RAG Architecture**: Retrieves relevant context before generating answers
- **AWS Bedrock Integration**: 
  - **Titan Embeddings V2** for document vectorization (1024-dimensional)
  - **Claude 3.5 Sonnet** for intelligent query processing and response generation
- **Multi-Space Support**: Index and search across multiple Confluence spaces
- **MCP Protocol**: Standardized AI-tool communication
- **Persistent Vector Storage**: ChromaDB for efficient similarity search
- **Interactive CLI**: Real-time conversation with your documentation

## 🏗️ Architecture

```
┌─────────────┐         ┌──────────────────┐
│    User     │◄───────►│  Client (Agent)  │
│    (CLI)    │         │  Claude 3.5      │
└─────────────┘         └──────────────────┘
                               │
                               │ Strands Agents
                               │
                        ┌──────────────────┐
                        │   MCP Client     │
                        │  (Strands Tools) │
                        └──────────────────┘
                               │
                        MCP Protocol
                               │
                        ┌──────────────────┐
                        │   MCP Server     │
                        │   (server.py)    │
                        └──────────────────┘
                               │
                    ┌──────────┴──────────┐
                    │                     │
             ┌──────▼──────┐      ┌──────▼──────┐
             │  Confluence │      │ Vector Store │
             │     API     │      │  (ChromaDB)  │
             └─────────────┘      └──────────────┘
                                         │
                                  ┌──────▼──────┐
                                  │   Bedrock   │
                                  │  Embeddings │
                                  └─────────────┘
```

## 📋 Prerequisites

- **Python**: 3.10 or higher
- **Confluence**: Cloud instance with API access
- **AWS Account**: With Bedrock enabled in Mumbai region (ap-south-1)
- **AWS Credentials**: Configured with Bedrock permissions
- **Confluence API Token**: From your Confluence account settings

## 🚀 Installation

### 1. Navigate to Directory

```bash
cd confluence-mcp-server
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Confluence Credentials

Edit `mcp.json` with your Confluence details:

```json
{
    "command": "python3",
    "args": ["server.py"],
    "env": {
        "CONFLUENCE_URL": "https://your-company.atlassian.net",
        "CONFLUENCE_USERNAME": "your-email@company.com",
        "CONFLUENCE_API_TOKEN": "your_confluence_api_token",
        "CONFLUENCE_SPACES": "SPACE1,SPACE2",
        "AWS_REGION": "ap-south-1",
        "BEDROCK_EMBEDDING_MODEL": "amazon.titan-embed-text-v2:0",
        "BEDROCK_LLM_MODEL": "anthropic.claude-3-5-sonnet-20241022-v2:0",
        "VECTOR_DB_PATH": "./vector_db",
        "TOP_K_RESULTS": "5"
    }
}
```

### 4. Configure AWS Credentials

```bash
# Option 1: AWS CLI
aws configure --profile default
# Enter your AWS credentials and set region to ap-south-1

# Option 2: Environment variables
export AWS_ACCESS_KEY_ID="your_access_key"
export AWS_SECRET_ACCESS_KEY="your_secret_key"
export AWS_DEFAULT_REGION="ap-south-1"
```

### 5. Get Confluence API Token

1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
2. Click "Create API token"
3. Copy the token and add it to `mcp.json`

## 💻 Usage

### Index Confluence Spaces

Before querying, you need to index your Confluence spaces:

```bash
# Index specific spaces
python client.py index TECH,DOCS,PROJ

# Or index spaces from mcp.json configuration
python client.py index
```

This will:
1. Fetch all pages from specified spaces
2. Clean and chunk the content
3. Generate embeddings using Bedrock Titan
4. Store vectors in ChromaDB

### Interactive Mode

Start the interactive assistant:

```bash
python client.py
```

### Example Queries

Once in interactive mode, ask questions naturally:

```
> What is our deployment process?

> How do we handle authentication in our API?

> Show me documentation about database migrations

> What are the best practices for code reviews?

> Where can I find information about our CI/CD pipeline?

> Explain our security policies

> stats
(Shows vector store statistics)

> index NEWSPACE
(Indexes a new Confluence space)

> exit
(Quit the application)
```

### Single Query Mode

Run a single query from command line:

```bash
python client.py query "What is our deployment process?"
```

## 🧩 Components

### MCP Server (`server.py`)

Provides MCP tools for Confluence operations:

- **`search_confluence`**: Semantic search across indexed documents
- **`index_confluence_space`**: Index/re-index a Confluence space
- **`get_page_content`**: Retrieve specific page by ID
- **`list_spaces`**: List all available spaces
- **`get_vector_store_stats`**: Get indexing statistics
- **`clear_vector_store`**: Clear all indexed data

### MCP Client (`client.py`)

Orchestrates the query flow:

1. Receives user question
2. Agent uses MCP tools to search Confluence
3. Retrieves relevant document chunks
4. Claude 3.5 Sonnet synthesizes answer with sources
5. Presents formatted response to user

### Confluence Client (`confluence_client.py`)

Handles Confluence API interactions:
- Fetch spaces and pages
- Search using CQL
- Handle pagination and rate limiting
- Extract and clean content

### Vector Store (`vector_store.py`)

Manages ChromaDB operations:
- Store document embeddings
- Similarity search
- Metadata filtering
- Statistics and management

### Embeddings (`embeddings.py`)

AWS Bedrock Titan Embeddings integration:
- Generate 1024-dimensional vectors
- Batch processing
- Retry logic for reliability

### Utility (`utility.py`)

Helper functions:
- Text chunking with overlap
- HTML cleaning
- Logging and formatting
- Configuration management

## 🔧 Configuration

### Environment Variables

All configuration can be done via environment variables or `mcp.json`:

```bash
# Confluence
CONFLUENCE_URL=https://your-domain.atlassian.net
CONFLUENCE_USERNAME=your-email@company.com
CONFLUENCE_API_TOKEN=your_token
CONFLUENCE_SPACES=SPACE1,SPACE2

# AWS
AWS_REGION=ap-south-1
BEDROCK_EMBEDDING_MODEL=amazon.titan-embed-text-v2:0
BEDROCK_LLM_MODEL=anthropic.claude-3-5-sonnet-20241022-v2:0

# Vector Store
VECTOR_DB_PATH=./vector_db
VECTOR_COLLECTION_NAME=confluence_docs
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RESULTS=5
```

### Chunking Strategy

- **CHUNK_SIZE**: Characters per chunk (default: 1000)
- **CHUNK_OVERLAP**: Overlap between chunks (default: 200)
- Respects sentence boundaries for better context

### Search Configuration

- **TOP_K_RESULTS**: Number of similar chunks to retrieve (default: 5)
- **SIMILARITY_THRESHOLD**: Minimum similarity score (configurable)

## 📁 Project Structure

```
confluence-mcp-server/
├── server.py                 # MCP server implementation
├── client.py                 # MCP client with Strands Agents
├── confluence_client.py      # Confluence API wrapper
├── vector_store.py           # ChromaDB vector database
├── embeddings.py             # AWS Bedrock embeddings
├── utility.py                # Helper functions
├── mcp.json                  # MCP server configuration
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── vector_db/                # Vector database (generated)
└── app_logs.log              # Application logs (generated)
```

## 🔍 How It Works

### Indexing Flow

1. **Fetch Pages**: Retrieve pages from Confluence via API
2. **Clean Content**: Strip HTML and extract plain text
3. **Chunk Text**: Split into overlapping chunks (preserves context)
4. **Generate Embeddings**: Use Bedrock Titan to vectorize chunks
5. **Store Vectors**: Save to ChromaDB with metadata

### Query Flow

1. **User Question**: User asks in natural language
2. **Generate Query Embedding**: Vectorize the question
3. **Similarity Search**: Find top-k relevant chunks
4. **Context Assembly**: Combine relevant chunks with metadata
5. **LLM Generation**: Claude synthesizes answer from context
6. **Source Citation**: Include page titles and URLs

## 🛠️ Troubleshooting

### Confluence Connection Issues

**Problem**: "Failed to connect to Confluence"

```bash
# Verify credentials
# Check that your API token is valid and has proper permissions
# Ensure the Confluence URL is correct (include https://)
```

**Problem**: "No pages found in space"

```bash
# Verify the space key is correct (case-sensitive)
# Check that you have permissions to access the space
# Ensure the space contains pages
```

### AWS Bedrock Issues

**Problem**: "Bedrock access denied"

```bash
# Verify AWS credentials
aws sts get-caller-identity

# Check Bedrock model access in AWS Console
# Navigate to Bedrock > Model access
# Ensure Titan Embeddings and Claude are enabled

# Verify region is ap-south-1 (Mumbai)
```

**Problem**: "Model not found"

```bash
# Some models may not be available in all regions
# Check AWS Bedrock documentation for regional availability
# Mumbai (ap-south-1) supports most Bedrock models
```

### Vector Store Issues

**Problem**: "ChromaDB initialization failed"

```bash
# Check disk space
df -h

# Ensure write permissions
chmod -R 755 vector_db/

# Clear and reinitialize
rm -rf vector_db/
python client.py index
```

### Performance Issues

**Problem**: "Indexing is slow"

- Confluence API has rate limits (respect them)
- Large spaces take time (hundreds of pages)
- Bedrock API has quotas (check AWS console)
- Consider indexing spaces separately

**Problem**: "Queries are slow"

- First query initializes Bedrock connection (slower)
- Subsequent queries are faster
- Check AWS region latency
- Consider increasing `TOP_K_RESULTS` if not finding answers

## 📊 AWS Bedrock Models

### Titan Embeddings V2

- **Model ID**: `amazon.titan-embed-text-v2:0`
- **Dimensions**: 1024
- **Max Input**: 8,000 tokens
- **Use Case**: Document vectorization

### Claude 3.5 Sonnet

- **Model ID**: `anthropic.claude-3-5-sonnet-20241022-v2:0`
- **Context Window**: 200K tokens
- **Use Case**: Query understanding and response generation

## 🔐 Security Considerations

- **Never commit `mcp.json` with real credentials** to version control
- Store API tokens securely (use environment variables in production)
- Implement proper IAM roles for AWS access
- Use read-only Confluence API tokens when possible
- Regularly rotate API tokens and credentials
- Implement rate limiting for production use
- Consider encryption at rest for vector database

## 📚 Dependencies

- **strands-agents**: AI agent orchestration
- **strands-agents-tools**: MCP support for agents
- **mcp**: Model Context Protocol
- **boto3**: AWS SDK for Bedrock
- **chromadb**: Vector database
- **atlassian-python-api**: Confluence API client
- **beautifulsoup4**: HTML parsing
- **tenacity**: Retry logic

## 🎯 Use Cases

1. **Developer Onboarding**: New team members can query docs instantly
2. **Technical Support**: Quick answers from internal knowledge base
3. **Project Documentation**: Find specs and requirements easily
4. **Compliance & Policies**: Search through policy documents
5. **API Documentation**: Query endpoint specs and examples
6. **Troubleshooting Guides**: Find solutions to common problems

## 🚧 Known Limitations

- **Confluence Cloud Only**: Currently supports Confluence Cloud API
- **Text Only**: Doesn't process images or attachments yet
- **English Optimized**: Best results with English content
- **Rate Limits**: Subject to Confluence and AWS API limits
- **Cost**: AWS Bedrock charges apply (monitor usage)

## 🔄 Future Enhancements

- [ ] Support for attachments (PDFs, Word docs)
- [ ] Multi-language support
- [ ] Scheduled re-indexing
- [ ] Query history and analytics
- [ ] Fine-tuned ranking models
- [ ] Support for Confluence Data Center/Server
- [ ] Web UI for easier interaction
- [ ] Slack/Teams integration
- [ ] Incremental updates (only changed pages)

## 💡 Tips

- **Start with one space** to test the setup
- **Use specific questions** for better results
- **Check stats regularly** to monitor indexing
- **Re-index periodically** to get latest content
- **Use labels/tags** in Confluence for better organization
- **Review logs** (`app_logs.log`) for debugging
- **Monitor AWS costs** in the Billing dashboard

## 📄 License

This project is provided as-is for educational and demonstration purposes.

## 🤝 Contributing

Areas for contribution:
- Support for more document formats
- Improved chunking strategies
- Query optimization
- UI/UX improvements
- Additional data sources integration

## 📞 Support

For issues:
1. Check logs in `app_logs.log`
2. Verify all credentials and permissions
3. Review AWS Bedrock quotas
4. Check Confluence API status

---

**Built with ❤️ using AWS Bedrock, MCP, and Strands Agents**

For questions about:
- **AWS Bedrock**: https://docs.aws.amazon.com/bedrock/
- **MCP Protocol**: https://github.com/modelcontextprotocol
- **Confluence API**: https://developer.atlassian.com/cloud/confluence/rest/


