# LazyPay Agent - Architecture Documentation

## 🏛️ System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          USER INTERFACE                              │
│                    (CLI - Natural Language)                          │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               │ User Query
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    LAZYPAY SUPPORT AGENT                             │
│                      (lazypay_agent.py)                              │
│                                                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  Orchestrator (Claude Sonnet 4)                            │    │
│  │  • Query Understanding                                      │    │
│  │  • Intent Classification                                    │    │
│  │  • Decision Making                                          │    │
│  │  • Tool Selection & Routing                                 │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  Custom Tools                                               │    │
│  │  • generate_sql_from_requirements (Claude Haiku)            │    │
│  │  • query_confluence_knowledge                               │    │
│  │  • execute_database_query                                   │    │
│  └────────────────────────────────────────────────────────────┘    │
└────────────┬──────────────────────────────┬────────────────────────┘
             │                              │
             │ MCP Protocol                 │ MCP Protocol
             │ (stdio)                      │ (stdio)
             │                              │
     ┌───────▼──────────┐          ┌───────▼──────────┐
     │                  │          │                  │
     │  CONFLUENCE MCP  │          │    MYSQL MCP     │
     │     SERVER       │          │     SERVER       │
     │                  │          │                  │
     └───────┬──────────┘          └───────┬──────────┘
             │                              │
             │                              │
     ┌───────▼──────────┐          ┌───────▼──────────┐
     │                  │          │                  │
     │  Vector Store    │          │  MySQL Database  │
     │  (ChromaDB)      │          │   (lazypay DB)   │
     │                  │          │                  │
     │  • Embeddings    │          │  • users         │
     │  • Semantic      │          │  • transactions  │
     │    Search        │          │  • merchants     │
     │                  │          │  • etc.          │
     │                  │          │                  │
     └───────┬──────────┘          └──────────────────┘
             │
             │
     ┌───────▼──────────┐
     │                  │
     │   Confluence     │
     │   (Atlassian)    │
     │                  │
     │  • Documentation │
     │  • Procedures    │
     │  • Guides        │
     └──────────────────┘
```

---

## 🔄 Request Flow Diagram

### Scenario: User Troubleshooting Query

```
┌─────────┐
│  User   │  "User 12345 is getting 'Limit Exceeded' error"
└────┬────┘
     │
     │ (1) Input
     ▼
┌─────────────────────────────────────────────┐
│   LazyPay Agent (Orchestrator)              │
│                                             │
│   ▶ Understands: Troubleshooting query     │
│   ▶ Identifies: user_id=12345, error type  │
│   ▶ Plans: Query Confluence → Check DB     │
└─────┬───────────────────────┬───────────────┘
      │                       │
      │ (2) Search            │
      │ "Limit Exceeded"      │
      ▼                       │
┌──────────────────┐          │
│ Confluence MCP   │          │
│                  │          │
│  Vector Search   │          │
│  Returns: Guide  │          │
│  "Check user's   │          │
│   limit in DB"   │          │
└────┬─────────────┘          │
     │                        │
     │ (3) Guidance           │
     └────────────►           │
                   │          │
                   │ (4) Get Schema
                   │ "users table"
                   ▼          │
              ┌─────────────┐ │
              │ MySQL MCP   │ │
              │             │ │
              │ Returns:    │ │
              │ Schema info │ │
              └─────┬───────┘ │
                    │         │
                    │ (5)     │
                    └─────────┤
                              │
                    ┌─────────▼──────────┐
                    │  SQL Generator      │
                    │  (Claude Haiku)     │
                    │                     │
                    │  Generates:         │
                    │  SELECT user_id,    │
                    │    credit_limit,    │
                    │    available_limit  │
                    │  FROM users         │
                    │  WHERE user_id=12345│
                    └─────────┬───────────┘
                              │
                    ┌─────────▼──────────┐
                    │  MySQL MCP         │
                    │                    │
                    │  Executes Query    │
                    │  Returns:          │
                    │  {                 │
                    │    credit: 50000,  │
                    │    available: 2500 │
                    │  }                 │
                    └─────────┬──────────┘
                              │
                    ┌─────────▼──────────┐
                    │  Agent Synthesis   │
                    │                    │
                    │  Combines:         │
                    │  • Confluence guide│
                    │  • DB results      │
                    │  • Diagnosis       │
                    └─────────┬──────────┘
                              │
                    ┌─────────▼──────────┐
                    │  Response to User  │
                    │                    │
                    │  "User has ₹2,500  │
                    │   available, tried │
                    │   to spend ₹5,000  │
                    │                    │
                    │  Resolution:       │
                    │  1. Pay balance    │
                    │  2. Request limit  │
                    │     increase"      │
                    └────────────────────┘
```

---

## 🧩 Component Details

### 1. LazyPay Agent (Orchestrator)

**File**: `lazypay_agent.py`

**Responsibilities**:
- Parse and understand user queries
- Determine query type and intent
- Route to appropriate MCP servers
- Synthesize responses from multiple sources
- Handle errors and edge cases

**Key Components**:

```python
┌────────────────────────────────────────┐
│  Main Agent                             │
│                                        │
│  Model: Claude Sonnet 4                │
│  Role: Orchestration & Decision Making │
│                                        │
│  System Prompt:                        │
│  • Query understanding rules           │
│  • Decision protocol                   │
│  • Tool selection logic                │
│  • Response guidelines                 │
└────────────────────────────────────────┘

┌────────────────────────────────────────┐
│  Custom Tools                          │
│                                        │
│  @tool                                 │
│  generate_sql_from_requirements()      │
│    → Uses Claude Haiku                 │
│    → Generates MySQL queries           │
│                                        │
│  @tool                                 │
│  query_confluence_knowledge()          │
│    → Wrapper for Confluence MCP        │
│                                        │
│  @tool                                 │
│  execute_database_query()              │
│    → Wrapper for MySQL MCP             │
└────────────────────────────────────────┘
```

### 2. Confluence MCP Server

**File**: `confluence-mcp-server/server.py`

**Responsibilities**:
- Semantic search over Confluence docs
- Page indexing and embedding
- Vector storage management

**Tools Exposed**:
```python
search_confluence(query, top_k, space_key)
    → Returns relevant doc chunks with metadata

index_confluence_space(space_key, force_reindex)
    → Indexes all pages in a space

index_specific_pages(page_urls, page_ids)
    → Indexes specific pages

get_page_content(page_id)
    → Retrieves full page content

list_spaces()
    → Lists all Confluence spaces

get_vector_store_stats()
    → Returns indexing statistics
```

**Data Flow**:
```
Confluence Page → HTML Content
                ↓
           Clean Text (BeautifulSoup)
                ↓
           Text Chunks (800 chars, 150 overlap)
                ↓
           Embeddings (Titan Embed Text v2)
                ↓
           Vector Store (ChromaDB)
                ↓
           Semantic Search (on query)
```

### 3. MySQL MCP Server

**File**: `mysql-mcp-server/server.py`

**Responsibilities**:
- Execute SQL queries
- Provide schema information
- Query result formatting

**Tools Exposed**:
```python
execute_query(query)
    → Executes SQL and returns results

get_tables()
    → Lists all tables in database

get_table_schema(table_name)
    → Returns table structure

query_builder_helper(table_name)
    → Provides schema info for query building
```

**Data Flow**:
```
SQL Query → MySQL Connector
               ↓
          Query Execution
               ↓
          Result Set (dictionary)
               ↓
          JSON Formatting
               ↓
          Return to Agent
```

---

## 🔐 Security Architecture

### Authentication & Authorization

```
┌──────────────────────────────────────┐
│  Confluence Authentication           │
│                                      │
│  • API Token (not password)          │
│  • User: email address               │
│  • Environment variable storage      │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│  MySQL Authentication                │
│                                      │
│  • Username/Password                 │
│  • Read-only user recommended        │
│  • Environment variable storage      │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│  AWS Bedrock Authentication          │
│                                      │
│  • IAM credentials                   │
│  • boto3 profile                     │
│  • Region: ap-south-1                │
└──────────────────────────────────────┘
```

### Data Privacy

```
Agent Query Processing:
├─ User input: Not logged with PII
├─ SQL queries: Logged (for audit)
├─ Results: Logged (sanitized)
└─ AWS calls: Standard CloudWatch

Confluence:
├─ Pages indexed: Based on space permissions
├─ Embeddings: Stored locally
└─ Access: Via API token

MySQL:
├─ Queries: Read-only by default
├─ Write operations: Disabled in current version
└─ Connections: Encrypted if configured
```

---

## 📊 Data Flow Architecture

### Information Retrieval Flow

```
User Query
    │
    ▼
┌─────────────────────────────────────┐
│  Query Classification                │
│                                     │
│  Types:                             │
│  • Information (Confluence only)    │
│  • Data Retrieval (DB query)        │
│  • Troubleshooting (Both)           │
│  • Analytics (DB + analysis)        │
└──────────┬──────────────────────────┘
           │
           ▼
    ┌──────┴──────┐
    │             │
    ▼             ▼
┌─────────┐  ┌─────────┐
│Confluenc│  │  MySQL  │
│   MCP   │  │   MCP   │
└────┬────┘  └────┬────┘
     │            │
     └────┬───────┘
          │
          ▼
    ┌─────────────┐
    │  Synthesis  │
    └──────┬──────┘
           │
           ▼
    User Response
```

### Decision Tree

```
Query Received
    │
    ├─ Contains "What/How/Explain"
    │       └──► Confluence Search
    │              └──► Return Documentation
    │
    ├─ Contains "Show/Get/List" + Data Entity
    │       └──► Confluence for Guidance
    │              └──► MySQL for Data
    │                     └──► Combine & Return
    │
    ├─ Contains "Error/Problem/Issue"
    │       └──► Confluence for Troubleshooting
    │              └──► MySQL for Current State
    │                     └──► Diagnose & Return
    │
    └─ Contains "Top/Average/Count/Sum"
            └──► MySQL for Analytics
                   └──► Format & Return
```

---

## 🚀 Scalability Architecture

### Current: Single Instance

```
Single Agent Process
    ├─ Confluence MCP (subprocess)
    ├─ MySQL MCP (subprocess)
    └─ Agent logic (main process)
```

### Future: Multi-Instance

```
         Load Balancer
              │
    ┌─────────┼─────────┐
    │         │         │
    ▼         ▼         ▼
 Agent 1   Agent 2   Agent 3
    │         │         │
    └─────────┼─────────┘
              │
    ┌─────────┼─────────┐
    │         │         │
    ▼         ▼         ▼
Conf MCP  MySQL MCP  Kibana MCP
    │         │         │
    └─────────┼─────────┘
              │
         Shared State
```

### Horizontal Scaling

```
┌──────────────────────────────────────┐
│  Load Distribution Strategy          │
│                                      │
│  By Query Type:                      │
│  • Info queries → Agent Pool A       │
│  • Data queries → Agent Pool B       │
│  • Analytics → Agent Pool C          │
│                                      │
│  By User:                            │
│  • VIP users → Priority queue        │
│  • Standard → Normal queue           │
│                                      │
│  By Complexity:                      │
│  • Simple → Fast agents (Nova)       │
│  • Complex → Smart agents (Sonnet)   │
└──────────────────────────────────────┘
```

---

## 🔧 Deployment Architecture

### Development Environment

```
Local Machine
    ├─ lazypay_agent.py
    ├─ Confluence MCP (local)
    ├─ MySQL MCP (local)
    ├─ MySQL DB (localhost:3306)
    └─ AWS Bedrock (ap-south-1)
```

### Production Environment (Proposed)

```
                  Application Load Balancer
                            │
            ┌───────────────┼───────────────┐
            │               │               │
            ▼               ▼               ▼
      ECS Task 1      ECS Task 2      ECS Task 3
      (Agent +        (Agent +        (Agent +
       MCPs)           MCPs)           MCPs)
            │               │               │
            └───────────────┼───────────────┘
                            │
                    ┌───────┼───────┐
                    │       │       │
                    ▼       ▼       ▼
                   RDS   Aurora  Elasticache
                         Serverless
```

---

## 📡 Integration Points

### External Systems

```
LazyPay Agent
    │
    ├──► Confluence (Atlassian Cloud)
    │       • REST API
    │       • OAuth 2.0 / API Token
    │       • HTTPS
    │
    ├──► MySQL Database
    │       • MySQL Protocol
    │       • Username/Password
    │       • Port 3306
    │
    ├──► AWS Bedrock
    │       • boto3 SDK
    │       • IAM authentication
    │       • ap-south-1 region
    │
    └──► Future: Kibana
            • Elasticsearch API
            • API Key
            • HTTPS
```

### Internal Communication

```
Agent ←─MCP Protocol─→ Confluence MCP Server
         (stdio)
         (JSON-RPC)

Agent ←─MCP Protocol─→ MySQL MCP Server
         (stdio)
         (JSON-RPC)

All communication over stdio pipes
- Fast local communication
- No network overhead
- Process-level isolation
```

---

## 🎯 Performance Architecture

### Caching Strategy (Future)

```
┌─────────────────────────────────────┐
│  L1 Cache: In-Memory                │
│  • Recent queries (LRU, 100 items)  │
│  • TTL: 5 minutes                   │
│  • Hits: ~40% of queries            │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  L2 Cache: Redis                    │
│  • Frequent queries (1000 items)    │
│  • TTL: 1 hour                      │
│  • Hits: ~30% of queries            │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  L3: Fresh Query                    │
│  • Confluence + MySQL               │
│  • Hits: ~30% of queries            │
│  • Latency: 3-5 seconds             │
└─────────────────────────────────────┘
```

---

## 🔍 Monitoring Architecture

### Observability Stack

```
┌──────────────────────────────────────┐
│  Metrics (CloudWatch)                │
│  • Query count                       │
│  • Response time (p50, p95, p99)     │
│  • Error rate                        │
│  • MCP call counts                   │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│  Logs (CloudWatch Logs)              │
│  • Agent logs                        │
│  • MCP server logs                   │
│  • Error traces                      │
│  • Audit logs                        │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│  Tracing (X-Ray)                     │
│  • Request flow                      │
│  • Service dependencies              │
│  • Bottleneck identification         │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│  Alerting (SNS + PagerDuty)          │
│  • High error rate                   │
│  • Slow responses                    │
│  • MCP failures                      │
│  • Database connection issues        │
└──────────────────────────────────────┘
```

---

## 🎓 Summary

This architecture provides:

✅ **Modularity**: Independent, reusable components  
✅ **Scalability**: Easy to add new data sources  
✅ **Flexibility**: Can route queries intelligently  
✅ **Maintainability**: Clear separation of concerns  
✅ **Extensibility**: Simple to add new capabilities  

The design follows modern best practices:
- Microservices-style component isolation
- Standard protocols (MCP) for communication
- Cloud-native deployment model
- Comprehensive observability
- Security-first approach

Perfect foundation for an enterprise-grade support automation system!

