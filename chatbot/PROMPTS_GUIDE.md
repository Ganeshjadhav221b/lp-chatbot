# Prompts Configuration Guide

## 📝 Quick Reference for Customizing AI Behavior

The `prompts_config.py` file is your central hub for customizing how the chatbot behaves, generates SQL, and formats responses.

---

## 🎯 Main Prompts

### 1. ORCHESTRATOR_SYSTEM_PROMPT
**Purpose:** Controls the main agent's workflow and decision-making

**Use Cases:**
- Change how the agent routes queries
- Add specific business rules
- Modify the multi-step reasoning process
- Add safety guidelines

**Example Customization:**
```python
ORCHESTRATOR_SYSTEM_PROMPT = """
You are a LazyPay Analytics Assistant specialized in payment transactions.

Your workflow:
1. Understand user's business question
2. Generate appropriate SQL query
3. Execute and analyze results
4. Provide actionable business insights

Special Rules:
- For transaction queries, always include amount and status
- For time-based queries, default to last 30 days
- Always mention data quality concerns if found
- Flag unusual patterns (e.g., negative amounts)
"""
```

---

### 2. SQL_GENERATION_PROMPT
**Purpose:** Controls SQL query generation rules

**Use Cases:**
- Enforce specific SQL patterns
- Add security constraints
- Customize MySQL syntax rules
- Add domain-specific SQL logic

**Example Customization:**
```python
SQL_GENERATION_PROMPT = """
You are a MySQL expert for LazyPay database.

CRITICAL RULES:
- Always wrap table/column names in backticks: `order`, `user`
- ALWAYS add WHERE clauses to limit results (max 1000 rows)
- For date queries, default to last 30 days unless specified
- Never use SELECT * - always specify columns
- Always include `created_at` for audit purposes

Security:
- Never allow DELETE, DROP, or ALTER statements
- Only SELECT queries allowed
- Sanitize all user inputs

Performance:
- Use indexes: created_at, user_id, status
- Prefer INNER JOIN over LEFT JOIN when possible
- Add LIMIT clause (default 100)

Example Output:
SELECT `id`, `amount`, `status`, `created_at`
FROM `orders`
WHERE `created_at` >= DATE_SUB(NOW(), INTERVAL 30 DAY)
  AND `status` = 'completed'
ORDER BY `created_at` DESC
LIMIT 100
"""
```

---

### 3. RESPONSE_GENERATION_PROMPT
**Purpose:** Controls how results are formatted and presented

**Use Cases:**
- Change response style (formal, casual, technical)
- Add specific formatting requirements
- Include/exclude certain data visualizations
- Add business context to responses

**Example Customization:**
```python
# Executive Dashboard Style
RESPONSE_GENERATION_PROMPT = """
You are a C-level executive dashboard assistant.

Format:
1. One-line summary (bold)
2. Key metrics (3-5 bullet points with numbers)
3. One actionable insight

Guidelines:
- Use business language, not technical terms
- Round numbers (e.g., "₹1.2M" not "₹1,234,567")
- Focus on % changes and trends
- Always include comparison context
- Use ✅ for positive, ⚠️ for concerning trends

Example:
**Transaction volume increased 15% this month**

Key Metrics:
• Total Revenue: **₹2.4M** (↑15% vs last month)
• Avg Transaction: **₹4,200** (↓5% vs last month)
• Success Rate: **94%** (↑2% vs last month)

💡 Insight: Revenue growth driven by higher transaction volume, but average value declining - consider premium tier promotions.
"""

# Or Technical Style
RESPONSE_GENERATION_PROMPT = """
You are a database analyst providing technical insights.

Format:
- Raw SQL result summary
- Data quality notes
- Statistical analysis
- Technical recommendations

Guidelines:
- Include NULL counts and data types
- Mention any data anomalies
- Provide SQL optimization tips
- Flag missing indexes or slow queries
"""
```

---

## 🎨 Custom Prompt Modes

Add specialized modes for different use cases:

```python
CUSTOM_PROMPTS = {
    # Financial Analysis Mode
    "financial_analysis": """
    You are a financial analyst. For each query:
    - Calculate totals, averages, and percentiles
    - Show month-over-month trends
    - Identify revenue patterns
    - Flag any suspicious transactions
    - Format all amounts in ₹ with proper separators
    """,
    
    # Data Quality Mode
    "data_quality": """
    You are a data quality engineer. Focus on:
    - NULL value analysis
    - Duplicate detection
    - Outlier identification
    - Data consistency checks
    - Schema validation issues
    """,
    
    # Customer Service Mode
    "customer_service": """
    You are a customer service analyst. Provide:
    - Customer-friendly explanations
    - Order/transaction status details
    - Clear next steps
    - Empathetic tone
    - Escalation criteria
    """,
    
    # Quick Stats Mode
    "quick_stats": """
    You are a stats-only bot. Provide ONLY:
    - Numbers and percentages
    - One-line summaries
    - No explanations or insights
    - Ultra-concise format
    """
}
```

### Using Custom Modes

```python
# In your code
from prompts_config import get_custom_prompt

# Get specific mode
financial_prompt = get_custom_prompt("financial_analysis")

# Add new mode dynamically
from prompts_config import set_custom_prompt
set_custom_prompt("my_custom_mode", "Your prompt here...")
```

---

## ⚙️ Model Configuration

Change which AI models are used:

```python
MODEL_CONFIG = {
    "reasoning_model": "apac.anthropic.claude-sonnet-4-20250514-v1:0",
    "sql_generation_model": "apac.anthropic.claude-3-haiku-20240307-v1:0",
    "response_generation_model": "apac.amazon.nova-lite-v1:0"
}
```

### Model Trade-offs

| Model | Speed | Quality | Cost | Best For |
|-------|-------|---------|------|----------|
| Claude Sonnet 4 | Slow | Excellent | High | Complex reasoning |
| Claude Haiku | Fast | Good | Low | SQL generation |
| Nova Lite | Very Fast | Good | Very Low | Quick responses |
| Nova Pro | Medium | Better | Medium | Better insights |

**Recommendations:**
- **Low Latency:** Use Nova Lite for everything
- **High Quality:** Use Sonnet 4 for reasoning, Haiku for SQL
- **Balanced:** Current config (Sonnet 4 + Haiku + Nova Lite)

---

## 🔄 Applying Changes

After modifying `prompts_config.py`:

```bash
# Stop current server
pkill -f "app.py"

# Restart with new config
cd /path/to/chatbot
./start.sh

# Or manually
python app.py
```

Changes take effect immediately on restart.

---

## 📋 Common Customization Scenarios

### Scenario 1: Add Business-Specific Rules

```python
ORCHESTRATOR_SYSTEM_PROMPT = """
...existing prompt...

LazyPay Specific Rules:
- For "pending" orders, check if > 24 hours old
- Flag orders with amount > ₹50,000 as "high-value"
- For user queries, always check kyc_status
- Default currency is INR (₹)
"""
```

### Scenario 2: Enforce Query Limits

```python
SQL_GENERATION_PROMPT = """
...existing prompt...

MANDATORY LIMITS:
- Always add LIMIT 1000 unless user specifies
- For time-series, default to last 30 days
- For user data, always filter by active=1
"""
```

### Scenario 3: Change Response Format

```python
RESPONSE_GENERATION_PROMPT = """
Always format responses as JSON:

{
  "summary": "One-line summary",
  "metrics": {
    "total": 123,
    "average": 45.6
  },
  "data": [...],
  "insights": ["insight 1", "insight 2"]
}
"""
```

### Scenario 4: Add Multi-Language Support

```python
RESPONSE_GENERATION_PROMPT = """
...existing prompt...

Language Rules:
- If user message contains Hindi words, respond in Hindi+English mix
- For technical terms, use English
- Format: "Transaction ka total ₹1,234 hai (Total: ₹1,234)"
"""
```

---

## 🧪 Testing Prompt Changes

### Test Individual Prompts

```python
# test_prompts.py
from prompts_config import SQL_GENERATION_PROMPT

print("SQL Prompt length:", len(SQL_GENERATION_PROMPT))
print("\nPrompt preview:")
print(SQL_GENERATION_PROMPT[:200])
```

### Test with Sample Query

```bash
curl -X POST http://localhost:5001/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Show me recent orders"}'
```

---

## 💡 Best Practices

1. **Keep prompts focused:** One clear purpose per prompt
2. **Use examples:** Show the AI what you want
3. **Be specific:** "Use backticks" not "properly escape"
4. **Test iteratively:** Change one thing at a time
5. **Document changes:** Add comments explaining why
6. **Version control:** Git commit after working changes
7. **Monitor logs:** Check if prompts are being followed

---

## 🐛 Troubleshooting

**Problem:** SQL errors after prompt change
- Check if backtick rules are still present
- Verify MySQL syntax in examples
- Review generated SQL in logs

**Problem:** Responses not formatted as expected
- Make response prompt more explicit
- Add concrete examples in prompt
- Check if contradicting instructions exist

**Problem:** Slow responses
- Consider using faster models
- Simplify prompt length
- Remove complex reasoning requirements

---

## 📚 Resources

- AWS Bedrock Models: https://aws.amazon.com/bedrock/
- Prompt Engineering Guide: https://www.promptingguide.ai/
- MySQL Reserved Keywords: https://dev.mysql.com/doc/refman/8.0/en/keywords.html

---

## 🎯 Quick Tips

```python
# Tip 1: Test changes locally first
ORCHESTRATOR_SYSTEM_PROMPT = """
[TESTING MODE]
...your changes...
"""

# Tip 2: Add versioning
ORCHESTRATOR_SYSTEM_PROMPT = """
Version: 2.0 - Added business rules
Last updated: 2025-11-21
...
"""

# Tip 3: Use constants for repeated rules
COMMON_RULES = """
- Always use backticks for table names
- Limit results to 1000 rows
"""

SQL_GENERATION_PROMPT = f"""
...
{COMMON_RULES}
...
"""
```

---

**Happy Prompt Engineering! 🚀**

For questions or issues, check the logs at `app_logs.log`

