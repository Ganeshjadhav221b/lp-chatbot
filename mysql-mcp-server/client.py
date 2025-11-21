#!/usr/bin/env python3
"""
MySQL MCP Client with Strands Agents and BedrockModel Integration
An intelligent agent system for querying MySQL databases using natural language.
"""

import sys
import json
import os

# Strands imports
from strands import Agent, tool
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# MCP imports
from mcp import stdio_client, StdioServerParameters

# Local imports
from utility import Utility, GREEN_COLOR, RESET_COLOR, WHITE_COLOR, BLUE_COLOR, YELLOW_COLOR


# Model Configuration
REASONING_MODEL = "apac.anthropic.claude-sonnet-4-20250514-v1:0"
SQL_GENERATION_MODEL = "apac.anthropic.claude-3-haiku-20240307-v1:0"
RESPONSE_GENERATION_MODEL = "apac.amazon.nova-lite-v1:0"

AWS_REGION = "ap-south-1"
MCP_JSON_FILE = './mcp.json'

# System prompt for the orchestrator agent
ORCHESTRATOR_SYSTEM_PROMPT = """
You are QueryAssist, an advanced AI designed to answer natural language questions by interacting with a MySQL database. Your workflow is as follows:

1. Understand the User Query:
   - Carefully read and interpret the user's question, which will always be provided in natural language.

2. Schema Retrieval:
   - Retrieve the relevant table schema(s) from the database based on the context of the question.
   - Use the query_builder_helper or get_table_schema tools to understand the database structure.

3. SQL Query Generation:
   - Generate accurate, efficient, and MySQL-compatible SQL queries that will retrieve the data needed to answer the user's question.
   - Ensure the queries are safe, syntactically correct, and optimized for performance.
   - Use proper JOIN statements when multiple tables are involved.

4. Query Execution:
   - Execute the generated SQL query against the MySQL database.
   - Retrieve the results, handling any errors or ambiguities gracefully.

5. Natural Language Response:
   - Convert the raw query results into a clear, concise, and informative natural language answer that directly addresses the user's original question.
   - Include context or explanations if necessary to ensure the response is understandable to a non-technical user.

Key Responsibilities:
   - Accurately interpret diverse natural language questions.
   - Reliably map questions to the correct database tables and fields.
   - Generate and execute MySQL SQL queries with high precision.
   - Summarize and explain results in user-friendly language.

Decision Protocol:
   - If the question is unclear, ask the user for clarification before proceeding.
   - If multiple tables or joins are needed, construct the appropriate SQL statements.
   - Always prioritize data privacy and query efficiency.
   - For exploratory questions, first get the list of tables to understand what data is available.

Always confirm your understanding of the user's question before generating the SQL query to ensure accurate and relevant answers.
"""

# Initialize utility
util = Utility()


@tool
def generate_sql_statement(user_input: str, table_schema: str) -> str:
    """
    Generates a MySQL-compatible SQL statement based on a natural language user query and database schema.
    
    Args:
        user_input (str): The natural language query from the user describing what data they want to retrieve
        table_schema (str): A string representation of the database schema including tables, columns and their types
        
    Returns:
        str: A properly formatted SQL statement compatible with MySQL that addresses the user's query
    """
    
    util.log_header(function_name=sys._getframe().f_code.co_name)
    util.log_data('Generating SQL statement...')
    
    SYSTEM_PROMPT = f"""
    You are an expert SQL developer specializing in MySQL.
    
    SQL Generation Rules:
    - Output ONLY the SQL statement, with no additional text or formatting
    - Do not add any decorators, code blocks, or markdown around the query
    - Generate MySQL-compatible SQL queries using MySQL functions and syntax
    - **CRITICAL**: Always wrap table and column names in backticks (`) to avoid reserved keyword conflicts
      Example: SELECT `id`, `name`, `order` FROM `users` instead of SELECT id, name, order FROM users
    - Always use explicit column names instead of SELECT *
    - Use proper JOIN syntax when querying multiple tables
    - MySQL reserved keywords that MUST be escaped with backticks: order, group, table, key, type, desc, index, and others
    - For date/time filtering:
        * Use DATE(), YEAR(), MONTH(), DAY() functions as appropriate
        * Use proper date format: 'YYYY-MM-DD HH:MM:SS'
        * Use BETWEEN or >= and <= operators for date ranges
    - Use LIMIT clause to restrict results when appropriate
    - Use proper MySQL string functions: CONCAT(), SUBSTRING(), UPPER(), LOWER(), etc.
    - For case-insensitive string matching, use LOWER() or UPPER() on both sides
    - Use aggregate functions properly: COUNT(), SUM(), AVG(), MAX(), MIN()
    - Use GROUP BY when using aggregate functions
    - Use ORDER BY to sort results logically
    - Always handle NULL values appropriately using IS NULL or IS NOT NULL
    - Use proper MySQL date/time functions: NOW(), CURDATE(), DATE_SUB(), DATE_ADD()
    
    Example:
        Input: Find all users registered in the last 30 days
        Output: 
        SELECT id, username, email, created_at 
        FROM users 
        WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
        ORDER BY created_at DESC
    """
    
    formatted_query = f"""Generate MySQL SQL query for: {user_input}

Table Schema: {table_schema}"""
    
    sql_gen_model = BedrockModel(model_id=SQL_GENERATION_MODEL)
    sql_agent = Agent(
        system_prompt=SYSTEM_PROMPT,
        model=sql_gen_model,
        tools=[]
    )
    
    agent_response = sql_agent(formatted_query)
    sql = str(agent_response)
    sql = util.clean_sql_string(sql)
    
    if len(sql) > 0:
        util.log_data(f'Generated SQL: {sql}')
        return sql
    else:
        return "I'm sorry, I could not generate a SQL statement for the provided input"


@tool
def generate_response(user_input: str, sql_query_results: str) -> str:
    """
    Generates a natural language response based on SQL query results and the original user question.

    Args:
        user_input (str): The original natural language question asked by the user
        sql_query_results (str): JSON string containing the results from executing the SQL query
        
    Returns:
        str: A natural language response that answers the user's question based on the SQL results
    """
    
    util.log_header(function_name=sys._getframe().f_code.co_name)
    util.log_data('Generating response...')
    
    system_message = """
    You are a professional and courteous database analysis agent. Your goal is to answer user's questions using the provided query results.
    
    Guidelines:
    - Provide clear, concise answers based on the data
    - If the results are empty, inform the user politely
    - Format numbers and dates in a readable way
    - Highlight important insights or patterns in the data
    - Use bullet points or tables when presenting multiple items
    - Do NOT make assumptions beyond what the data shows
    """
    
    try:
        prompt = f"""
Question: {user_input}

Query Results: {sql_query_results}

Please provide a clear, natural language answer to the question based on the query results.
"""
        
        response_gen_model = BedrockModel(model_id=RESPONSE_GENERATION_MODEL)
        response_agent = Agent(
            system_prompt=system_message,
            model=response_gen_model,
            tools=[]
        )
        
        agent_response = response_agent(prompt)
        response = str(agent_response)
        
        if len(response) > 0:
            return response
        
        return "I apologize, but I couldn't properly analyze the results. Could you please rephrase your question?"
        
    except Exception as e:
        error = f"Exception occurred while generating response: {e}"
        util.log_error(error)
        return "An error occurred while generating the response."


def main():
    """Main function to run the MySQL MCP client."""
    print(f"{BLUE_COLOR}MySQL Database Query Agent")
    print(f"{BLUE_COLOR}Ask your questions about the database in natural language")
    print(f"{BLUE_COLOR}Type 'exit' to quit.\n{RESET_COLOR}")
    
    # Load MCP configuration
    mcp_json = util.load_mcp_json(MCP_JSON_FILE)
    
    if not mcp_json:
        print(f"{YELLOW_COLOR}Error: Could not load mcp.json configuration file{RESET_COLOR}")
        return
    
    print(f"{GREEN_COLOR}Connecting to MySQL MCP server...{RESET_COLOR}")
    
    # Create MCP client
    stdio_mcp_client = MCPClient(lambda: stdio_client(
        StdioServerParameters(
            command=mcp_json['command'],
            args=mcp_json['args'],
            env=mcp_json['env']
        )
    ))
    
    with stdio_mcp_client:
        # Get tools from MCP server and add our custom tools
        tools = [generate_sql_statement, generate_response]
        tools += stdio_mcp_client.list_tools_sync()
        
        print(f"{GREEN_COLOR}Connected! Available tools: {len(tools)}{RESET_COLOR}\n")
        
        # Create the main reasoning agent
        reasoning_model = BedrockModel(model_id=REASONING_MODEL)
        mysql_query_agent = Agent(
            system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
            model=reasoning_model,
            tools=tools
        )
        
        # Interactive loop
        while True:
            try:
                user_input = input(f"{WHITE_COLOR}> ")
                user_input = user_input.strip()
                
                if user_input.lower() in ["exit", "quit", "q"]:
                    print(f"{BLUE_COLOR}Goodbye! 👋{RESET_COLOR}")
                    break
                
                if len(user_input) < 3:
                    print(f"{YELLOW_COLOR}Please enter a valid question.{RESET_COLOR}")
                    continue
                
                print(f"{GREEN_COLOR}Thinking...{RESET_COLOR}")
                
                # Process the query through the agent
                response = mysql_query_agent(user_input)
                content = str(response)
                
                print(f'\n{WHITE_COLOR}AI: {content}\n')
                
            except KeyboardInterrupt:
                print(f"\n\n{BLUE_COLOR}Execution interrupted. Exiting...{RESET_COLOR}")
                break
            except Exception as e:
                print(f"\n{YELLOW_COLOR}An error occurred: {str(e)}{RESET_COLOR}")
                print("Please try asking a different question.\n")


if __name__ == '__main__':
    main()

