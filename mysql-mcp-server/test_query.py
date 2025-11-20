#!/usr/bin/env python3
"""
Test script to run a single query against the MySQL MCP server
Usage: python test_query.py "Your question here"
"""

import sys
import json

from strands import Agent, tool
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient
from mcp import stdio_client, StdioServerParameters
from utility import Utility, GREEN_COLOR, RESET_COLOR, WHITE_COLOR, BLUE_COLOR, YELLOW_COLOR

# Import configuration from client
from client import (
    REASONING_MODEL, 
    SQL_GENERATION_MODEL, 
    RESPONSE_GENERATION_MODEL,
    AWS_REGION,
    MCP_JSON_FILE,
    ORCHESTRATOR_SYSTEM_PROMPT,
    generate_sql_statement,
    generate_response
)

util = Utility()

def test_query(question: str):
    """Run a single test query."""
    print(f"{BLUE_COLOR}╔{'═'*70}╗{RESET_COLOR}")
    print(f"{BLUE_COLOR}║ MySQL MCP Test Query{' '*48}║{RESET_COLOR}")
    print(f"{BLUE_COLOR}╚{'═'*70}╝{RESET_COLOR}\n")
    
    print(f"{WHITE_COLOR}Question: {question}{RESET_COLOR}\n")
    
    # Load MCP configuration
    mcp_json = util.load_mcp_json(MCP_JSON_FILE)
    
    if not mcp_json:
        print(f"{YELLOW_COLOR}Error: Could not load mcp.json configuration file{RESET_COLOR}")
        return
    
    print(f"{GREEN_COLOR}Connecting to MySQL MCP server...{RESET_COLOR}")
    
    try:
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
            
            print(f"{GREEN_COLOR}✓ Connected! Available tools: {len(tools)}{RESET_COLOR}")
            print(f"{GREEN_COLOR}Processing query...{RESET_COLOR}\n")
            
            # Create the main reasoning agent
            reasoning_model = BedrockModel(model_id=REASONING_MODEL)
            mysql_query_agent = Agent(
                system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
                model=reasoning_model,
                tools=tools
            )
            
            # Process the query
            print(f"{BLUE_COLOR}{'─'*72}{RESET_COLOR}")
            response = mysql_query_agent(question)
            content = str(response)
            
            print(f"{BLUE_COLOR}{'─'*72}{RESET_COLOR}")
            print(f'\n{WHITE_COLOR}Answer:{RESET_COLOR}')
            print(f"{GREEN_COLOR}{content}{RESET_COLOR}\n")
            print(f"{BLUE_COLOR}{'═'*72}{RESET_COLOR}")
            
    except KeyboardInterrupt:
        print(f"\n\n{YELLOW_COLOR}Interrupted by user{RESET_COLOR}")
    except Exception as e:
        print(f"\n{YELLOW_COLOR}Error: {str(e)}{RESET_COLOR}")
        import traceback
        traceback.print_exc()


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        # Default test questions if none provided
        test_questions = [
            "How many tables are in the database?",
            "Show me the first 5 tables",
            "What is the structure of the users table?",
        ]
        
        print(f"{YELLOW_COLOR}No question provided. Usage:{RESET_COLOR}")
        print(f"  python test_query.py \"Your question here\"\n")
        print(f"{YELLOW_COLOR}Example test questions:{RESET_COLOR}")
        for i, q in enumerate(test_questions, 1):
            print(f"  {i}. {q}")
        print()
        
        # Use first test question as default
        question = test_questions[0]
        print(f"{BLUE_COLOR}Running default test question:{RESET_COLOR} {question}\n")
    else:
        question = " ".join(sys.argv[1:])
    
    test_query(question)


if __name__ == '__main__':
    main()

