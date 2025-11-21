# Prompts Customization Guide

This guide explains how to customize the AI prompts for your MySQL chatbot.

## Overview

All AI prompts are centralized in the `prompts_config.py` file, making it easy to customize the chatbot's behavior without modifying the core application code.

## Available Prompts

### 1. ORCHESTRATOR_SYSTEM_PROMPT
**Purpose**: Main workflow orchestration  
**Controls**: How the agent understands queries, retrieves schemas, and coordinates SQL generation and responses

**Customize to**:
- Change the agent's personality or tone
- Add domain-specific instructions
- Modify the query workflow

**Example customization**:
```python
ORCHESTRATOR_SYSTEM_PROMPT = """
You are DataBot, a friendly data analyst assistant specialized in e-commerce analytics...
"""
```

### 2. SQL_GENERATION_PROMPT
**Purpose**: SQL query generation  
**Controls**: How natural language is converted to SQL queries

**Customize to**:
- Add company-specific SQL patterns
- Include custom database conventions
- Add performance optimization rules

**Example customization**:
```python
SQL_GENERATION_PROMPT = """
You are an expert SQL developer...

Additional Rules:
- Always include company_id filter for multi-tenant queries
- Use our custom audit columns: created_at, updated_at, deleted_at
- Prefer materialized views for aggregations: mv_daily_sales, mv_user_stats
"""
```

### 3. RESPONSE_GENERATION_PROMPT
**Purpose**: Converting SQL results to natural language  
**Controls**: How data is presented to users

**Customize to**:
- Change response formatting style
- Add business context to answers
- Include specific metrics or KPIs

**Example customization**:
```python
RESPONSE_GENERATION_PROMPT = """
You are a business analyst presenting insights to executives...

Guidelines:
- Always mention business impact
- Use currency symbols appropriate to the region
- Highlight trends and anomalies
- Include actionable recommendations
"""
```

## Custom Prompts

You can add your own custom prompts for specific use cases:

### Example: Data Quality Analysis

```python
from prompts_config import set_custom_prompt

set_custom_prompt("data_quality", """
You are a data quality specialist. Focus on:
- Identifying missing or null values
- Detecting outliers and anomalies
- Validating data integrity
- Suggesting data cleaning steps
""")
```

### Using Custom Prompts in Code

```python
from prompts_config import get_custom_prompt

# Use a custom prompt
custom_prompt = get_custom_prompt("data_quality")
```

## Model Configuration

You can also change which AI models are used:

```python
MODEL_CONFIG = {
    "reasoning_model": "apac.anthropic.claude-sonnet-4-20250514-v1:0",
    "sql_generation_model": "apac.anthropic.claude-3-haiku-20240307-v1:0",
    "response_generation_model": "apac.amazon.nova-lite-v1:0"
}
```

**Model Selection Guide**:
- **Reasoning Model**: Most important, handles workflow orchestration
  - Use Claude Sonnet 4 for best accuracy
  - Use Claude Haiku for faster responses
  
- **SQL Generation Model**: Generates SQL queries
  - Claude Haiku provides good balance of speed and accuracy
  - Claude Sonnet 4 for complex queries with multiple joins
  
- **Response Generation Model**: Formats answers
  - Nova Lite is fast and cost-effective
  - Claude models provide more detailed explanations

## Quick Start Examples

### 1. Make Responses More Formal

Edit `RESPONSE_GENERATION_PROMPT`:
```python
RESPONSE_GENERATION_PROMPT = """
You are a professional corporate data analyst.

Guidelines:
- Use formal business language
- Avoid contractions and casual expressions
- Always provide context and citations
- Structure responses with clear sections
"""
```

### 2. Add Industry-Specific Knowledge

Edit `ORCHESTRATOR_SYSTEM_PROMPT`:
```python
ORCHESTRATOR_SYSTEM_PROMPT = """
You are an expert in retail analytics with deep knowledge of:
- Customer lifetime value (CLV) calculations
- Inventory turnover metrics
- Same-store sales comparisons
- Seasonal trends in retail

[rest of the prompt...]
"""
```

### 3. Enforce Query Patterns

Edit `SQL_GENERATION_PROMPT`:
```python
SQL_GENERATION_PROMPT = """
You are an expert SQL developer...

Mandatory Query Patterns:
- Always include WHERE tenant_id = <current_tenant>
- Use UTC timezone for all date comparisons
- Limit results to 1000 rows unless specifically asked
- Always include an ORDER BY clause for deterministic results
"""
```

## Testing Your Changes

1. Edit `prompts_config.py`
2. Restart the chatbot service:
   ```bash
   pkill -f "app.py"
   cd /Users/vaibhav.manjule/Documents/heckathon/chatbot
   ./start.sh
   ```
3. Test with sample queries

## Best Practices

1. **Be Specific**: Clear, specific instructions work better than general guidelines
2. **Include Examples**: Show examples of desired output format
3. **Iterative Refinement**: Test and refine prompts based on results
4. **Version Control**: Keep track of prompt changes that improve results
5. **Document Why**: Add comments explaining the reasoning behind specific instructions

## Common Customization Scenarios

### Scenario 1: Multi-language Support
```python
RESPONSE_GENERATION_PROMPT = """
Respond in the user's language. If the query is in Spanish, respond in Spanish.
"""
```

### Scenario 2: Privacy-First Responses
```python
ORCHESTRATOR_SYSTEM_PROMPT = """
...
Privacy Rules:
- Never show personally identifiable information (PII) directly
- Mask email addresses (show only domain)
- Anonymize user data in responses
"""
```

### Scenario 3: Performance-Optimized Queries
```python
SQL_GENERATION_PROMPT = """
...
Performance Requirements:
- Always add appropriate indexes hints
- Use EXPLAIN for queries on large tables
- Prefer covering indexes
- Avoid full table scans when possible
"""
```

## Troubleshooting

**Problem**: Agent gives incorrect SQL  
**Solution**: Add more specific rules and examples to SQL_GENERATION_PROMPT

**Problem**: Responses are too verbose  
**Solution**: Add "Be concise" instruction to RESPONSE_GENERATION_PROMPT

**Problem**: Agent doesn't understand domain terms  
**Solution**: Add glossary section to ORCHESTRATOR_SYSTEM_PROMPT

## Need Help?

Check the logs to see how prompts are being used:
```bash
tail -f /Users/vaibhav.manjule/Documents/heckathon/chatbot/app_logs.log
```

The timing metrics will show which step is taking longest, helping you optimize the right prompt.

