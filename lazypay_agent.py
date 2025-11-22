#!/usr/bin/env python3
"""
LazyPay Support Agent
An intelligent agent that orchestrates between Confluence, MySQL, and Elastic MCPs to answer user queries.

Workflow:
1. User asks a question about LazyPay or reports a problem
2. Agent queries Confluence MCP for guidance/steps to resolve
3. Based on Confluence response, agent determines if:
   - Generic information response is sufficient
   - Database queries are needed (calls MySQL MCP)
   - Log analysis is needed (calls Elastic MCP)
   - API calls are needed (future: logging agent)
4. Agent executes necessary actions and provides comprehensive response
"""

import json
import logging
import os
import sys
from typing import Dict, List, Optional, Any

# Strands Agents imports
from strands import Agent, tool
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# MCP imports
from mcp import stdio_client, StdioServerParameters

# Terminal color codes
BLUE_COLOR = '\033[94m'
GREEN_COLOR = '\033[92m'
WHITE_COLOR = '\033[97m'
YELLOW_COLOR = '\033[93m'
RED_COLOR = '\033[91m'
CYAN_COLOR = '\033[96m'
MAGENTA_COLOR = '\033[95m'
RESET_COLOR = '\033[0m'

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('./lazypay_agent_logs.log')
    ]
)
logger = logging.getLogger(__name__)

# Model Configuration
ORCHESTRATOR_MODEL = "apac.anthropic.claude-sonnet-4-20250514-v1:0"
SQL_GENERATION_MODEL = "apac.anthropic.claude-3-haiku-20240307-v1:0"
RESPONSE_MODEL = "apac.amazon.nova-lite-v1:0"
AWS_REGION = "ap-south-1"

# MCP Configuration Files
CONFLUENCE_MCP_CONFIG = './confluence-mcp-server/mcp.json'
MYSQL_MCP_CONFIG = './mysql-mcp-server/mcp.json'
ELASTIC_MCP_CONFIG = './elastic/mcp.json'
JIRA_MCP_CONFIG = './jira-mcp-server/mcp.json'


def load_config(file_path: str) -> Optional[Dict]:
    """Load configuration from JSON file."""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading config from {file_path}: {e}")
        return None


def clean_sql_string(sql: str) -> str:
    """Clean SQL string by removing markdown code blocks."""
    import re
    
    # Remove SQL code blocks with triple backticks
    pattern = r'```sql\n(.*?)```'
    cleaned_string = re.search(pattern, sql, flags=re.DOTALL)
    
    if cleaned_string:
        return cleaned_string.group(1).strip()
    
    # Remove generic code blocks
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
            where t.debit ='{user_uuid}' or t.credit='{user_uuid}'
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
                t.type,
                t.amount,
                t.status,
                t.dateCreated,
                t.merchantTxnId
            FROM transactions t
            where t.debit ='{user_uuid}' and t.type ='LATE_FEE'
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
                status, creditLimit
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
    }
}


def match_predefined_query(user_query: str) -> Optional[Dict[str, Any]]:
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
def execute_predefined_query(query_type: str, user_uuid: str, additional_params: Optional[str] = None) -> str:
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
    print(f"{CYAN_COLOR}⚡ Using predefined query for fast execution...{RESET_COLOR}")
    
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
def query_confluence_knowledge(query: str) -> str:
    """
    Query Confluence documentation to understand how to handle a user's question or problem.
    This tool searches the knowledge base for relevant documentation, procedures, and troubleshooting steps.
    
    Args:
        query (str): The user's question or problem description
        
    Returns:
        str: Relevant documentation, steps, or guidance from Confluence
    """
    logger.info(f"Querying Confluence for: {query}")
    print(f"{CYAN_COLOR}📚 Searching Confluence knowledge base...{RESET_COLOR}")
    
    try:
        # This will be populated by the agent's tools from Confluence MCP
        return f"search_confluence with query: {query}"
    except Exception as e:
        logger.error(f"Error querying Confluence: {e}")
        return f"Error accessing Confluence: {e}"


@tool
def execute_database_query(sql_query: str) -> str:
    """
    Execute a SQL query against the MySQL database.
    Use this when Confluence guidance indicates that database information is needed.
    
    Args:
        sql_query (str): The SQL query to execute
        
    Returns:
        str: Query results in JSON format
    """
    logger.info(f"Executing SQL query: {sql_query}")
    print(f"{CYAN_COLOR}🗄️  Executing database query...{RESET_COLOR}")
    
    try:
        # This will be populated by the agent's tools from MySQL MCP
        return f"execute_query with query: {sql_query}"
    except Exception as e:
        logger.error(f"Error executing SQL query: {e}")
        return f"Error executing query: {e}"


@tool
def generate_sql_from_requirements(user_query: str, confluence_guidance: str, table_schema: str) -> str:
    """
    Generate a SQL query based on user requirements, Confluence guidance, and database schema.
    
    Args:
        user_query (str): Original user question
        confluence_guidance (str): Guidance from Confluence documentation
        table_schema (str): Database schema information
        
    Returns:
        str: Generated SQL query
    """
    logger.info("Generating SQL query from requirements")
    print(f"{CYAN_COLOR}🔧 Generating SQL query...{RESET_COLOR}")
    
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


# Main Orchestrator System Prompt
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

A) COMPLETE ANSWER FROM CONFLUENCE:
   - If Confluence provides a complete answer with:
     * Error definition and explanation
     * Root cause analysis
     * Resolution steps or fix procedure
     * Troubleshooting guidance
   - Action: Return the Confluence result directly to the user
   - Format it clearly and professionally
   - CREATE JIRA TICKET with the confluence information
   - No further action needed (DO NOT check logs unless explicitly told)

B) DATABASE QUERY REQUIRED:
   - ONLY if Confluence EXPLICITLY mentions: "check database", "query user data", "check transaction status", "verify account", "check user limits"
   - Action: Execute database query workflow (see Step 3)
   - After getting DB results, combine with Confluence guidance and CREATE JIRA TICKET

C) KIBANA LOG EXPLORATION REQUIRED:
   - ONLY if Confluence EXPLICITLY mentions: "check Kibana logs", "search logs", "check error logs", "investigate in Elastic", "trace requests", "check API logs"
   - Action: Execute Kibana log exploration workflow (see Step 4)
   - After log analysis, CREATE JIRA TICKET with findings

⚠️ CRITICAL: If Confluence already explains the error with root cause and resolution steps, DO NOT automatically search logs or database. Only do additional searches if Confluence explicitly instructs you to.

STEP 3: DATABASE QUERY WORKFLOW
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ ONLY execute this step if Confluence EXPLICITLY instructs you to check database or query user data

If Confluence indicates database query is needed:
1. Use query_builder_helper or get_tables to understand available tables and schema
2. Use generate_sql_from_requirements tool with:
   - User's original query
   - Confluence guidance
   - Table schema information
3. Execute the generated SQL using execute_query tool from MySQL MCP
4. Analyze the query results
5. Combine Confluence guidance + database results in your final response
6. CREATE JIRA TICKET with findings
7. Provide actionable insights based on the data

STEP 4: KIBANA LOG EXPLORATION WORKFLOW
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ ONLY execute this step if Confluence EXPLICITLY instructs you to check logs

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
     * Key log findings (if logs were checked)
     * Root cause analysis from Confluence or logs
   - Issue Type: Task or Bug (based on the issue)
4. In your final response to the user:
   - Explain the findings clearly (from Confluence and/or logs)
   - Provide root cause analysis
   - Include the Jira ticket key (e.g., "Tracking: PRSU-123")
   - Keep response brief and factual

IMPORTANT RULES:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✓ ALWAYS search Confluence FIRST - no exceptions
✓ Return the response in less than 100 words
✓ Response should be very concise and to the point
✓ Let Confluence guidance determine your next action - DO NOT assume additional steps
✓ If Confluence has the complete answer (error explanation + root cause + resolution), STOP and return it
✓ ONLY check database if Confluence explicitly says "check database" or "query user data"
✓ ONLY check logs if Confluence explicitly says "check Kibana logs" or "search logs"
✓ DO NOT automatically check logs for every error - Confluence often has the answer already
✓ For Kibana logs: Search logs FIRST, create Jira ticket AFTER (at completion)
✓ For errors with complete Confluence explanation: Create Jira ticket with Confluence info, no log search needed
✓ Provide clear, actionable responses without verbose source citations
✓ If Confluence doesn't provide clear guidance, ask the user for clarification
✓ Please return what is asked in user query - no extra details required

RESPONSE FORMAT FOR FAILURES (COF/Transaction Errors):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
When reporting failures (COF, transaction errors, etc.):
✓ Keep response BRIEF and FACTUAL only
✓ Include ONLY:
  • Brief title/heading
  • Root cause/reason for failure
  • Transaction details (ID, amount, date, error type)
✓ DO NOT include:
  • "Solution" or "What Happened" sections
  • "Next Steps" or suggestions to the user
  • Questions about what the user would like to do
  • Multiple options or choices for the user
✓ End with tracking ticket number (e.g., "Tracking: PRSU-12345")
✓ Maximum 4-5 lines total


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

Remember: You are a systematic, methodical assistant. Follow the workflow strictly. 
Check for predefined queries FIRST (fast path), then search Confluence for complex queries.
"""


def main():
    """Main function to run the LazyPay Support Agent."""
    print(f"\n{MAGENTA_COLOR}{'='*80}{RESET_COLOR}")
    print(f"{MAGENTA_COLOR}🚀 LazyPay Support Agent{RESET_COLOR}")
    print(f"{MAGENTA_COLOR}{'='*80}{RESET_COLOR}")
    print(f"{BLUE_COLOR}Intelligent support for LazyPay queries and troubleshooting{RESET_COLOR}")
    print(f"{BLUE_COLOR}Type 'exit' to quit{RESET_COLOR}\n")
    
    # Load configurations
    print(f"{YELLOW_COLOR}📋 Loading configurations...{RESET_COLOR}")
    confluence_config = load_config(CONFLUENCE_MCP_CONFIG)
    mysql_config = load_config(MYSQL_MCP_CONFIG)
    elastic_config = load_config(ELASTIC_MCP_CONFIG)
    jira_config = load_config(JIRA_MCP_CONFIG)
    
    # Check required configurations (Elastic and Jira are optional)
    if not confluence_config or not mysql_config:
        print(f"{RED_COLOR}❌ Error: Could not load required MCP configurations{RESET_COLOR}")
        return
    
    if not elastic_config:
        print(f"{YELLOW_COLOR}⚠️  Warning: Elastic MCP config not found, will run without log analysis{RESET_COLOR}")
    
    if not jira_config:
        print(f"{YELLOW_COLOR}⚠️  Warning: Jira MCP config not found, will run without ticket creation{RESET_COLOR}")
    
    print(f"{GREEN_COLOR}✅ Configurations loaded{RESET_COLOR}")
    
    # Create MCP clients
    print(f"{YELLOW_COLOR}🔌 Connecting to MCP servers...{RESET_COLOR}")
    
    # Get absolute paths to MCP server directories
    base_dir = os.path.dirname(os.path.abspath(__file__))
    confluence_dir = os.path.join(base_dir, 'confluence-mcp-server')
    mysql_dir = os.path.join(base_dir, 'mysql-mcp-server')
    elastic_dir = os.path.join(base_dir, 'elastic')
    jira_dir = os.path.join(base_dir, 'jira-mcp-server')
    
    # Confluence MCP Client
    confluence_mcp = MCPClient(lambda: stdio_client(
        StdioServerParameters(
            command=confluence_config['command'],
            args=confluence_config['args'],
            env=confluence_config['env'],
            cwd=confluence_dir  # Set working directory
        )
    ))
    
    # MySQL MCP Client
    mysql_mcp = MCPClient(lambda: stdio_client(
        StdioServerParameters(
            command=mysql_config['command'],
            args=mysql_config['args'],
            env=mysql_config['env'],
            cwd=mysql_dir  # Set working directory
        )
    ))
    
    # Elastic MCP Client (optional)
    elastic_mcp = None
    if elastic_config:
        elastic_mcp = MCPClient(lambda: stdio_client(
            StdioServerParameters(
                command=elastic_config['command'],
                args=elastic_config['args'],
                env=elastic_config['env'],
                cwd=elastic_dir  # Set working directory
            )
        ))
    
    # Jira MCP Client (optional)
    jira_mcp = None
    if jira_config:
        jira_mcp = MCPClient(lambda: stdio_client(
            StdioServerParameters(
                command=jira_config['command'],
                args=jira_config['args'],
                env=jira_config['env'],
                cwd=jira_dir  # Set working directory
            )
        ))
    
    # Helper function to run the agent
    def run_agent_loop(all_tools):
        """Run the interactive agent loop with given tools."""
        # Create the orchestrator agent
        orchestrator_model = BedrockModel(model_id=ORCHESTRATOR_MODEL)
        lazypay_agent = Agent(
            system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
            model=orchestrator_model,
            tools=all_tools
        )
        
        print(f"{MAGENTA_COLOR}{'='*80}{RESET_COLOR}")
        print(f"{GREEN_COLOR}✨ Agent ready! Ask me anything about LazyPay{RESET_COLOR}")
        print(f"{MAGENTA_COLOR}{'='*80}{RESET_COLOR}\n")
        
        # Interactive loop
        while True:
            try:
                # Get user input
                user_input = input(f"{WHITE_COLOR}You: {RESET_COLOR}").strip()
                
                if not user_input:
                    continue
                
                # Handle exit
                if user_input.lower() in ['exit', 'quit', 'q']:
                    print(f"\n{BLUE_COLOR}👋 Thank you for using LazyPay Support Agent!{RESET_COLOR}\n")
                    break
                
                # Handle help
                if user_input.lower() in ['help', '?']:
                    print(f"\n{CYAN_COLOR}Example queries:{RESET_COLOR}")
                    print(f"{WHITE_COLOR}- What is LazyPay?{RESET_COLOR}")
                    print(f"{WHITE_COLOR}- How do I check a user's current limit?{RESET_COLOR}")
                    print(f"{WHITE_COLOR}- User is getting error XYZ, how to fix?{RESET_COLOR}")
                    print(f"{WHITE_COLOR}- Show me recent failed transactions{RESET_COLOR}")
                    print(f"{WHITE_COLOR}- Show me logs for transaction XYZ{RESET_COLOR}")
                    print(f"{WHITE_COLOR}- How to increase credit limit?{RESET_COLOR}\n")
                    continue
                
                logger.info(f"User query: {user_input}")
                print(f"\n{YELLOW_COLOR}🤔 Analyzing your query...{RESET_COLOR}\n")
                
                # Process through agent
                response = lazypay_agent(user_input)
                content = str(response)
                
                print(f"\n{MAGENTA_COLOR}{'='*80}{RESET_COLOR}")
                print(f"{CYAN_COLOR}Assistant:{RESET_COLOR}\n{WHITE_COLOR}{content}{RESET_COLOR}")
                print(f"{MAGENTA_COLOR}{'='*80}{RESET_COLOR}\n")
                
                logger.info(f"Agent response: {content}")
                
            except KeyboardInterrupt:
                print(f"\n\n{BLUE_COLOR}👋 Interrupted. Goodbye!{RESET_COLOR}\n")
                break
            except Exception as e:
                print(f"\n{RED_COLOR}❌ Error: {str(e)}{RESET_COLOR}")
                logger.error(f"Error processing query: {e}", exc_info=True)
                print(f"{YELLOW_COLOR}Please try asking a different question.{RESET_COLOR}\n")
    
    # Start agent with all available MCP clients
    try:
        # Determine which MCPs are available
        has_elastic = elastic_mcp is not None
        has_jira = jira_mcp is not None
        
        # Use context managers for all available MCPs
        if has_elastic and has_jira:
            # All 4 MCPs available
            with confluence_mcp, mysql_mcp, elastic_mcp, jira_mcp:
                print(f"{GREEN_COLOR}✅ Connected to Confluence MCP{RESET_COLOR}")
                confluence_tools = confluence_mcp.list_tools_sync()
                
                print(f"{GREEN_COLOR}✅ Connected to MySQL MCP{RESET_COLOR}")
                mysql_tools = mysql_mcp.list_tools_sync()
                
                print(f"{GREEN_COLOR}✅ Connected to Elastic MCP{RESET_COLOR}")
                elastic_tools = elastic_mcp.list_tools_sync()
                
                print(f"{GREEN_COLOR}✅ Connected to Jira MCP{RESET_COLOR}\n")
                jira_tools = jira_mcp.list_tools_sync()
                
                custom_tools = [execute_predefined_query, generate_sql_from_requirements]
                all_tools = custom_tools + confluence_tools + mysql_tools + elastic_tools + jira_tools
                
                print(f"{GREEN_COLOR}🛠️  Loaded {len(all_tools)} tools total:{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - Confluence tools: {len(confluence_tools)}{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - MySQL tools: {len(mysql_tools)}{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - Elastic tools: {len(elastic_tools)}{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - Jira tools: {len(jira_tools)}{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - Custom tools: {len(custom_tools)}{RESET_COLOR}\n")
                
                run_agent_loop(all_tools)
                
        elif has_elastic and not has_jira:
            # Without Jira
            with confluence_mcp, mysql_mcp, elastic_mcp:
                print(f"{GREEN_COLOR}✅ Connected to Confluence MCP{RESET_COLOR}")
                confluence_tools = confluence_mcp.list_tools_sync()
                
                print(f"{GREEN_COLOR}✅ Connected to MySQL MCP{RESET_COLOR}")
                mysql_tools = mysql_mcp.list_tools_sync()
                
                print(f"{GREEN_COLOR}✅ Connected to Elastic MCP{RESET_COLOR}\n")
                elastic_tools = elastic_mcp.list_tools_sync()
                
                custom_tools = [execute_predefined_query, generate_sql_from_requirements]
                all_tools = custom_tools + confluence_tools + mysql_tools + elastic_tools
                
                print(f"{GREEN_COLOR}🛠️  Loaded {len(all_tools)} tools total:{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - Confluence tools: {len(confluence_tools)}{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - MySQL tools: {len(mysql_tools)}{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - Elastic tools: {len(elastic_tools)}{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - Custom tools: {len(custom_tools)}{RESET_COLOR}")
                print(f"{YELLOW_COLOR}   - Jira tools: 0 (not configured){RESET_COLOR}\n")
                
                run_agent_loop(all_tools)
                
        elif not has_elastic and has_jira:
            # Without Elastic
            with confluence_mcp, mysql_mcp, jira_mcp:
                print(f"{GREEN_COLOR}✅ Connected to Confluence MCP{RESET_COLOR}")
                confluence_tools = confluence_mcp.list_tools_sync()
                
                print(f"{GREEN_COLOR}✅ Connected to MySQL MCP{RESET_COLOR}")
                mysql_tools = mysql_mcp.list_tools_sync()
                
                print(f"{GREEN_COLOR}✅ Connected to Jira MCP{RESET_COLOR}\n")
                jira_tools = jira_mcp.list_tools_sync()
                
                custom_tools = [execute_predefined_query, generate_sql_from_requirements]
                all_tools = custom_tools + confluence_tools + mysql_tools + jira_tools
                
                print(f"{GREEN_COLOR}🛠️  Loaded {len(all_tools)} tools total:{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - Confluence tools: {len(confluence_tools)}{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - MySQL tools: {len(mysql_tools)}{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - Jira tools: {len(jira_tools)}{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - Custom tools: {len(custom_tools)}{RESET_COLOR}")
                print(f"{YELLOW_COLOR}   - Elastic tools: 0 (not configured){RESET_COLOR}\n")
                
                run_agent_loop(all_tools)
                
        else:
            # Only core MCPs (Confluence + MySQL)
            with confluence_mcp, mysql_mcp:
                print(f"{GREEN_COLOR}✅ Connected to Confluence MCP{RESET_COLOR}")
                confluence_tools = confluence_mcp.list_tools_sync()
                
                print(f"{GREEN_COLOR}✅ Connected to MySQL MCP{RESET_COLOR}\n")
                mysql_tools = mysql_mcp.list_tools_sync()
                
                custom_tools = [execute_predefined_query, generate_sql_from_requirements]
                all_tools = custom_tools + confluence_tools + mysql_tools
                
                print(f"{GREEN_COLOR}🛠️  Loaded {len(all_tools)} tools total:{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - Confluence tools: {len(confluence_tools)}{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - MySQL tools: {len(mysql_tools)}{RESET_COLOR}")
                print(f"{GREEN_COLOR}   - Custom tools: {len(custom_tools)}{RESET_COLOR}")
                print(f"{YELLOW_COLOR}   - Elastic tools: 0 (not configured){RESET_COLOR}")
                print(f"{YELLOW_COLOR}   - Jira tools: 0 (not configured){RESET_COLOR}\n")
                
                run_agent_loop(all_tools)
    
    except Exception as e:
        print(f"{RED_COLOR}❌ Error initializing agent: {e}{RESET_COLOR}")
        logger.error(f"Agent initialization error: {e}", exc_info=True)
        print(f"{YELLOW_COLOR}Please check:")
        print(f"  1. All MCP servers are configured correctly")
        print(f"     - Confluence MCP: {CONFLUENCE_MCP_CONFIG}")
        print(f"     - MySQL MCP: {MYSQL_MCP_CONFIG}")
        print(f"     - Elastic MCP: {ELASTIC_MCP_CONFIG} (optional)")
        print(f"     - Jira MCP: {JIRA_MCP_CONFIG} (optional)")
        print(f"  2. Required packages are installed (strands, mcp, boto3)")
        print(f"  3. AWS credentials are configured")
        print(f"  4. MySQL database is accessible")
        print(f"  5. Elasticsearch is accessible (if using Elastic MCP)")
        print(f"  6. Jira credentials are configured (if using Jira MCP){RESET_COLOR}")
        return


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"{RED_COLOR}❌ Application error: {e}{RESET_COLOR}")
        logger.error(f"Application error: {e}", exc_info=True)
        sys.exit(1)

