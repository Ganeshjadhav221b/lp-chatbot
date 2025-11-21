#!/usr/bin/env python3
"""
Jira MCP Server
A Model Context Protocol server for creating Jira tickets.
"""

import asyncio
import json
import logging
import os
from typing import Optional

from mcp.server import NotificationOptions, Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    Resource,
    Tool,
    TextContent
)

from jira_client import JiraClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("jira-mcp-server")

# Load environment variables
JIRA_SERVER = os.getenv("JIRA_SERVER", "")
JIRA_EMAIL = os.getenv("JIRA_EMAIL", "")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN", "")
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", "")

# Global instances
jira_client: Optional[JiraClient] = None

# Create MCP server
server = Server("jira-mcp-server")


def initialize_clients():
    """Initialize Jira client."""
    global jira_client
    
    try:
        # Initialize Jira client
        if JIRA_SERVER and JIRA_EMAIL and JIRA_API_TOKEN:
            jira_client = JiraClient(
                server=JIRA_SERVER,
                email=JIRA_EMAIL,
                api_token=JIRA_API_TOKEN
            )
            if jira_client.connect():
                logger.info("Jira client initialized successfully")
            else:
                logger.warning("Failed to connect to Jira")
        else:
            logger.warning("Jira credentials not provided")
        
        return True
        
    except Exception as e:
        logger.error(f"Error initializing Jira client: {e}")
        return False


@server.list_resources()
async def handle_list_resources() -> list[Resource]:
    """List available resources (Jira projects)."""
    resources = []
    
    try:
        # Add Jira projects as resources
        if jira_client and jira_client.jira:
            projects = jira_client.get_projects()
            for project in projects:
                resources.append(
                    Resource(
                        uri=f"jira://project/{project['key']}",
                        name=f"Project: {project['name']}",
                        description=f"Jira project {project['key']}",
                        mimeType="application/json"
                    )
                )
    except Exception as e:
        logger.error(f"Error listing resources: {e}")
    
    return resources


@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="create_jira_ticket",
            description="Create a Jira ticket. Provide a summary (title), description, and optional priority.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_key": {
                        "type": "string",
                        "description": "Jira project key (e.g., 'PRSU')"
                    },
                    "summary": {
                        "type": "string",
                        "description": "Ticket summary/title (max 80 chars)"
                    },
                    "description": {
                        "type": "string",
                        "description": "Detailed ticket description"
                    },
                    "priority": {
                        "type": "string",
                        "description": "Priority: Highest, High, Medium, Low (default: Medium)"
                    },
                    "labels": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of labels to add"
                    }
                },
                "required": ["project_key", "summary", "description"]
            }
        ),
        Tool(
            name="search_jira_tickets",
            description="Search for existing Jira tickets using JQL (Jira Query Language).",
            inputSchema={
                "type": "object",
                "properties": {
                    "jql": {
                        "type": "string",
                        "description": "JQL query string (e.g., 'project = PRSU AND status = Open')"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of results (default: 50)"
                    }
                },
                "required": ["jql"]
            }
        ),
        Tool(
            name="get_jira_ticket",
            description="Get details of a specific Jira ticket by key.",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticket_key": {
                        "type": "string",
                        "description": "Jira ticket key (e.g., 'PRSU-123')"
                    }
                },
                "required": ["ticket_key"]
            }
        ),
        Tool(
            name="add_ticket_comment",
            description="Add a comment to an existing Jira ticket.",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticket_key": {
                        "type": "string",
                        "description": "Jira ticket key"
                    },
                    "comment": {
                        "type": "string",
                        "description": "Comment text"
                    }
                },
                "required": ["ticket_key", "comment"]
            }
        )
    ]


@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool execution requests."""
    
    if name == "create_jira_ticket":
        project_key = arguments.get("project_key", "")
        summary = arguments.get("summary", "")
        description = arguments.get("description", "")
        priority = arguments.get("priority", "Medium")
        labels = arguments.get("labels", [])
        
        if not project_key or not summary or not description:
            return [TextContent(type="text", text=json.dumps({
                "error": "project_key, summary, and description are required"
            }))]
        
        result = jira_client.create_ticket(
            project_key=project_key,
            summary=summary,
            description=description,
            issue_type="Bug",
            priority=priority,
            labels=labels
        )
        
        if result:
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
        else:
            return [TextContent(type="text", text=json.dumps({"error": "Failed to create ticket"}))]
    
    elif name == "search_jira_tickets":
        jql = arguments.get("jql", "")
        max_results = arguments.get("max_results", 50)
        
        if not jql:
            return [TextContent(type="text", text=json.dumps({"error": "jql is required"}))]
        
        result = jira_client.search_tickets(jql, max_results)
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    
    elif name == "get_jira_ticket":
        ticket_key = arguments.get("ticket_key", "")
        
        if not ticket_key:
            return [TextContent(type="text", text=json.dumps({"error": "ticket_key is required"}))]
        
        result = jira_client.get_ticket(ticket_key)
        if result:
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
        else:
            return [TextContent(type="text", text=json.dumps({"error": "Ticket not found"}))]
    
    elif name == "add_ticket_comment":
        ticket_key = arguments.get("ticket_key", "")
        comment = arguments.get("comment", "")
        
        if not ticket_key or not comment:
            return [TextContent(type="text", text=json.dumps({
                "error": "ticket_key and comment are required"
            }))]
        
        success = jira_client.add_comment(ticket_key, comment)
        return [TextContent(type="text", text=json.dumps({"success": success}))]
    
    else:
        return [TextContent(type="text", text=json.dumps({"error": f"Unknown tool: {name}"}))]


async def main():
    """Run the Jira MCP server."""
    # Initialize clients
    if not initialize_clients():
        logger.error("Failed to initialize Jira client")
        return
    
    try:
        async with stdio_server() as (read_stream, write_stream):
            logger.info("Jira MCP Server running on stdio")
            await server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="jira-mcp-server",
                    server_version="1.0.0",
                    capabilities=server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={}
                    )
                )
            )
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
