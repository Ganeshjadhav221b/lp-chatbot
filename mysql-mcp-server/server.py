#!/usr/bin/env python3
"""
MySQL MCP Server
A Model Context Protocol server for MySQL database operations.
"""

import asyncio
import json
import logging
from typing import Any, Optional
import mysql.connector
from mysql.connector import Error
from contextlib import asynccontextmanager

from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Resource,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    LoggingLevel
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mysql-mcp-server")


class MySQLDatabase:
    """MySQL database connection handler."""
    
    def __init__(self, host: str, port: int, user: str, password: str, database: str):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
    
    def connect(self):
        """Establish connection to MySQL database."""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database
            )
            if self.connection.is_connected():
                logger.info(f"Connected to MySQL database: {self.database}")
                return True
        except Error as e:
            logger.error(f"Error connecting to MySQL: {e}")
            return False
    
    def disconnect(self):
        """Close database connection."""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("MySQL connection closed")
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> dict:
        """
        Execute a SQL query and return results.
        
        Args:
            query: SQL query to execute
            params: Optional parameters for parameterized queries
            
        Returns:
            Dictionary with results or error information
        """
        try:
            if not self.connection or not self.connection.is_connected():
                self.connect()
            
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            
            # Check if it's a SELECT query
            if query.strip().upper().startswith('SELECT') or query.strip().upper().startswith('SHOW') or query.strip().upper().startswith('DESCRIBE'):
                results = cursor.fetchall()
                cursor.close()
                return {
                    "success": True,
                    "data": results,
                    "row_count": len(results)
                }
            else:
                # For INSERT, UPDATE, DELETE, etc.
                self.connection.commit()
                affected_rows = cursor.rowcount
                cursor.close()
                return {
                    "success": True,
                    "affected_rows": affected_rows,
                    "message": f"Query executed successfully. {affected_rows} row(s) affected."
                }
        except Error as e:
            logger.error(f"Error executing query: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_tables(self) -> list:
        """Get list of all tables in the database."""
        result = self.execute_query("SHOW TABLES")
        if result["success"]:
            return [list(row.values())[0] for row in result["data"]]
        return []
    
    def get_table_schema(self, table_name: str) -> dict:
        """Get schema information for a specific table."""
        result = self.execute_query(f"DESCRIBE {table_name}")
        return result


# Initialize MySQL connection from environment variables
import os

MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "YOUR_MYSQL_PASSWORD_HERE")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "lazypaydb")

# Create database instance
db = MySQLDatabase(MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE)

# Create MCP server
server = Server("mysql-mcp-server")


@server.list_resources()
async def handle_list_resources() -> list[Resource]:
    """List available database resources."""
    tables = db.get_tables()
    resources = []
    
    for table in tables:
        resources.append(
            Resource(
                uri=f"mysql:///{MYSQL_DATABASE}/{table}",
                name=f"Table: {table}",
                description=f"MySQL table '{table}' in database '{MYSQL_DATABASE}'",
                mimeType="application/json"
            )
        )
    
    return resources


@server.read_resource()
async def handle_read_resource(uri: str) -> str:
    """Read a specific resource (table schema)."""
    # Parse URI: mysql:///database/table
    parts = uri.replace("mysql:///", "").split("/")
    if len(parts) < 2:
        raise ValueError("Invalid URI format")
    
    table_name = parts[1]
    schema = db.get_table_schema(table_name)
    
    return json.dumps(schema, indent=2)


@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="execute_query",
            description="Execute a SQL query on the MySQL database. Use for SELECT, INSERT, UPDATE, DELETE, and other SQL operations.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The SQL query to execute"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="get_tables",
            description="Get a list of all tables in the current database.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_table_schema",
            description="Get the schema (structure) of a specific table including column names, types, and constraints.",
            inputSchema={
                "type": "object",
                "properties": {
                    "table_name": {
                        "type": "string",
                        "description": "Name of the table to describe"
                    }
                },
                "required": ["table_name"]
            }
        ),
        Tool(
            name="query_builder_helper",
            description="Get information to help build SQL queries. Returns tables and their schemas.",
            inputSchema={
                "type": "object",
                "properties": {
                    "table_name": {
                        "type": "string",
                        "description": "Optional: specific table name to get schema for. If not provided, lists all tables."
                    }
                }
            }
        )
    ]


@server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None) -> list[TextContent | ImageContent | EmbeddedResource]:
    """Handle tool execution requests."""
    
    if name == "execute_query":
        query = arguments.get("query", "")
        if not query:
            return [TextContent(type="text", text=json.dumps({"error": "Query is required"}))]
        
        result = db.execute_query(query)
        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]
    
    elif name == "get_tables":
        tables = db.get_tables()
        result = {
            "success": True,
            "tables": tables,
            "count": len(tables)
        }
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    
    elif name == "get_table_schema":
        table_name = arguments.get("table_name", "")
        if not table_name:
            return [TextContent(type="text", text=json.dumps({"error": "table_name is required"}))]
        
        schema = db.get_table_schema(table_name)
        return [TextContent(type="text", text=json.dumps(schema, indent=2, default=str))]
    
    elif name == "query_builder_helper":
        table_name = arguments.get("table_name")
        
        if table_name:
            # Get specific table schema
            schema = db.get_table_schema(table_name)
            result = {
                "success": True,
                "table": table_name,
                "schema": schema
            }
        else:
            # Get all tables with their schemas
            tables = db.get_tables()
            schemas = {}
            for table in tables:
                schemas[table] = db.get_table_schema(table)
            
            result = {
                "success": True,
                "database": MYSQL_DATABASE,
                "tables": tables,
                "schemas": schemas
            }
        
        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]
    
    else:
        return [TextContent(type="text", text=json.dumps({"error": f"Unknown tool: {name}"}))]


async def main():
    """Run the MySQL MCP server."""
    # Connect to database on startup
    if not db.connect():
        logger.error("Failed to connect to MySQL database")
        return
    
    try:
        async with stdio_server() as (read_stream, write_stream):
            logger.info("MySQL MCP Server started")
            await server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="mysql-mcp-server",
                    server_version="1.0.0",
                    capabilities=server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={}
                    )
                )
            )
    finally:
        db.disconnect()


if __name__ == "__main__":
    asyncio.run(main())

