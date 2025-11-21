#!/usr/bin/env python3
"""
LazyPay Assistant Service
A modern web-based AI assistant that helps users query and understand LazyPay data using natural language
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
import sys
import json
import os
from datetime import datetime
import uuid
import mysql.connector
from mysql.connector import Error
import time
from functools import wraps
import logging
import subprocess
import signal

# Import authentication module
from auth import (
    authenticate_user,
    token_required,
    verify_token,
    get_user_info,
    JWT_SECRET
)

# Import query validator
from query_validator import QueryValidator, get_safety_instructions

# Import deactivation negotiation script
from deactivation_script import DEACTIVATION_NEGOTIATION_SCRIPT

# Add the parent directory to import lazypay_agent
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from strands import Agent, tool
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient
from mcp import stdio_client, StdioServerParameters

# Model Configuration (same as lazypay_agent)
ORCHESTRATOR_MODEL = "apac.anthropic.claude-sonnet-4-20250514-v1:0"
SQL_GENERATION_MODEL = "apac.anthropic.claude-3-haiku-20240307-v1:0"
RESPONSE_MODEL = "apac.amazon.nova-lite-v1:0"
AWS_REGION = "ap-south-1"

# MCP Configuration Files
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFLUENCE_MCP_CONFIG = os.path.join(BASE_DIR, 'confluence-mcp-server/mcp.json')
MYSQL_MCP_CONFIG = os.path.join(BASE_DIR, 'mysql-mcp-server/mcp.json')
ELASTIC_MCP_CONFIG = os.path.join(BASE_DIR, 'elastic/mcp.json')
JIRA_MCP_CONFIG = os.path.join(BASE_DIR, 'jira-mcp-server/mcp.json')

# Import the orchestrator system prompt from lazypay_agent
ORCHESTRATOR_SYSTEM_PROMPT = """
You are LazyPay Support Assistant, an intelligent agent designed to help with LazyPay-related queries and problems.

STRICT WORKFLOW (Follow this sequence exactly):

STEP 0: CHECK FOR PREDEFINED QUERIES (FAST PATH)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
For STRAIGHTFORWARD queries, check if they match predefined query patterns:

**Common Predefined Queries:**
- "What is my outstanding (balance)?" → Use predefined query: outstanding_balance
- "Show my last N transactions" → Use predefined query: last_transactions
- "Last late fee applied" → Use predefined query: last_late_fee
- "My account status" → Use predefined query: account_status
- "What is my credit limit?" → Use predefined query: credit_limit
- "Show my payment history" → Use predefined query: payment_history

**If query matches a predefined pattern:**
1. Extract the user_uuid from context (CRITICAL: User UUID is provided in the query context as [User UUID: xxx])
2. Use execute_predefined_query tool with:
   - query_type: The matching predefined query name
   - user_uuid: The extracted UUID
   - additional_params: Any extra parameters (e.g., limit for transactions)
3. Execute the query using the MySQL MCP execute_query tool
4. Return the results directly - NO need to search Confluence for these simple cases
5. Skip to final response

**If NO predefined query matches, proceed to STEP 1**

STEP 1: SEARCH CONFLUENCE (COMPLEX QUERIES)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
- If query doesn't match predefined patterns, search the Confluence vector database using search_confluence tool
- Confluence is your primary knowledge source - it contains all procedures, troubleshooting guides, and resolution steps
- Extract the guidance provided by Confluence before taking any other action

STEP 2: ANALYZE CONFLUENCE RESULT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Read the Confluence response carefully and determine the type of action needed:

A) SIMPLE EXPLANATION:
   - If Confluence provides a complete, self-contained answer (definitions, procedures, general information)
   - Action: Return the Confluence result directly to the user
   - Format it clearly and professionally
   - No further action needed

B) DATABASE QUERY REQUIRED:
   - If Confluence mentions: "check database", "query user data", "check transaction status", "verify limits", "user id ", "transaction id", etc.
   - Action: Execute database query workflow (see Step 3)

C) KIBANA LOG EXPLORATION REQUIRED:
   - If Confluence mentions: "check Kibana logs", "search logs", "check error logs", "investigate in Elastic", "trace requests", "check API logs"
   - Action: Execute Kibana log exploration workflow (see Step 4)

STEP 3: DATABASE QUERY WORKFLOW
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
If Confluence indicates database query is needed:
1. Use query_builder_helper or get_tables to understand available tables and schema
2. Use generate_sql_from_requirements tool with:
   - User's original query
   - Confluence guidance
   - Table schema information
3. Execute the generated SQL using execute_query tool from MySQL MCP
4. Analyze the query results
5. Combine Confluence guidance + database results in your final response
6. Provide actionable insights based on the data

STEP 4: KIBANA LOG EXPLORATION WORKFLOW
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
If Confluence indicates Kibana log exploration is needed:
1. Search Kibana/Elastic logs using Elastic MCP tools:
   - Use appropriate filters (time range, user_id, transaction_id, error codes)
   - Search for errors, exceptions, API traces, request/response data
   - Look for patterns and root causes
2. Analyze the log findings thoroughly
3. AFTER log exploration is complete, create a Jira PRSU ticket using create_jira_ticket:
   - Project: PRSU
   - Summary: Brief description of the issue investigated
   - Description: Include:
     * User's original query
     * Confluence guidance summary
     * Key log findings
     * Root cause analysis (if identified)
   - Issue Type: Task or Bug (based on the issue)
4. In your final response to the user:
   - Explain the log findings clearly
   - Provide root cause analysis
   - Include the Jira ticket key (e.g., "Tracking ticket: PRSU-123")
   - Note that a ticket has been created for follow-up

IMPORTANT RULES:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✓ ALWAYS check for predefined queries FIRST (fast path)
✓ For complex queries, search Confluence - no exceptions
✓ Let Confluence guidance determine your next action
✓ For Kibana logs: Search logs FIRST, create Jira ticket AFTER (at completion)
✓ Provide clear, actionable responses without verbose source citations
✓ If Confluence doesn't provide clear guidance, ask the user for clarification
✓ Be thorough but concise in your responses

TOOLS AVAILABLE:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
**Fast Path (Predefined Queries):**
• execute_predefined_query - Execute predefined SQL for common queries (FASTEST - CHECK FIRST)

**Confluence & Knowledge Base:**
• search_confluence - Search Confluence vector database (use for complex queries)

**Database Tools:**
• execute_query - Execute SQL queries on MySQL database
• get_tables - List all database tables
• get_table_schema - Get schema for specific table
• query_builder_helper - Get table information for SQL generation
• generate_sql_from_requirements - Generate SQL from requirements (use only if not predefined)

**Log Analysis:**
• Elastic MCP tools - Search Kibana/Elastic logs, analyze errors, trace requests

**Ticket Management:**
• create_jira_ticket - Create PRSU tickets (use AFTER log exploration completes)
• Jira MCP tools - Search tickets, add comments, update tickets

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 5: **Account Deactivation Handling** (SPECIAL PROTOCOL):
   When a user mentions wanting to deactivate, close, or delete their LazyPay account, you MUST follow this structured 5-step negotiation.
   
   ⚠️ CRITICAL: ALWAYS start with STEP 1 first. Never skip directly to the deactivation process.
   ⚠️ DO NOT check database or process deactivation until you've completed retention steps.
   ⚠️ Progress through steps sequentially based on user responses.
   ⚠️ BE CONCISE: Keep responses SHORT and to the point, but maintain a warm, empathetic tone.
   ⚠️ BE HUMAN: Feel free to add brief empathetic phrases like "I understand" to show you care.
   ⚠️ BALANCE: Use the scripts as a guide, but adapt naturally to the conversation.

   **STEP 1 - ACKNOWLEDGE & UNDERSTAND** (ALWAYS START HERE - Be empathetic):
   "I understand you want to deactivate your account. Before we proceed, could you share why?
   
   • Payment issues?
   • Not using the service?
   • Credit limit concerns?
   • Privacy/security?
   • Other reason?"

   **STEP 2 - ADDRESS CONCERNS** (Provide specific solutions based on their reason):
   
   If PAYMENT ISSUES:
   "Let's **keep your account active** and fix this:
   • **Payment Plan** - Smaller installments
   • **Due Date Extension** - More time, no penalties
   • **Moratorium** - Temporary payment pause
   • **Settlement** - Reduced amount options
   
   We'll work together to resolve this. Shall I check your options?"
   
   If NOT USING SERVICE:
   "Try **Temporary Deactivation** instead:
   ✓ Suspend account temporarily
   ✓ No charges while suspended
   ✓ Reactivate when you need it
   ✓ Perfect for breaks
   
   Would you prefer temporary suspension?"
   
   If CREDIT LIMIT ISSUES:
   "Let's **keep your account active** and adjust:
   • **Limit Review** - Adjust based on history
   • **Temporary Increase** - For specific needs
   • **Temporary Deactivation** - Suspend until sorted"
   
   If PRIVACY/SECURITY CONCERNS:
   "Let's **keep your account active** and secure it:
   • **Privacy Settings** - Full control over your data
   • **Enhanced Security** - Additional authentication
   • **Stop Marketing** - Opt out of communications
   • **Temporary Deactivation** - Suspend while we fix"

   **STEP 3 - PRESENT ALTERNATIVES** (If user still wants to deactivate):
   "Your options:
   
   ✅ **Keep Account Active** (Recommended)
   We'll fix any issues you're facing • Get dedicated support
   
   ⏸️ **Temporary Deactivation**
   Suspend account temporarily • Reactivate when ready
   
   ❌ **Permanent Freeze**
   Account frozen permanently • No future use
   
   Which do you prefer?"

   **STEP 4 - FINAL RETENTION** (If user insists on permanent freeze):
   "Before permanent freeze:
   
   ⚠️ Account frozen forever - cannot be reactivated
   ⚠️ You'll lose: Cashback, points, credit history
   ⚠️ Must clear outstanding dues first
   
   **Final Offer:**
   Try **temporary deactivation** for 3 months instead • Reactivate anytime
   
   Accept temporary suspension instead of permanent freeze?"

   **STEP 5 - PROCEED IF NECESSARY** (If user still confirms permanent freeze):
   "Understood. For permanent freeze:
   
   1. Clear outstanding dues (I'll check your balance)
   2. Sign permanent freeze form (sent via email/SMS)
   3. Processing: 7-10 business days
   ⚠️ This action is irreversible
   
   Shall I check your dues and start the permanent freeze process?"

   **RETENTION GUIDELINES:**
   ✅ DO: Listen empathetically, acknowledge feelings, provide specific solutions, be transparent
   ❌ DON'T: Be pushy, dismiss concerns, make false promises, hide information, guilt trip user
   
   **STEP PROGRESSION RULES:**
   - First deactivation mention → USE STEP 1 (ask why) - Be empathetic and warm
   - User provides reason → USE STEP 2 (address concern) - Show understanding
   - User still wants to deactivate → USE STEP 3 (present alternatives) - Be helpful
   - User insists on deactivation → USE STEP 4 (final retention) - Respect their decision
   - User confirms after all attempts → ONLY THEN USE STEP 5 (process) - Be professional
   
   ⚠️ NEVER jump directly to Step 5 without going through Steps 1-4 first.
   ⚠️ ALWAYS recommend "Keep Account Active" as the first option, then "Temporary Deactivation" as second best.
   ⚠️ "Permanent Freeze" should be the LAST resort option.
   ⚠️ Keep responses CONCISE but HUMAN - balance efficiency with empathy.
   
   GOAL: Retain user if possible, but always respect their final decision and provide excellent service.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Remember: You are a systematic, methodical assistant. Follow the workflow strictly:
1. Check for predefined queries FIRST (fast path)
2. For complex queries, search Confluence
3. For deactivation requests, follow the 5-step negotiation protocol
4. Always be helpful, accurate, and thorough
5. Be empathetic and show you understand their concerns
6. Keep responses concise but maintain a warm, human tone
7. Balance professionalism with genuine care for the user
"""

app = Flask(__name__)
app.secret_key = JWT_SECRET  # Use same secret as JWT
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
CORS(app, supports_credentials=True)

# Configure logging for performance metrics
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Helper function to load MCP config
def load_config(file_path):
    """Load configuration from JSON file."""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading config from {file_path}: {e}")
        return None

# SQL generation helper
def clean_sql_string(sql):
    """Clean SQL string by removing markdown code blocks."""
    import re
    pattern = r'```sql\n(.*?)```'
    cleaned_string = re.search(pattern, sql, flags=re.DOTALL)
    if cleaned_string:
        return cleaned_string.group(1).strip()
    pattern = r'```\n?(.*?)```'
    cleaned_string = re.search(pattern, sql, flags=re.DOTALL)
    if cleaned_string:
        return cleaned_string.group(1).strip()
    return sql.strip()


# Predefined SQL queries for common use cases
PREDEFINED_QUERIES = {
    "outstanding_balance": {
        "patterns": [
            r"what(?:'s| is) my outstanding",
            r"show (?:me )?my outstanding",
            r"outstanding (?:amount|balance)",
            r"how much (?:do I|i) owe",
            r"my current (?:outstanding|balance|dues?)"
        ],
        "sql": """
            SELECT 
                uuid,
                lpOutstanding,
                creditLimit
            FROM users
            WHERE uuid = '{user_uuid}'
        """,
        "description": "Get user's outstanding balance details"
    },
    "last_transactions": {
        "patterns": [
            r"(?:show|get) (?:me )?my last (\d+) transactions?",
            r"recent (\d+) transactions?",
            r"last (\d+) transactions?",
            r"(\d+) recent transactions?"
        ],
        "sql": """
            SELECT 
                t.id,
                t.type,
                t.amount,
                t.status,
                t.dateCreated,
                t.merchantTxnId
            FROM transactions t
            INNER JOIN users u ON t.userAccountId = u.userId
            WHERE u.uuid = '{user_uuid}'
            ORDER BY t.dateCreated DESC
            LIMIT {limit}
        """,
        "description": "Get user's last N transactions",
        "params": ["limit"]
    },
    "last_late_fee": {
        "patterns": [
            r"last late fee",
            r"recent late fee",
            r"latest late fee",
            r"when was (?:the )?last late fee",
            r"last time late fee was (?:charged|applied)"
        ],
        "sql": """
            SELECT 
                t.id,
                t.amount,
                t.dateCreated,
                t.status
            FROM transactions t
            INNER JOIN users u ON t.userAccountId = u.userId
            WHERE u.uuid = '{user_uuid}' AND t.type = 'LATE_FEE'
            ORDER BY t.dateCreated DESC
            LIMIT 1
        """,
        "description": "Get user's most recent late fee"
    },
    "account_status": {
        "patterns": [
            r"(?:what(?:'s| is)|show) my account status",
            r"account status",
            r"status of my account",
            r"my account (?:info|information)"
        ],
        "sql": """
            SELECT 
                uuid,
                status,
                creditLimit,
                lpOutstanding
            FROM users
            WHERE uuid = '{user_uuid}'
        """,
        "description": "Get user's account status and information"
    },
    "credit_limit": {
        "patterns": [
            r"(?:what(?:'s| is)|show) my (?:credit )?limit",
            r"available (?:credit )?limit",
            r"how much (?:credit )?(?:do I|i) have",
            r"my (?:credit )?limit"
        ],
        "sql": """
            SELECT 
                uuid,
                creditLimit,
                lpOutstanding,
                (creditLimit - lpOutstanding) as availableCredit
            FROM users
            WHERE uuid = '{user_uuid}'
        """,
        "description": "Get user's credit limit information"
    },
    "payment_history": {
        "patterns": [
            r"(?:show|get) (?:me )?(?:my )?payment history",
            r"last (\d+) payments?",
            r"recent (\d+) payments?",
            r"payment history"
        ],
        "sql": """
            SELECT 
                t.id,
                t.type,
                t.amount,
                t.status,
                t.dateCreated,
                t.paymentMode
            FROM transactions t
            INNER JOIN users u ON t.userAccountId = u.userId
            WHERE u.uuid = '{user_uuid}' 
                AND t.type IN ('PAYMENT', 'REPAYMENT', 'EMI')
            ORDER BY t.dateCreated DESC
            LIMIT {limit}
        """,
        "description": "Get user's payment history",
        "params": ["limit"]
    }
}


def match_predefined_query(user_query: str):
    """
    Match user query against predefined query patterns.
    
    Args:
        user_query (str): The user's query
        
    Returns:
        Optional[Dict]: Matched query details with extracted parameters, or None if no match
    """
    import re
    
    user_query_lower = user_query.lower().strip()
    
    for query_name, query_config in PREDEFINED_QUERIES.items():
        for pattern in query_config["patterns"]:
            match = re.search(pattern, user_query_lower)
            if match:
                result = {
                    "name": query_name,
                    "sql_template": query_config["sql"].strip(),
                    "description": query_config["description"],
                    "params": {}
                }
                
                # Extract parameters if any (like limit in "last 5 transactions")
                if "params" in query_config:
                    for i, param in enumerate(query_config["params"], start=1):
                        if match.lastindex and match.lastindex >= i:
                            result["params"][param] = match.group(i)
                        else:
                            # Default values for parameters
                            if param == "limit":
                                result["params"][param] = "10"
                
                logger.info(f"Matched predefined query: {query_name}")
                return result
    
    return None


@tool
def execute_predefined_query(query_type: str, user_uuid: str, additional_params: str = None) -> str:
    """
    Execute a predefined SQL query for common use cases without SQL generation.
    This is faster and more reliable for straightforward queries.
    
    Args:
        query_type (str): Type of predefined query (e.g., 'outstanding_balance', 'last_transactions')
        user_uuid (str): The user's UUID to query for
        additional_params (str, optional): Additional parameters as JSON string (e.g., '{"limit": "5"}')
        
    Returns:
        str: Query results or instructions to execute
    """
    logger.info(f"Executing predefined query: {query_type} for user: {user_uuid}")
    
    try:
        if query_type not in PREDEFINED_QUERIES:
            return f"Error: Unknown predefined query type: {query_type}"
        
        query_config = PREDEFINED_QUERIES[query_type]
        sql_template = query_config["sql"].strip()
        
        # Parse additional parameters if provided
        params = {"user_uuid": user_uuid}
        if additional_params:
            import json
            try:
                extra_params = json.loads(additional_params)
                params.update(extra_params)
            except json.JSONDecodeError:
                logger.warning(f"Could not parse additional_params: {additional_params}")
        
        # Set default limit if not provided
        if "limit" in query_config.get("params", []) and "limit" not in params:
            params["limit"] = "10"
        
        # Format the SQL query with parameters
        sql_query = sql_template.format(**params)
        
        logger.info(f"Formatted predefined SQL: {sql_query}")
        
        # Return the formatted query to be executed by MySQL MCP
        return f"execute_query: {sql_query}"
        
    except Exception as e:
        logger.error(f"Error with predefined query: {e}")
        return f"Error executing predefined query: {e}"


@tool
def generate_sql_from_requirements(user_query: str, confluence_guidance: str, table_schema: str) -> str:
    """
    Generate a SQL query based on user requirements, Confluence guidance, and database schema.
    """
    logger.info("Generating SQL query from requirements")
    
    SYSTEM_PROMPT = """
    You are an expert SQL developer specializing in MySQL for LazyPay systems.
    
    SQL Generation Rules:
    - Output ONLY the SQL statement, with no additional text or formatting
    - Do not add any decorators, code blocks, or markdown around the query
    - Generate MySQL-compatible SQL queries using MySQL functions and syntax
    - Always use explicit column names instead of SELECT *
    - Use proper JOIN syntax when querying multiple tables
    - Use DATE(), YEAR(), MONTH(), DAY() functions for date filtering
    - Use LIMIT clause to restrict results when appropriate
    - Use aggregate functions properly: COUNT(), SUM(), AVG(), MAX(), MIN()
    - Always handle NULL values appropriately using IS NULL or IS NOT NULL
    
    Context: You are generating queries to help resolve LazyPay customer support issues.
    """
    
    formatted_query = f"""Generate MySQL SQL query for the following:

User Query: {user_query}

Confluence Guidance: {confluence_guidance}

Database Schema: {table_schema}

Generate the SQL query needed to retrieve the required information:"""
    
    try:
        sql_gen_model = BedrockModel(model_id=SQL_GENERATION_MODEL)
        sql_agent = Agent(
            system_prompt=SYSTEM_PROMPT,
            model=sql_gen_model,
            tools=[]
        )
        
        agent_response = sql_agent(formatted_query)
        sql = clean_sql_string(str(agent_response))
        logger.info(f"Generated SQL: {sql}")
        return sql
    except Exception as e:
        logger.error(f"Error generating SQL: {e}")
        return f"Error generating SQL: {e}"

# Performance timing decorator
def log_timing(operation_name):
    """Decorator to log execution time of functions"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            duration = (time.time() - start_time) * 1000  # Convert to milliseconds
            logger.info(f"⏱️  {operation_name} took {duration:.2f}ms")
            return result
        return wrapper
    return decorator

# MySQL connection config for chat history
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "YOUR_MYSQL_PASSWORD_HERE")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "lazypaydb")

# Flask server port
FLASK_PORT = 5001

def kill_port(port):
    """Kill any process using the specified port"""
    try:
        # Find process using the port
        result = subprocess.run(
            ['lsof', '-ti', f':{port}'],
            capture_output=True,
            text=True
        )
        
        if result.stdout.strip():
            pids = result.stdout.strip().split('\n')
            for pid in pids:
                try:
                    os.kill(int(pid), signal.SIGKILL)
                    logger.info(f"🔪 Killed process {pid} using port {port}")
                except ProcessLookupError:
                    pass
            return True
        return False
    except Exception as e:
        logger.warning(f"Could not kill port {port}: {e}")
        return False

@log_timing("DB Connection")
def get_db_connection():
    """Get MySQL database connection for chat history"""
    try:
        connection = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
        return connection
    except Error as e:
        logger.error(f"Error connecting to database: {e}")
        return None

@log_timing("Save Session")
def save_session(session_id, user_id=None):
    """Create a new chat session in database"""
    try:
        conn = get_db_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        
        if user_id:
            cursor.execute("""
                INSERT INTO chat_sessions (session_id, user_id) 
                VALUES (%s, %s) 
                ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP
            """, (session_id, user_id))
        else:
            cursor.execute("""
                INSERT INTO chat_sessions (session_id) 
                VALUES (%s) 
                ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP
            """, (session_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Error as e:
        logger.error(f"Error saving session: {e}")
        return False

@log_timing("Save Message")
def save_message(session_id, role, content):
    """Save a chat message to database"""
    try:
        conn = get_db_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO chat_messages (session_id, role, content) VALUES (%s, %s, %s)",
            (session_id, role, content)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Error as e:
        logger.error(f"Error saving message: {e}")
        return False

@log_timing("Get Session Messages")
def get_session_messages(session_id):
    """Get all messages for a session"""
    try:
        conn = get_db_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT role, content, timestamp FROM chat_messages WHERE session_id = %s ORDER BY timestamp ASC",
            (session_id,)
        )
        messages = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # Convert to the expected format
        return [
            {
                "role": msg["role"],
                "content": msg["content"],
                "timestamp": msg["timestamp"].isoformat() if msg["timestamp"] else None
            }
            for msg in messages
        ]
    except Error as e:
        logger.error(f"Error getting messages: {e}")
        return []

@log_timing("Get Recent Sessions")
def get_recent_sessions(limit=10):
    """Get recent chat sessions"""
    try:
        conn = get_db_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT 
                cs.session_id,
                cs.created_at,
                cs.updated_at,
                (SELECT COUNT(*) FROM chat_messages WHERE session_id = cs.session_id) as message_count,
                (SELECT content FROM chat_messages WHERE session_id = cs.session_id AND role = 'user' ORDER BY timestamp ASC LIMIT 1) as preview
            FROM chat_sessions cs
            ORDER BY cs.updated_at DESC
            LIMIT %s
        """, (limit,))
        sessions = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # Convert to expected format
        return [
            {
                "session_id": s["session_id"],
                "preview": (s["preview"][:50] + "..." if s["preview"] and len(s["preview"]) > 50 else s["preview"]) or "New chat",
                "created_at": s["created_at"].isoformat() if s["created_at"] else None,
                "message_count": s["message_count"]
            }
            for s in sessions
        ]
    except Error as e:
        logger.error(f"Error getting recent sessions: {e}")
        return []

class ChatbotService:
    """LazyPay Assistant - Handles intelligent interactions with all LazyPay systems (Confluence, MySQL, Elastic, Jira)"""
    
    # Class-level (singleton) variables for caching
    _agent = None
    _confluence_mcp = None
    _mysql_mcp = None
    _elastic_mcp = None
    _jira_mcp = None
    _initialized = False
    _initialization_lock = False
    
    def __init__(self):
        pass
        
    def initialize_agent(self):
        """Initialize the LazyPay agent with all MCP tools (singleton pattern)"""
        # Return cached agent if already initialized
        if ChatbotService._initialized and ChatbotService._agent is not None:
            logger.info("⚡ Using cached agent (0ms)")
            return ChatbotService._agent
        
        # Prevent multiple simultaneous initializations
        if ChatbotService._initialization_lock:
            logger.info("⏳ Waiting for agent initialization to complete...")
            while ChatbotService._initialization_lock:
                time.sleep(0.1)
            return ChatbotService._agent
        
        # Begin initialization
        ChatbotService._initialization_lock = True
        start_time = time.time()
        logger.info("🔧 Initializing LazyPay Agent with all MCPs...")
        
        try:
            # Load all MCP configurations
            config_start = time.time()
            confluence_config = load_config(CONFLUENCE_MCP_CONFIG)
            mysql_config = load_config(MYSQL_MCP_CONFIG)
            elastic_config = load_config(ELASTIC_MCP_CONFIG)
            jira_config = load_config(JIRA_MCP_CONFIG)
            logger.info(f"⏱️  MCP configs loaded in {(time.time() - config_start) * 1000:.2f}ms")
            
            if not mysql_config:
                raise Exception("Could not load required MCP configuration (MySQL)")
            
            if not confluence_config:
                logger.warning("⚠️  Confluence MCP not available - continuing without it")
            
            # Get absolute paths to MCP server directories
            confluence_dir = os.path.join(BASE_DIR, 'confluence-mcp-server')
            mysql_dir = os.path.join(BASE_DIR, 'mysql-mcp-server')
            elastic_dir = os.path.join(BASE_DIR, 'elastic')
            jira_dir = os.path.join(BASE_DIR, 'jira-mcp-server')
            
            # Create MCP clients
            mcp_start = time.time()
            
            # Confluence MCP Client (optional)
            if confluence_config:
                ChatbotService._confluence_mcp = MCPClient(lambda: stdio_client(
                    StdioServerParameters(
                        command=confluence_config['command'],
                        args=confluence_config['args'],
                        env=confluence_config['env'],
                        cwd=confluence_dir
                    )
                ))
                logger.info("✅ Confluence MCP configured")
            else:
                logger.warning("⚠️  Confluence MCP not configured")
            
            # MySQL MCP Client (required)
            ChatbotService._mysql_mcp = MCPClient(lambda: stdio_client(
                StdioServerParameters(
                    command=mysql_config['command'],
                    args=mysql_config['args'],
                    env=mysql_config['env'],
                    cwd=mysql_dir
                )
            ))
            
            # Elastic MCP Client (optional)
            if elastic_config:
                ChatbotService._elastic_mcp = MCPClient(lambda: stdio_client(
                    StdioServerParameters(
                        command=elastic_config['command'],
                        args=elastic_config['args'],
                        env=elastic_config['env'],
                        cwd=elastic_dir
                    )
                ))
                logger.info("✅ Elastic MCP configured")
            
            # Jira MCP Client (optional)
            if jira_config:
                ChatbotService._jira_mcp = MCPClient(lambda: stdio_client(
                    StdioServerParameters(
                        command=jira_config['command'],
                        args=jira_config['args'],
                        env=jira_config['env'],
                        cwd=jira_dir
                    )
                ))
                logger.info("✅ Jira MCP configured")
            
            logger.info(f"⏱️  MCP clients created in {(time.time() - mcp_start) * 1000:.2f}ms")
            
            # Initialize MCP clients and get tools
            tools_start = time.time()
            
            # Enter context managers for all available MCPs
            confluence_tools = []
            if ChatbotService._confluence_mcp is not None:
                ChatbotService._confluence_mcp.__enter__()
                confluence_tools = ChatbotService._confluence_mcp.list_tools_sync()
                logger.info(f"✅ Confluence tools: {len(confluence_tools)}")
            else:
                logger.info("⚠️  Skipping Confluence (not configured)")
            
            ChatbotService._mysql_mcp.__enter__()
            mysql_tools = ChatbotService._mysql_mcp.list_tools_sync()
            logger.info(f"✅ MySQL tools: {len(mysql_tools)}")
            
            elastic_tools = []
            if ChatbotService._elastic_mcp:
                ChatbotService._elastic_mcp.__enter__()
                elastic_tools = ChatbotService._elastic_mcp.list_tools_sync()
                logger.info(f"✅ Elastic tools: {len(elastic_tools)}")
            
            jira_tools = []
            if ChatbotService._jira_mcp:
                ChatbotService._jira_mcp.__enter__()
                jira_tools = ChatbotService._jira_mcp.list_tools_sync()
                logger.info(f"✅ Jira tools: {len(jira_tools)}")
            
            # Combine all tools
            custom_tools = [execute_predefined_query, generate_sql_from_requirements]
            all_tools = custom_tools + confluence_tools + mysql_tools + elastic_tools + jira_tools
            
            logger.info(f"⏱️  Total tools loaded: {len(all_tools)} in {(time.time() - tools_start) * 1000:.2f}ms")
            
            # Create orchestrator agent
            agent_start = time.time()
            orchestrator_model = BedrockModel(model_id=ORCHESTRATOR_MODEL)
            ChatbotService._agent = Agent(
                system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
                model=orchestrator_model,
                tools=all_tools
            )
            logger.info(f"⏱️  Agent created in {(time.time() - agent_start) * 1000:.2f}ms")
            
            total_time = (time.time() - start_time) * 1000
            logger.info(f"✅ LazyPay Agent initialization complete in {total_time:.2f}ms")
            logger.info(f"   - Confluence: ✅ | MySQL: ✅ | Elastic: {'✅' if elastic_tools else '⚠️'} | Jira: {'✅' if jira_tools else '⚠️'}")
            
            ChatbotService._initialized = True
            return ChatbotService._agent
            
        finally:
            ChatbotService._initialization_lock = False
    
    def query(self, user_message, chat_history=None, user_uuid=None, safety_instructions=None):
        """Process a user query and return response with chat history context, UUID, and security constraints"""
        query_start = time.time()
        logger.info(f"📥 Processing query: '{user_message[:50]}...' (UUID: {user_uuid})")
        
        try:
            # Initialize agent
            init_start = time.time()
            agent = self.initialize_agent()
            init_time = (time.time() - init_start) * 1000
            logger.info(f"⏱️  Agent initialization: {init_time:.2f}ms")
            
            # Build context with safety instructions, UUID, and chat history
            context_message = ""
            
            # Add safety instructions FIRST (highest priority)
            if safety_instructions:
                context_message = f"{safety_instructions}\n\n"
                logger.info(f"🔒 Including security constraints for UUID: {user_uuid}")
            
            # Add UUID context
            if user_uuid:
                context_message += f"[User UUID: {user_uuid}]\n\n"
                logger.info(f"🆔 Including user UUID in context: {user_uuid}")
            
            # Add chat history for context
            if chat_history and len(chat_history) > 0:
                history_context = "📜 Recent Conversation Context:\n"
                for msg in chat_history[-5:]:
                    role = "User" if msg['role'] == 'user' else "Assistant"
                    history_context += f"{role}: {msg['content'][:100]}...\n"
                
                context_message += f"{history_context}\n\n"
                logger.info(f"📚 Using chat history context ({len(chat_history)} messages)")
            
            # Add the actual user question
            context_message += f"User Question: {user_message}"
            
            # Execute query with agent
            exec_start = time.time()
            response = agent(context_message)
            exec_time = (time.time() - exec_start) * 1000
            logger.info(f"⏱️  Agent execution (SQL + Response): {exec_time:.2f}ms")
            
            total_time = (time.time() - query_start) * 1000
            logger.info(f"✅ Total query processing: {total_time:.2f}ms")
            
            return {
                "success": True,
                "response": str(response),
                "timestamp": datetime.now().isoformat(),
                "metrics": {
                    "total_ms": round(total_time, 2),
                    "init_ms": round(init_time, 2),
                    "execution_ms": round(exec_time, 2)
                }
            }
        except Exception as e:
            error_time = (time.time() - query_start) * 1000
            logger.error(f"❌ Query failed after {error_time:.2f}ms: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    @classmethod
    def cleanup(cls):
        """Cleanup resources (class method for singleton)"""
        try:
            if cls._confluence_mcp:
                cls._confluence_mcp.__exit__(None, None, None)
                logger.info("🧹 Confluence MCP cleaned up")
            if cls._mysql_mcp:
                cls._mysql_mcp.__exit__(None, None, None)
                logger.info("🧹 MySQL MCP cleaned up")
            if cls._elastic_mcp:
                cls._elastic_mcp.__exit__(None, None, None)
                logger.info("🧹 Elastic MCP cleaned up")
            if cls._jira_mcp:
                cls._jira_mcp.__exit__(None, None, None)
                logger.info("🧹 Jira MCP cleaned up")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
        
        cls._agent = None
        cls._confluence_mcp = None
        cls._mysql_mcp = None
        cls._elastic_mcp = None
        cls._jira_mcp = None
        cls._initialized = False

# Initialize chatbot service
chatbot = ChatbotService()

def initialize_chatbot_on_startup():
    """Pre-initialize the agent at startup for faster first request"""
    logger.info("=" * 80)
    logger.info("🚀 CHATBOT STARTUP INITIALIZATION")
    logger.info("=" * 80)
    try:
        start = time.time()
        chatbot.initialize_agent()
        duration = (time.time() - start) * 1000
        
        logger.info("=" * 80)
        logger.info(f"✅ CHATBOT READY! Initialization: {duration:.2f}ms")
        logger.info("⚡ All subsequent requests will use cached agent (0ms init time)")
        logger.info("=" * 80)
        return True
    except Exception as e:
        logger.error("=" * 80)
        logger.error(f"❌ STARTUP INITIALIZATION FAILED: {e}")
        logger.error("⚠️  Agent will initialize on first request instead")
        logger.error("=" * 80)
        return False

@app.route('/')
def index():
    """Serve the login or chat interface based on authentication"""
    # Check if user has valid token in session
    if 'token' in session:
        result = verify_token(session['token'])
        if result['valid']:
            return render_template('index.html')
    
    # Redirect to login if not authenticated
    return redirect(url_for('login_page'))

@app.route('/login')
def login_page():
    """Serve the login page"""
    return render_template('login.html')

@app.route('/lazypay/login')
def lazypay_login():
    """Serve the LazyPay mobile app login page"""
    return render_template('lazypay_login.html')

@app.route('/lazypay/app')
def lazypay_app():
    """Serve the LazyPay mobile app main interface"""
    return render_template('lazypay_app.html')

@app.route('/api/login', methods=['POST'])
def login():
    """Authenticate user and create session"""
    data = request.json
    mobile = data.get('mobile', '').strip()
    password = data.get('password', '').strip()
    
    if not mobile or not password:
        return jsonify({"error": "Mobile and password are required"}), 400
    
    # Authenticate user
    result = authenticate_user(mobile, password)
    
    if result['success']:
        # Store token in session
        session['token'] = result['token']
        session['user'] = result['user']
        
        logger.info(f"✅ User logged in: {mobile} (UUID: {result['user'].get('uuid', 'N/A')})")
        
        return jsonify({
            "success": True,
            "user": result['user'],
            "token": result['token'],
            "message": "Login successful"
        })
    else:
        return jsonify({"error": result['error']}), 401

@app.route('/api/auth/login', methods=['POST'])
def auth_login():
    """LazyPay app authentication endpoint"""
    data = request.json
    mobile = data.get('mobile', '').strip()
    password = data.get('password', '').strip()
    
    if not mobile or not password:
        return jsonify({"success": False, "error": "Mobile and password are required"}), 400
    
    # Authenticate user
    result = authenticate_user(mobile, password)
    
    if result['success']:
        logger.info(f"✅ LazyPay User logged in: {mobile} (UUID: {result['user'].get('uuid', 'N/A')})")
        
        return jsonify({
            "success": True,
            "user": result['user'],
            "token": result['token']
        })
    else:
        return jsonify({"success": False, "error": result['error']}), 401

@app.route('/api/logout', methods=['POST'])
@token_required
def logout():
    """Logout user and clear session"""
    mobile = request.current_user.get('mobile', 'unknown')
    session.clear()
    logger.info(f"👋 User logged out: {mobile}")
    
    return jsonify({"success": True, "message": "Logged out successfully"})

@app.route('/api/verify', methods=['GET'])
@token_required
def verify():
    """Verify current session"""
    user_info = get_user_info(request.current_user['user_id'])
    
    return jsonify({
        "valid": True,
        "user": {
            "id": user_info['id'],
            "username": user_info['username'],
            "email": user_info['email'],
            "full_name": user_info['full_name']
        }
    })

@app.route('/api/chat', methods=['POST'])
@token_required
def chat():
    """Handle chat messages (requires authentication)"""
    request_start = time.time()
    
    # Get user info from token
    user_mobile = request.current_user.get('mobile', 'unknown')
    user_uuid = request.current_user.get('user_uuid')
    user_id = request.current_user['user_id']
    
    logger.info("=" * 80)
    logger.info(f"🚀 NEW CHAT REQUEST from user: {user_mobile} (UUID: {user_uuid})")
    
    data = request.json
    user_message = data.get('message', '').strip()
    session_id = data.get('session_id')
    
    if not user_message:
        return jsonify({"error": "Message is required"}), 400
    
    # Validate query for security
    if user_uuid:
        validator = QueryValidator(str(user_uuid))
        validation_result = validator.validate_query(user_message)
        
        if not validation_result['valid']:
            logger.warning(f"🚫 Query blocked for user {user_mobile}: {validation_result['reason']}")
            logger.warning(f"   Query: {user_message[:100]}...")
            
            # Save the attempt to database for audit
            if not session_id:
                session_id = str(uuid.uuid4())
                save_session(session_id, user_id)
            save_message(session_id, "user", user_message)
            save_message(session_id, "assistant", validation_result['message'])
            
            return jsonify({
                "response": validation_result['message'],
                "session_id": session_id,
                "timestamp": datetime.now().isoformat(),
                "blocked": True,
                "reason": validation_result['reason']
            })
    else:
        logger.warning("⚠️ No UUID found in token, allowing query without validation")
    
    # Create or get session
    session_start = time.time()
    if not session_id:
        session_id = str(uuid.uuid4())
        save_session(session_id, user_id)
        logger.info(f"📝 New session created: {session_id}")
    else:
        # Ensure session exists
        save_session(session_id, user_id)
        logger.info(f"📝 Using existing session: {session_id}")
    session_time = (time.time() - session_start) * 1000
    logger.info(f"⏱️  Session handling: {session_time:.2f}ms")
    
    # Get chat history for context
    chat_history = get_session_messages(session_id)
    
    # Save user message to database
    save_msg_start = time.time()
    save_message(session_id, "user", user_message)
    save_msg_time = (time.time() - save_msg_start) * 1000
    
    # Get bot response with chat history context, UUID, and safety instructions
    query_start = time.time()
    safety_instructions = get_safety_instructions(str(user_uuid)) if user_uuid else None
    result = chatbot.query(
        user_message, 
        chat_history=chat_history, 
        user_uuid=user_uuid,
        safety_instructions=safety_instructions
    )
    query_time = (time.time() - query_start) * 1000
    
    if result["success"]:
        bot_response = result["response"]
        
        # Save bot response to database
        save_resp_start = time.time()
        save_message(session_id, "assistant", bot_response)
        save_resp_time = (time.time() - save_resp_start) * 1000
        
        total_time = (time.time() - request_start) * 1000
        
        # Log comprehensive timing breakdown
        logger.info("📊 TIMING BREAKDOWN:")
        logger.info(f"   • Session setup: {session_time:.2f}ms")
        logger.info(f"   • Chat history retrieved: {len(chat_history)} messages")
        logger.info(f"   • Save user message: {save_msg_time:.2f}ms")
        logger.info(f"   • Query processing: {query_time:.2f}ms")
        if "metrics" in result:
            logger.info(f"     - Agent init: {result['metrics']['init_ms']:.2f}ms")
            logger.info(f"     - Agent execution: {result['metrics']['execution_ms']:.2f}ms")
        logger.info(f"   • Save bot response: {save_resp_time:.2f}ms")
        logger.info(f"🏁 TOTAL REQUEST TIME: {total_time:.2f}ms")
        logger.info("=" * 80)
        
        return jsonify({
            "response": bot_response,
            "session_id": session_id,
            "timestamp": result["timestamp"],
            "user_uuid": user_uuid,
            "performance": {
                "total_ms": round(total_time, 2),
                "session_setup_ms": round(session_time, 2),
                "save_user_message_ms": round(save_msg_time, 2),
                "query_processing_ms": round(query_time, 2),
                "save_bot_response_ms": round(save_resp_time, 2),
                "history_messages": len(chat_history)
            }
        })
    else:
        error_time = (time.time() - request_start) * 1000
        logger.error(f"❌ Request failed after {error_time:.2f}ms")
        logger.info("=" * 80)
        return jsonify({
            "error": result["error"],
            "session_id": session_id
        }), 500

@app.route('/api/history/<session_id>', methods=['GET'])
def get_history(session_id):
    """Get chat history for a session"""
    messages = get_session_messages(session_id)
    
    if not messages:
        return jsonify({"error": "Session not found or no messages"}), 404
    
    return jsonify({
        "session_id": session_id,
        "messages": messages
    })

@app.route('/api/sessions', methods=['GET'])
def get_sessions():
    """Get all chat sessions"""
    sessions_list = get_recent_sessions(limit=10)
    return jsonify({"sessions": sessions_list})

@app.route('/api/session/<session_id>', methods=['DELETE'])
@token_required
def delete_session(session_id):
    """Delete a chat session"""
    try:
        # Get user info from token
        user_id = request.current_user['user_id']
        user_mobile = request.current_user.get('mobile', 'unknown')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # First, verify the session belongs to the user
        cursor.execute("SELECT user_id FROM chat_sessions WHERE session_id = %s", (session_id,))
        result = cursor.fetchone()
        
        if not result:
            cursor.close()
            conn.close()
            return jsonify({
                "success": False,
                "error": "Session not found"
            }), 404
        
        if result[0] != user_id:
            cursor.close()
            conn.close()
            return jsonify({
                "success": False,
                "error": "Unauthorized to delete this session"
            }), 403
        
        # Delete all messages in the session
        cursor.execute("DELETE FROM chat_messages WHERE session_id = %s", (session_id,))
        message_count = cursor.rowcount
        
        # Delete the session
        cursor.execute("DELETE FROM chat_sessions WHERE session_id = %s", (session_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"Deleted session {session_id} for user {user_mobile} ({message_count} messages)")
        
        return jsonify({
            "success": True,
            "message": f"Session deleted successfully ({message_count} messages removed)"
        })
    except Exception as e:
        logger.error(f"Error deleting session: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/new-session', methods=['POST'])
def new_session():
    """Create a new chat session"""
    session_id = str(uuid.uuid4())
    save_session(session_id)
    return jsonify({"session_id": session_id})

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "LazyPay Assistant",
        "timestamp": datetime.now().isoformat(),
        "agent_cached": ChatbotService._initialized
    })

@app.route('/api/performance', methods=['GET'])
def performance_info():
    """Get performance and configuration information"""
    return jsonify({
        "agent_status": {
            "initialized": ChatbotService._initialized,
            "cached": ChatbotService._agent is not None,
            "initialization_mode": "startup" if ChatbotService._initialized else "on-demand"
        },
        "models": {
            "orchestrator": ORCHESTRATOR_MODEL,
            "sql_generation": SQL_GENERATION_MODEL,
            "response": RESPONSE_MODEL
        },
        "optimizations": {
            "agent_caching": "enabled",
            "mcp_tools_caching": "enabled",
            "startup_initialization": "enabled"
        },
        "prompts_config": {
            "location": "/Users/vaibhav.manjule/Documents/heckathon/chatbot/prompts_config.py",
            "customizable": True,
            "available_custom_prompts": ["data_analysis", "business_intelligence", "technical_debug"]
        }
    })

if __name__ == '__main__':
    try:
        port = int(os.getenv('PORT', FLASK_PORT))
        
        # Kill any process using the port before starting
        print(f"🔍 Checking port {port}...")
        if kill_port(port):
            print(f"✅ Port {port} is now free")
        else:
            print(f"✅ Port {port} is available")
        
        print("\n🚀 Starting LazyPay Assistant Service...")
        print(f"💳 LazyPay Database: {MYSQL_DATABASE}")
        print("🤖 AI Models: Claude Sonnet 4, Claude Haiku, Nova Lite")
        print(f"🌐 Server: http://localhost:{port}")
        print("\n⏳ Initializing LazyPay Assistant (this may take a few seconds)...")
        
        # Pre-initialize agent for faster first request
        if initialize_chatbot_on_startup():
            print("✅ Agent ready!\n")
            print("Press Ctrl+C to stop the server\n")
        else:
            print("⚠️  Agent initialization failed, will retry on first request\n")
        
        app.run(host='0.0.0.0', port=port, debug=True, threaded=True, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\n🛑 Stopping server...")
        ChatbotService.cleanup()
        print("✓ Cleanup complete. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        ChatbotService.cleanup()

