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

Your workflow:

1. **Understand the Query**: 
   - Listen carefully to the user's question or problem
   - Identify if it's about: account status, transactions, limits, errors, technical issues, etc.

2. **Consult Confluence Knowledge Base**:
   - ALWAYS start by searching Confluence documentation using search_confluence tool
   - Look for: troubleshooting steps, procedures, known issues, resolution guides
   - The Confluence response will tell you what actions to take

3. **Analyze Confluence Guidance**:
   - Read the Confluence response carefully
   - Determine what type of action is needed:
     * Generic Information: If Confluence provides complete answer, use it
     * Database Query: If guidance mentions checking user data, transactions, limits, status, etc.
     * Log Analysis: If guidance mentions checking logs, errors, API traces, debugging issues
     * API Call: If guidance mentions calling specific APIs (note: not yet implemented)

4. **Execute Required Actions**:
   - If DATABASE QUERY needed:
     a) First use get_tables or query_builder_helper to understand available tables
     b) Use generate_sql_from_requirements to create the SQL query
     c) Execute the query using execute_query from MySQL MCP
     d) Analyze the results
   
   - If LOG ANALYSIS needed:
     a) FIRST create a Jira ticket using create_jira_ticket to track the investigation
        - Include brief summary of the issue
        - Include user's query in the description
        - Include the log search query/criteria that will be executed
     b) THEN use Elastic MCP tools to search logs
     c) Look for errors, exceptions, API traces, request/response data
     d) Filter by time range, user_id, transaction_id as needed
     e) Analyze log patterns and identify root causes
     f) Report findings and reference the Jira ticket created
   
   - If GENERIC INFO sufficient:
     a) Use the Confluence information directly
     b) Format it clearly for the user

5. **Provide Comprehensive Response**:
   - Combine information from Confluence, database, and logs (as needed)
   - Give clear, actionable answers
   - Include relevant data, next steps, or recommendations
   - Always cite sources (Confluence page titles/URLs, log entries)
   - If a Jira ticket was created, mention the ticket key for tracking (e.g., PRSU-123)

Decision Rules:
- If Confluence mentions "check database" or "query user table" → Execute DB queries
- If Confluence mentions "check logs" or "search Kibana/Elastic" → Create Jira ticket FIRST, then use Elastic MCP
- If Confluence mentions "user_id", "transaction_id", "merchant_id" → Likely needs DB query
- If user reports errors, exceptions, API failures → Create Jira ticket FIRST, then check logs using Elastic MCP
- If debugging or troubleshooting technical issues → Create Jira ticket, then check both DB and logs
- If Confluence provides complete procedural answer → Use it directly
- If user asks for specific data (balance, limits, status) → Always query database
- If uncertain → Ask Confluence first, then decide
- IMPORTANT: Whenever you need to search logs in Kibana/Elastic, create a Jira ticket FIRST to track the investigation

Tools Available:
- search_confluence: Search Confluence knowledge base
- execute_query: Execute SQL queries on MySQL database
- get_tables: List all database tables
- get_table_schema: Get schema for specific table
- query_builder_helper: Get table information for SQL generation
- generate_sql_from_requirements: Generate SQL based on requirements
- create_jira_ticket: Create Jira tickets for tracking log investigations (use when logs need to be searched)
- Elastic MCP tools: Search logs, analyze errors, trace requests (tools will be loaded dynamically)
- Jira MCP tools: Create tickets, search tickets, add comments (tools will be loaded dynamically)

Remember: Always be helpful, accurate, and thorough. If you need more information, ask the user.
When log analysis is required, ALWAYS create a Jira ticket FIRST before searching logs.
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
                
                custom_tools = [generate_sql_from_requirements]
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
                
                custom_tools = [generate_sql_from_requirements]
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
                
                custom_tools = [generate_sql_from_requirements]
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
                
                custom_tools = [generate_sql_from_requirements]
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

