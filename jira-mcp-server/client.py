#!/usr/bin/env python3
"""
Jira Ticket Creator
Simple tool to create Jira tickets from descriptions.
"""

import json
import sys
import os

# Strands imports
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# MCP imports
from mcp import stdio_client, StdioServerParameters

# Terminal colors
BLUE_COLOR = "\033[94m"
GREEN_COLOR = "\033[92m"
YELLOW_COLOR = "\033[93m"
RED_COLOR = "\033[91m"
WHITE_COLOR = "\033[97m"
RESET_COLOR = "\033[0m"


def load_mcp_config():
    """Load configuration from mcp.json."""
    config_file = "mcp.json"
    if not os.path.exists(config_file):
        print(f"{RED_COLOR}Error: {config_file} not found{RESET_COLOR}")
        return None
    
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
            return config.get('env', {})
    except Exception as e:
        print(f"{RED_COLOR}Error loading {config_file}: {e}{RESET_COLOR}")
        return None


def load_jira_config():
    """Load Jira field configuration."""
    config_file = "jira_config.json"
    if not os.path.exists(config_file):
        print(f"{YELLOW_COLOR}Warning: {config_file} not found, using defaults{RESET_COLOR}")
        return {"project_key": "PRSU"}
    
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"{YELLOW_COLOR}Error loading {config_file}: {e}{RESET_COLOR}")
        return {"project_key": "PRSU"}


def main():
    """Main entry point for the Jira ticket creator."""
    
    print(f"{BLUE_COLOR}{'='*60}")
    print("Jira Ticket Creator")
    print(f"{'='*60}{RESET_COLOR}\n")
    
    # Load configuration
    env_vars = load_mcp_config()
    if not env_vars:
        sys.exit(1)
    
    jira_config = load_jira_config()
    project_key = jira_config.get('project_key', 'PRSU')
    
    # Validate required configuration
    required_vars = ['JIRA_SERVER', 'JIRA_EMAIL', 'JIRA_API_TOKEN']
    missing_vars = [var for var in required_vars if not env_vars.get(var)]
    
    if missing_vars:
        print(f"{RED_COLOR}Error: Missing required configuration:{RESET_COLOR}")
        for var in missing_vars:
            print(f"  - {var}")
        sys.exit(1)
    
    print(f"{GREEN_COLOR}✅ Configuration loaded{RESET_COLOR}")
    print(f"  Jira: {env_vars['JIRA_SERVER']}")
    print(f"  Project: {project_key}\n")
    
    # Configure AWS Bedrock models
    reasoning_model = "apac.anthropic.claude-sonnet-4-20250514-v1:0"
    
    # Create MCP client
    stdio_mcp_client = MCPClient(lambda: stdio_client(
        StdioServerParameters(
            command="python3",
            args=["server.py"],
            env=env_vars
        )
    ))
    
    try:
        with stdio_mcp_client:
            # Get available tools
            tools = stdio_mcp_client.list_tools_sync()
            
            print(f"{GREEN_COLOR}✅ Connected to Jira MCP Server{RESET_COLOR}\n")
            
            # Create Bedrock model
            model = BedrockModel(
                model_id=reasoning_model
            )
            
            # Create AI agent for Jira ticket creation
            jira_agent = Agent(
                system_prompt=f"""You are a Jira ticket creation assistant.

PROJECT: {project_key}

YOUR TASK:
1. Take the user's description
2. Generate a clear, concise summary/title (max 80 chars)
3. Use the user's description as the ticket description
4. Determine appropriate priority (P0-Critical, P1-High, P2-Medium, P3-Low)
5. Create the Jira ticket

PRIORITY GUIDELINES:
- P0-Critical: System down, data loss, security breach
- P1-High: Major feature broken, significant user impact
- P2-Medium: Feature partially working, moderate impact
- P3-Low: Minor issue, cosmetic, enhancement

WORKFLOW:
1. Analyze the description
2. Create a clear summary (concise title)
3. Set priority based on severity
4. Create Jira ticket with summary and description
5. Report the ticket key and URL""",
                model=model,
                tools=tools
            )
            
            # Main interaction loop
            while True:
                print(f"\n{BLUE_COLOR}{'='*60}{RESET_COLOR}")
                print(f"{GREEN_COLOR}Create Jira Ticket{RESET_COLOR}")
                print(f"{BLUE_COLOR}{'='*60}{RESET_COLOR}\n")
                
                user_input = input(f"{WHITE_COLOR}Ticket Description (or 'exit' to quit): {RESET_COLOR}").strip()
                
                if not user_input or user_input.lower() == 'exit':
                    print(f"\n{BLUE_COLOR}Goodbye!{RESET_COLOR}")
                    break
                
                print(f"\n{GREEN_COLOR}Creating ticket...{RESET_COLOR}\n")
                
                # Create the query for the agent
                query = f"""Create a Jira ticket in project {project_key} with:

Description: {user_input}

Steps:
1. Generate an appropriate summary/title
2. Set priority based on severity
3. Create the ticket
4. Return the ticket key and URL"""
                
                try:
                    response = jira_agent(query)
                    print(f"\n{GREEN_COLOR}✅ Done:{RESET_COLOR}\n")
                    print(f"{response}\n")
                except Exception as e:
                    print(f"\n{RED_COLOR}❌ Error: {e}{RESET_COLOR}")
    
    except KeyboardInterrupt:
        print(f"\n\n{BLUE_COLOR}Exiting...{RESET_COLOR}")
    except Exception as e:
        print(f"\n{RED_COLOR}Error: {e}{RESET_COLOR}")


if __name__ == "__main__":
    main()
