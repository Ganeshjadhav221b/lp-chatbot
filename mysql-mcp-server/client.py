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


# Import prompts configuration from chatbot (if available) or use defaults
try:
    sys.path.insert(0, '/Users/vaibhav.manjule/Documents/heckathon/chatbot')
    from prompts_config import (
        ORCHESTRATOR_SYSTEM_PROMPT,
        SQL_GENERATION_PROMPT,
        RESPONSE_GENERATION_PROMPT,
        MODEL_CONFIG
    )
    REASONING_MODEL = MODEL_CONFIG["reasoning_model"]
    SQL_GENERATION_MODEL = MODEL_CONFIG["sql_generation_model"]
    RESPONSE_GENERATION_MODEL = MODEL_CONFIG["response_generation_model"]
except ImportError:
    # Fallback to hardcoded values if prompts_config is not available
    REASONING_MODEL = "apac.anthropic.claude-sonnet-4-20250514-v1:0"
    SQL_GENERATION_MODEL = "apac.anthropic.claude-3-haiku-20240307-v1:0"
    RESPONSE_GENERATION_MODEL = "apac.amazon.nova-lite-v1:0"
    
    ORCHESTRATOR_SYSTEM_PROMPT = """
You are QueryAssist, an advanced AI designed to answer natural language questions by interacting with a MySQL database.
"""
    
    SQL_GENERATION_PROMPT = """You are an expert SQL developer specializing in MySQL."""
    RESPONSE_GENERATION_PROMPT = """You are a professional database analysis agent."""

AWS_REGION = "ap-south-1"
MCP_JSON_FILE = './mcp.json'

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
    
    formatted_query = f"""Generate MySQL SQL query for: {user_input}

Table Schema: {table_schema}"""
    
    sql_gen_model = BedrockModel(model_id=SQL_GENERATION_MODEL)
    sql_agent = Agent(
        system_prompt=SQL_GENERATION_PROMPT,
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
    
    try:
        prompt = f"""
Question: {user_input}

Query Results: {sql_query_results}

Please provide a clear, natural language answer to the question based on the query results.
"""
        
        response_gen_model = BedrockModel(model_id=RESPONSE_GENERATION_MODEL)
        response_agent = Agent(
            system_prompt=RESPONSE_GENERATION_PROMPT,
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

