#!/usr/bin/env python3
"""
Helper script to index specific Confluence pages from a file or command line.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient
from mcp import stdio_client, StdioServerParameters
from utility import Utility, BLUE_COLOR, GREEN_COLOR, WHITE_COLOR, YELLOW_COLOR, RESET_COLOR

# Configuration
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
BEDROCK_LLM_MODEL = os.getenv("BEDROCK_LLM_MODEL", "apac.anthropic.claude-sonnet-4-20250514-v1:0")
MCP_CONFIG_PATH = "./mcp.json"

utility = Utility()

def read_urls_from_file(filename):
    """Read URLs from a text file (one per line, skip comments)."""
    urls = []
    try:
        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()
                # Skip empty lines and comments
                if line and not line.startswith('#'):
                    urls.append(line)
        return urls
    except FileNotFoundError:
        print(f"{YELLOW_COLOR}File not found: {filename}{RESET_COLOR}")
        return []


def main():
    """Main function to index specific Confluence pages."""
    
    print(f"{BLUE_COLOR}Confluence Specific Pages Indexer{RESET_COLOR}\n")
    
    # Get URLs from file or command line
    urls = []
    
    if len(sys.argv) > 1:
        if sys.argv[1].endswith('.txt'):
            # Read from file
            filename = sys.argv[1]
            print(f"Reading URLs from: {filename}")
            urls = read_urls_from_file(filename)
        else:
            # URLs provided as command line arguments
            urls = sys.argv[1:]
    else:
        # Default: read from index_pages.txt
        if os.path.exists('index_pages.txt'):
            print("Reading URLs from: index_pages.txt")
            urls = read_urls_from_file('index_pages.txt')
        else:
            print(f"{YELLOW_COLOR}Usage:{RESET_COLOR}")
            print("  python index_pages.py URL1 URL2 URL3 ...")
            print("  python index_pages.py urls.txt")
            print("\nOr create an 'index_pages.txt' file with one URL per line")
            return
    
    if not urls:
        print(f"{YELLOW_COLOR}No URLs found to index{RESET_COLOR}")
        return
    
    print(f"{GREEN_COLOR}Found {len(urls)} URLs to index{RESET_COLOR}")
    for i, url in enumerate(urls, 1):
        print(f"  {i}. {url}")
    print()
    
    # Load MCP configuration
    mcp_config = utility.load_config(MCP_CONFIG_PATH)
    
    if not mcp_config:
        print(f"{YELLOW_COLOR}Error: Could not load mcp.json{RESET_COLOR}")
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
        
        # Create the agent
        model = BedrockModel(model_id=BEDROCK_LLM_MODEL)
        agent = Agent(
            system_prompt="You are a helpful assistant that indexes Confluence pages into a vector database.",
            model=model,
            tools=tools
        )
        
        print(f"{GREEN_COLOR}Starting indexing...{RESET_COLOR}\n")
        
        try:
            # Format URLs as a list for the agent
            urls_str = ", ".join([f'"{url}"' for url in urls])
            prompt = f"Index these specific Confluence pages using the index_specific_pages tool with page_urls=[{urls_str}]"
            
            response = agent(prompt)
            print(f"\n{WHITE_COLOR}{response}{RESET_COLOR}\n")
            
            print(f"\n{GREEN_COLOR}✓ Indexing complete!{RESET_COLOR}")
            print(f"\nYou can now query these pages using:")
            print(f"  {BLUE_COLOR}python client.py{RESET_COLOR}")
            
        except Exception as e:
            print(f"\n{YELLOW_COLOR}Error: {e}{RESET_COLOR}")
            utility.log_error(f"Error indexing pages: {e}")


if __name__ == "__main__":
    main()


