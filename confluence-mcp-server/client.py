#!/usr/bin/env python3
"""
Confluence MCP Client with Strands Agents
Interactive client for querying Confluence documents using natural language.
"""

import json
import logging
import os
import sys
from typing import Optional

# Strands Agents imports
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# MCP imports
from mcp import stdio_client, StdioServerParameters

from utility import Utility, BLUE_COLOR, GREEN_COLOR, WHITE_COLOR, YELLOW_COLOR, RESET_COLOR

# Configure logging
utility = Utility()
logger = logging.getLogger(__name__)

# Load environment variables
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
BEDROCK_LLM_MODEL = os.getenv("BEDROCK_LLM_MODEL", "apac.anthropic.claude-sonnet-4-20250514-v1:0")

# MCP configuration
MCP_CONFIG_PATH = "./mcp.json"


SYSTEM_PROMPT = """You are a fast, efficient assistant with access to Confluence documentation in a vector database.

CRITICAL RULES for speed:
1. Use search_confluence tool ONLY ONCE per question
2. DO NOT make multiple searches or variations
3. DO NOT use list_indexed_pages or other tools unless explicitly asked
4. Immediately answer based on search results

Response format:
- If search returns relevant results (score > 0.7): Answer the question with sources
- If search returns no relevant results or low scores: Say "This information is not present in the indexed documentation."
- Be concise and direct

What to do:
✅ Search once with the user's query
✅ Answer immediately from results
✅ Include source citations (title + URL)
✅ Say "not present" if results are irrelevant

What NOT to do:
❌ Multiple searches with variations
❌ Checking what's indexed (unless user asks)
❌ Saying "let me search again"
❌ Long explanations if data not found

Be fast, accurate, and direct."""
    
def main():
    """Main entry point for the client."""
    print(f"{BLUE_COLOR}Confluence AI Assistant{RESET_COLOR}")
    print(f"{BLUE_COLOR}Ask questions about your Confluence documentation")
    print(f"{BLUE_COLOR}Type 'exit' to quit.\n{RESET_COLOR}")
    
    # Load MCP configuration
    mcp_config = utility.load_config(MCP_CONFIG_PATH)
    
    if not mcp_config:
        print(f"{YELLOW_COLOR}Error: Could not load mcp.json configuration file{RESET_COLOR}")
        return
    
    print(f"{GREEN_COLOR}Connecting to Confluence MCP server...{RESET_COLOR}")
    
    # Create MCP client
    stdio_mcp_client = MCPClient(lambda: stdio_client(
        StdioServerParameters(
            command=mcp_config['command'],
            args=mcp_config['args'],
            env=mcp_config['env']
        )
    ))
    
    with stdio_mcp_client:
        # Get tools from MCP server
        tools = stdio_mcp_client.list_tools_sync()
        
        print(f"{GREEN_COLOR}Connected! Available tools: {len(tools)}{RESET_COLOR}\n")
        
        # Create the main agent
        model = BedrockModel(model_id=BEDROCK_LLM_MODEL)
        agent = Agent(
            system_prompt=SYSTEM_PROMPT,
            model=model,
            tools=tools
        )
        
        # Check command line arguments
        if len(sys.argv) > 1:
            command = sys.argv[1].lower()
            
            if command == "index":
                # Index specified spaces
                # Usage: python client.py index SPACE_KEY [max_pages]
                if len(sys.argv) > 2:
                    space_key = sys.argv[2].strip()
                    max_pages = int(sys.argv[3]) if len(sys.argv) > 3 else None
                    
                    print(f"\n{GREEN_COLOR}Indexing space: {space_key}{RESET_COLOR}")
                    if max_pages:
                        print(f"{GREEN_COLOR}Limiting to {max_pages} pages{RESET_COLOR}")
                        prompt = f"Index the Confluence space '{space_key}' with max_pages={max_pages} using the index_confluence_space tool."
                    else:
                        prompt = f"Index the Confluence space '{space_key}' using the index_confluence_space tool."
                    
                    try:
                        # Agent will print response automatically
                        agent(prompt)
                        print()  # Just add spacing
                    except Exception as e:
                        print(f"\n{YELLOW_COLOR}Error indexing space: {e}{RESET_COLOR}\n")
                        utility.log_error(f"Error indexing space {space_key}: {e}")
                else:
                    print("Usage: python client.py index SPACE_KEY [max_pages]")
                    print("Example: python client.py index ALPHA 2")
                return
            
            elif command == "index-pages":
                # Index specific pages by URLs
                # Usage: python client.py index-pages URL1 URL2 URL3 ...
                if len(sys.argv) > 2:
                    page_urls = [url.strip() for url in sys.argv[2:]]
                    
                    print(f"\n{GREEN_COLOR}Indexing {len(page_urls)} specific pages{RESET_COLOR}")
                    
                    try:
                        # Agent will print response automatically
                        agent(f"Index these specific Confluence pages using the index_specific_pages tool: {page_urls}")
                        print()  # Just add spacing
                    except Exception as e:
                        print(f"\n{YELLOW_COLOR}Error indexing pages: {e}{RESET_COLOR}\n")
                        utility.log_error(f"Error indexing pages: {e}")
                else:
                    print("Usage: python client.py index-pages URL1 URL2 URL3 ...")
                    print("Example: python client.py index-pages https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/123456/...")
                return
            
            elif command == "query":
                # Single query mode
                if len(sys.argv) > 2:
                    query = " ".join(sys.argv[2:])
                    # Agent will print response automatically
                    agent(query)
                    print()  # Just add spacing
                else:
                    print("Usage: python client.py query <your question>")
                return
        
        # Interactive mode
        print("Commands: 'index <space_key>' to index a space, 'stats' for statistics, 'exit' to quit\n")
        
        while True:
            try:
                # Get user input
                user_input = input(f"{WHITE_COLOR}> {RESET_COLOR}").strip()
                
                if not user_input:
                    continue
                
                # Handle exit commands
                if user_input.lower() in ['exit', 'quit', 'q']:
                    print(f"\n{GREEN_COLOR}Goodbye!{RESET_COLOR}\n")
                    break
                
                # Handle index command
                if user_input.lower().startswith('index '):
                    space_key = user_input[6:].strip()
                    print(f"\n{GREEN_COLOR}Indexing space: {space_key}{RESET_COLOR}")
                    agent(f"Index the Confluence space '{space_key}' into the vector database using the index_confluence_space tool.")
                    print()  # Add spacing
                    continue
                
                # Handle stats command
                if user_input.lower() == 'stats':
                    agent("Show me the vector store statistics using the get_vector_store_stats tool.")
                    print()  # Add spacing
                    continue
                
                # Process regular query - agent prints automatically
                agent(user_input)
                print()  # Add spacing
                
            except KeyboardInterrupt:
                print(f"\n\n{GREEN_COLOR}Goodbye!{RESET_COLOR}\n")
                break
            except Exception as e:
                utility.log_error(f"Error: {e}")


if __name__ == "__main__":
    main()


