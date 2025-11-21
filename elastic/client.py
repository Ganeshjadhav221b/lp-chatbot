#!/usr/bin/env python3
"""
Elasticsearch MCP Client with Strands Agents Integration
An intelligent agent system for searching and analyzing logs using natural language.
"""

import sys
import json
import os
from datetime import datetime, timedelta
from typing import Optional

# Strands imports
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
RESET_COLOR = '\033[0m'

# Model Configuration
REASONING_MODEL = "apac.anthropic.claude-sonnet-4-20250514-v1:0"
ANALYSIS_MODEL = "apac.anthropic.claude-3-haiku-20240307-v1:0"

AWS_REGION = "ap-south-1"
MCP_JSON_FILE = './mcp.json'


def load_mcp_config(file_path: str) -> Optional[dict]:
    """Load MCP configuration from JSON file."""
    try:
        with open(file_path, 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"{RED_COLOR}Error: Configuration file not found: {file_path}{RESET_COLOR}")
        return None
    except json.JSONDecodeError as e:
        print(f"{RED_COLOR}Error: Invalid JSON in configuration file: {e}{RESET_COLOR}")
        return None


@tool
def format_log_analysis(logs_data: str, query_context: str) -> str:
    """
    Format and analyze log search results into human-readable insights.
    
    Args:
        logs_data (str): JSON string containing log search results
        query_context (str): Context of what was searched for
        
    Returns:
        str: Formatted analysis of the logs
    """
    system_prompt = """You are a log analysis expert. Analyze log data and provide clear, actionable insights.

Focus on:
- Key patterns and anomalies
- Error analysis and root causes
- Timeline of events
- Performance metrics
- Actionable recommendations

Format your response clearly with sections and bullet points."""
    
    prompt = f"""Analyze these logs:

Context: {query_context}

Log Data: {logs_data}

Provide a clear analysis with insights."""
    
    analysis_model = BedrockModel(model_id=ANALYSIS_MODEL)
    analyst_agent = Agent(
        system_prompt=system_prompt,
        model=analysis_model,
        tools=[]
    )
    
    response = analyst_agent(prompt)
    return str(response)


@tool
def format_trace_analysis(trace_data: str, trace_id: str) -> str:
    """
    Analyze a complete trace and provide detailed insights.
    
    Args:
        trace_data (str): JSON string containing all logs for a trace
        trace_id (str): The trace ID being analyzed
        
    Returns:
        str: Detailed trace analysis
    """
    system_prompt = """You are a distributed tracing expert. Analyze trace data to understand transaction flows.

Focus on:
- Complete request flow and timeline
- Service interactions and dependencies
- Performance bottlenecks
- Error propagation
- Duration analysis for each span
- Identify the root cause of any issues

Present findings clearly with timeline and recommendations."""
    
    prompt = f"""Analyze this distributed trace:

Trace ID: {trace_id}

Trace Data: {trace_data}

Provide a detailed analysis of the complete transaction flow."""
    
    analysis_model = BedrockModel(model_id=ANALYSIS_MODEL)
    analyst_agent = Agent(
        system_prompt=system_prompt,
        model=analysis_model,
        tools=[]
    )
    
    response = analyst_agent(prompt)
    return str(response)


def interactive_log_search():
    """Interactive mode for searching logs by identifier (mobile or TXN ID) and time (IST)."""
    print(f"\n{BLUE_COLOR}{'='*60}")
    print("🔍 Search User Journey by Identifier")
    print(f"{'='*60}{RESET_COLOR}\n")
    
    print(f"{GREEN_COLOR}Enter search parameters:{RESET_COLOR}\n")
    
    # Get identifier (mobile or TXN ID)
    identifier = input(f"{WHITE_COLOR}1. Identifier (Mobile: 7001234567 or TXN ID: TXN12345678): {RESET_COLOR}").strip()
    if not identifier:
        print(f"{RED_COLOR}Identifier is required!{RESET_COLOR}")
        return None
    
    # Add +91 prefix if it's a mobile number (not TXN ID and doesn't have +)
    if not identifier.startswith("TXN") and not identifier.startswith("+"):
        identifier = f"+91{identifier}"
    
    print(f"\n{YELLOW_COLOR}Enter time in IST (Indian Standard Time){RESET_COLOR}")
    print(f"{YELLOW_COLOR}Format: YYYY-MM-DDTHH:MM:SS (e.g., 2025-11-21T15:30:00){RESET_COLOR}")
    print(f"{YELLOW_COLOR}System will search ±10 minutes around this time{RESET_COLOR}\n")
    
    ist_time_input = input(f"{WHITE_COLOR}2. Time (IST): {RESET_COLOR}").strip()
    if not ist_time_input:
        print(f"{RED_COLOR}Time is required in ISO format!{RESET_COLOR}")
        return None
    
    # Validate and convert IST to UTC
    try:
        from datetime import datetime, timedelta
        # Parse IST time
        ist_dt = datetime.fromisoformat(ist_time_input.replace('Z', '+00:00'))
        # Convert IST to UTC (IST is UTC+5:30)
        utc_dt = ist_dt - timedelta(hours=5, minutes=30)
        center_time_utc = utc_dt.strftime("%Y-%m-%dT%H:%M:%S")
        
        print(f"\n{GREEN_COLOR}✓ Time converted:{RESET_COLOR}")
        print(f"  IST: {ist_time_input}")
        print(f"  UTC: {center_time_utc}")
        
    except ValueError:
        print(f"{RED_COLOR}Invalid ISO format! Use YYYY-MM-DDTHH:MM:SS{RESET_COLOR}")
        return None
    
    return {
        "identifier": identifier,
        "center_time": center_time_utc,
        "ist_time": ist_time_input
    }


def main():
    """Main function to run the Elasticsearch MCP client."""
    print(f"{BLUE_COLOR}{'='*60}")
    print("Elasticsearch Log Analysis - User Journey Search")
    print(f"{'='*60}{RESET_COLOR}\n")
    
    # Load MCP configuration
    mcp_config = load_mcp_config(MCP_JSON_FILE)
    
    if not mcp_config:
        print(f"{YELLOW_COLOR}Error: Could not load mcp.json configuration file{RESET_COLOR}")
        return
    
    print(f"{GREEN_COLOR}Connecting to Elasticsearch MCP server...{RESET_COLOR}")
    
    # Create MCP client
    stdio_mcp_client = MCPClient(lambda: stdio_client(
        StdioServerParameters(
            command=mcp_config['command'],
            args=mcp_config['args'],
            env=mcp_config.get('env', {})
        )
    ))
    try:
        with stdio_mcp_client:
            # Get tools from MCP server and add our custom tools
            tools = [format_log_analysis, format_trace_analysis]
            tools += stdio_mcp_client.list_tools_sync()
            
            print(f"{GREEN_COLOR}✓ Connected! Available tools: {len(tools)}{RESET_COLOR}\n")
            
            # Create the main reasoning agent
            reasoning_model = BedrockModel(model_id=REASONING_MODEL)
            log_search_agent = Agent(
                system_prompt="""You are LogAnalyzer, an AI expert in analyzing production errors.

CURRENT DATE: November 21, 2025

WORKFLOW:
1. Use search_logs with identifier and center_time (UTC) - searches ±10 minutes
2. From initial log, extract trace_id
3. Use get_trace with trace_id to get complete journey
4. Find errors in the trace

OUTPUT FORMAT (STRICT):
1. Error Cause: [One line describing the main error]
2. Fault Type: [USER_FAULT or SYSTEM_FAULT]
   - USER_FAULT: Balance insufficient, rate limit hit, invalid input, expired card, etc.
   - SYSTEM_FAULT: Service unavailable, null pointer, timeout, 500 errors, DB connection failed, etc.

RULES:
- If no error found, state "No errors"
- Be concise - max 2 lines total
- No additional explanations or summaries
- Strictly follow the format above""",
                model=reasoning_model,
                tools=tools
            )
            
            # Main loop - keep running until interrupted
            while True:
                search_params = interactive_log_search()
                
                if search_params:
                    print(f"\n{YELLOW_COLOR}🔍 Search Parameters:{RESET_COLOR}")
                    print(f"  Identifier: {search_params['identifier']}")
                    print(f"  Time (IST): {search_params['ist_time']}")
                    print(f"  Time (UTC): {search_params['center_time']} (±10 min)")
                    
                    print(f"\n{GREEN_COLOR}🔍 Analyzing errors...{RESET_COLOR}\n")
                    
                    query = f"""Analyze errors for:
- Identifier: {search_params['identifier']}
- Center Time (UTC): {search_params['center_time']}

Find initial log, get trace_id, retrieve complete trace, and identify any errors."""
                    
                    response = log_search_agent(query)
                    print(f"\n{WHITE_COLOR}Error Analysis:{RESET_COLOR}")
                    print(f"{response}\n")
                else:
                    print(f"{RED_COLOR}Invalid search parameters. Please try again.{RESET_COLOR}\n")

    except KeyboardInterrupt:
        print(f"\n\n{BLUE_COLOR}Interrupted. Exiting...{RESET_COLOR}")
    except Exception as e:
        print(f"\n{RED_COLOR}Error: {str(e)}{RESET_COLOR}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

