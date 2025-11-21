#!/usr/bin/env python3
"""
Elasticsearch MCP Server
A Model Context Protocol server for Elasticsearch log search operations.
"""

import asyncio
import json
import logging
from typing import Any, Optional
from datetime import datetime, timedelta
from elasticsearch import Elasticsearch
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
logger = logging.getLogger("elasticsearch-mcp-server")


class ElasticsearchClient:
    """Elasticsearch connection and query handler."""
    
    def __init__(self, host: str, index: str):
        self.host = host
        self.index = index
        self.es = None
    
    def connect(self):
        """Establish connection to Elasticsearch."""
        try:
            self.es = Elasticsearch([self.host])
            if self.es.ping():
                logger.info(f"Connected to Elasticsearch: {self.host}")
                return True
            else:
                logger.error("Elasticsearch ping failed")
                return False
        except Exception as e:
            logger.error(f"Error connecting to Elasticsearch: {e}")
            return False
    
    def disconnect(self):
        """Close Elasticsearch connection."""
        if self.es:
            self.es.close()
            logger.info("Elasticsearch connection closed")
    
    def search_logs(self, query: dict, size: int = 100) -> dict:
        """
        Execute an Elasticsearch query.
        
        Args:
            query: Elasticsearch query DSL
            size: Maximum number of results to return
            
        Returns:
            Dictionary with results or error information
        """
        try:
            if not self.es:
                self.connect()
            
            response = self.es.search(index=self.index, body=query, size=size)
            
            hits = response.get('hits', {}).get('hits', [])
            total = response.get('hits', {}).get('total', {}).get('value', 0)
            
            results = []
            for hit in hits:
                source = hit['_source']
                source['_id'] = hit['_id']
                source['_score'] = hit['_score']
                results.append(source)
            
            return {
                "success": True,
                "total": total,
                "returned": len(results),
                "data": results
            }
        except Exception as e:
            logger.error(f"Error executing search: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def search_by_keywords(self, identifier: str, center_time: str) -> dict:
        """
        Search logs by identifier (mobile number or TXN ID) in ±10 minutes around center_time.
        Returns only the matching logs, does not search for other traces.
        
        Args:
            identifier: Mobile number (e.g., +917001234567) or Transaction ID (e.g., TXN12345678)
            center_time: Center time in UTC ISO format (2025-11-21T10:00:00), searches ±10 min
            
        Returns:
            Dictionary with search results or not found message
        """
        from datetime import datetime, timedelta
        
        # Parse center_time and calculate ±10 minutes range
        try:
            center_dt = datetime.fromisoformat(center_time.replace('Z', '+00:00'))
            start_dt = center_dt - timedelta(minutes=10)
            end_dt = center_dt + timedelta(minutes=10)
            time_from = start_dt.strftime("%Y-%m-%dT%H:%M:%S")
            time_to = end_dt.strftime("%Y-%m-%dT%H:%M:%S")
        except Exception as e:
            return {
                "success": False,
                "error": f"Invalid time format: {e}"
            }
        # Search by either identifier field (mobile) OR transaction_id field (TXN ID)
        # Both are keyword type for exact matching
        query = {
            "query": {
                "bool": {
                    "must": [
                        {
                            "bool": {
                                "should": [
                                    {"term": {"identifier": identifier}},
                                    {"term": {"transaction_id": identifier}}
                                ],
                                "minimum_should_match": 1
                            }
                        },
                        {
                            "range": {
                                "timestamp": {
                                    "gte": time_from,
                                    "lte": time_to,
                                    "format": "strict_date_optional_time"
                                }
                            }
                        }
                    ]
                }
            },
            "sort": [{"timestamp": {"order": "asc"}}]
        }
        
        # DEBUG: Log the search query to stderr (stdout is used for MCP)
        import json
        import sys
        debug_msg = "\n" + "="*80 + "\n"
        debug_msg += "🔍 ELASTICSEARCH SEARCH DEBUG\n"
        debug_msg += "="*80 + "\n"
        debug_msg += f"Index: {self.index}\n"
        debug_msg += f"Identifier: {identifier}\n"
        debug_msg += f"Center Time: {center_time}\n"
        debug_msg += f"Search Range: {time_from} to {time_to} (±10 min)\n"
        debug_msg += f"\nElasticsearch Query:\n"
        debug_msg += json.dumps(query, indent=2) + "\n"
        debug_msg += "="*80 + "\n"
        sys.stderr.write(debug_msg)
        sys.stderr.flush()
        
        result = self.search_logs(query, size=1)  # Only get the initial log
        
        # DEBUG: Log the result to stderr
        debug_msg = "\n" + "="*80 + "\n"
        debug_msg += "📊 ELASTICSEARCH RESULT DEBUG\n"
        debug_msg += "="*80 + "\n"
        debug_msg += f"Success: {result.get('success')}\n"
        debug_msg += f"Total Hits: {result.get('total', 0)}\n"
        if result.get('data'):
            debug_msg += f"Found {len(result.get('data', []))} log(s)\n"
            debug_msg += f"\nFirst log:\n"
            log = result['data'][0] if result['data'] else {}
            debug_msg += f"  Mobile: {log.get('identifier')}\n"
            debug_msg += f"  TXN ID: {log.get('transaction_id')}\n"
            debug_msg += f"  Trace ID: {log.get('trace_id')}\n"
            debug_msg += f"  Timestamp: {log.get('timestamp')}\n"
        debug_msg += "="*80 + "\n"
        sys.stderr.write(debug_msg)
        sys.stderr.flush()
        
        if result.get("success") and result.get("total", 0) > 0:
            return result
        else:
            return {
                "success": False,
                "error": f"Not found: No logs found for identifier '{identifier}' between {time_from} and {time_to}"
            }
    
    def get_trace_logs(self, trace_id: str) -> dict:
        """
        Get all logs for a specific trace ID (optimized with field filtering).
        
        Args:
            trace_id: The trace ID to search for
            
        Returns:
            Dictionary with all logs for the trace
        """
        query = {
            "query": {
                "term": {"trace_id": trace_id}
            },
            "sort": [{"timestamp": {"order": "asc"}}],
            "_source": [
                "timestamp", "operation", "level", "message", 
                "error_type", "fault_type", "status_code", "duration_ms", 
                "trace_id", "span_id"
            ]
        }
        
        return self.search_logs(query, size=1000)
    
    def get_error_logs(self, api_name: str = None, time_from: str = "now-1h", 
                      time_to: str = "now") -> dict:
        """
        Get error logs, optionally filtered by API name and time range.
        
        Args:
            api_name: Optional API name filter
            time_from: Start time
            time_to: End time
            
        Returns:
            Dictionary with error logs
        """
        must_clauses = [
            {"term": {"level": "ERROR"}},
            {
                "range": {
                    "timestamp": {
                        "gte": time_from,
                        "lte": time_to
                    }
                }
            }
        ]
        
        if api_name:
            must_clauses.append({"match": {"api_name": api_name}})
        
        query = {
            "query": {
                "bool": {
                    "must": must_clauses
                }
            },
            "sort": [{"timestamp": {"order": "desc"}}]
        }
        
        return self.search_logs(query)
    
    def get_api_statistics(self, api_name: str, time_from: str = "now-1h", 
                          time_to: str = "now") -> dict:
        """
        Get statistics for an API (success rate, error count, etc.).
        
        Args:
            api_name: API name to get stats for
            time_from: Start time
            time_to: End time
            
        Returns:
            Dictionary with statistics
        """
        query = {
            "query": {
                "bool": {
                    "must": [
                        {"match": {"api_name": api_name}},
                        {
                            "range": {
                                "timestamp": {
                                    "gte": time_from,
                                    "lte": time_to
                                }
                            }
                        }
                    ]
                }
            },
            "aggs": {
                "by_level": {
                    "terms": {"field": "level"}
                },
                "avg_duration": {
                    "avg": {"field": "duration_ms"}
                },
                "by_status": {
                    "terms": {"field": "status_code"}
                }
            }
        }
        
        try:
            response = self.es.search(index=self.index, body=query, size=0)
            
            aggs = response.get('aggregations', {})
            total_hits = response.get('hits', {}).get('total', {}).get('value', 0)
            
            return {
                "success": True,
                "total_requests": total_hits,
                "level_breakdown": aggs.get('by_level', {}),
                "avg_duration_ms": aggs.get('avg_duration', {}).get('value', 0),
                "status_breakdown": aggs.get('by_status', {})
            }
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_apis(self) -> dict:
        """Get list of all API names in the index."""
        query = {
            "aggs": {
                "unique_apis": {
                    "terms": {"field": "api_name", "size": 100}
                }
            }
        }
        
        try:
            response = self.es.search(index=self.index, body=query, size=0)
            
            apis = []
            buckets = response.get('aggregations', {}).get('unique_apis', {}).get('buckets', [])
            
            for bucket in buckets:
                apis.append({
                    "name": bucket['key'],
                    "count": bucket['doc_count']
                })
            
            return {
                "success": True,
                "apis": apis,
                "total": len(apis)
            }
        except Exception as e:
            logger.error(f"Error getting APIs: {e}")
            return {
                "success": False,
                "error": str(e)
            }


# Initialize Elasticsearch client from environment variables
import os

ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
ES_INDEX = os.getenv("ES_INDEX", "application-logs")

# Create Elasticsearch client instance
es_client = ElasticsearchClient(ES_HOST, ES_INDEX)

# Create MCP server
server = Server("elasticsearch-mcp-server")


@server.list_resources()
async def handle_list_resources() -> list[Resource]:
    """List available Elasticsearch resources."""
    apis = es_client.get_available_apis()
    resources = []
    
    if apis.get('success'):
        for api in apis.get('apis', []):
            resources.append(
                Resource(
                    uri=f"elasticsearch:///{ES_INDEX}/{api['name']}",
                    name=f"API: {api['name']}",
                    description=f"Logs for {api['name']} ({api['count']} entries)",
                    mimeType="application/json"
                )
            )
    
    return resources


@server.read_resource()
async def handle_read_resource(uri: str) -> str:
    """Read a specific resource (API logs)."""
    # Parse URI: elasticsearch:///index/api_name
    parts = uri.replace("elasticsearch:///", "").split("/")
    if len(parts) < 2:
        raise ValueError("Invalid URI format")
    
    api_name = parts[1]
    stats = es_client.get_api_statistics(api_name)
    
    return json.dumps(stats, indent=2, default=str)


@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="search_logs",
            description="Search logs by identifier (mobile/TXN ID) in ±10 minutes around center_time. Returns initial log with trace_id.",
            inputSchema={
                "type": "object",
                "properties": {
                    "identifier": {
                        "type": "string",
                        "description": "Mobile number (e.g., +917001234567) OR Transaction ID (e.g., TXN12345678)"
                    },
                    "center_time": {
                        "type": "string",
                        "description": "Center time in UTC ISO format (e.g., 2025-11-21T10:00:00). Searches ±10 minutes around this time."
                    }
                },
                "required": ["identifier", "center_time"]
            }
        ),
        Tool(
            name="get_trace",
            description="Get all log entries for a specific trace ID. Useful for tracing a complete transaction flow.",
            inputSchema={
                "type": "object",
                "properties": {
                    "trace_id": {
                        "type": "string",
                        "description": "The trace ID to retrieve all logs for"
                    }
                },
                "required": ["trace_id"]
            }
        ),
        Tool(
            name="get_errors",
            description="Get error logs, optionally filtered by API name and time range.",
            inputSchema={
                "type": "object",
                "properties": {
                    "api_name": {
                        "type": "string",
                        "description": "Optional: Filter by specific API name"
                    },
                    "time_from": {
                        "type": "string",
                        "description": "Start time (default: 'now-1h')"
                    },
                    "time_to": {
                        "type": "string",
                        "description": "End time (default: 'now')"
                    }
                }
            }
        ),
        Tool(
            name="get_api_stats",
            description="Get statistics for an API including success rate, error count, average duration, etc.",
            inputSchema={
                "type": "object",
                "properties": {
                    "api_name": {
                        "type": "string",
                        "description": "Name of the API to get statistics for"
                    },
                    "time_from": {
                        "type": "string",
                        "description": "Start time (default: 'now-1h')"
                    },
                    "time_to": {
                        "type": "string",
                        "description": "End time (default: 'now')"
                    }
                },
                "required": ["api_name"]
            }
        ),
        Tool(
            name="get_available_apis",
            description="Get list of all available API names in the logs.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="custom_query",
            description="Execute a custom Elasticsearch query using Query DSL.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "object",
                        "description": "Elasticsearch Query DSL as JSON object"
                    },
                    "size": {
                        "type": "integer",
                        "description": "Maximum number of results (default: 100)"
                    }
                },
                "required": ["query"]
            }
        )
    ]


@server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None) -> list[TextContent | ImageContent | EmbeddedResource]:
    """Handle tool execution requests."""
    
    if name == "search_logs":
        identifier = arguments.get("identifier", "")
        center_time = arguments.get("center_time", "")
        
        if not identifier:
            return [TextContent(type="text", text=json.dumps({"error": "identifier is required"}))]
        if not center_time:
            return [TextContent(type="text", text=json.dumps({"error": "center_time is required in UTC ISO format"}))]
        
        result = es_client.search_by_keywords(identifier, center_time)
        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]
    
    elif name == "get_trace":
        trace_id = arguments.get("trace_id", "")
        if not trace_id:
            return [TextContent(type="text", text=json.dumps({"error": "trace_id is required"}))]
        
        result = es_client.get_trace_logs(trace_id)
        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]
    
    elif name == "get_errors":
        api_name = arguments.get("api_name")
        time_from = arguments.get("time_from", "now-1h")
        time_to = arguments.get("time_to", "now")
        
        result = es_client.get_error_logs(api_name, time_from, time_to)
        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]
    
    elif name == "get_api_stats":
        api_name = arguments.get("api_name", "")
        if not api_name:
            return [TextContent(type="text", text=json.dumps({"error": "api_name is required"}))]
        
        time_from = arguments.get("time_from", "now-1h")
        time_to = arguments.get("time_to", "now")
        
        result = es_client.get_api_statistics(api_name, time_from, time_to)
        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]
    
    elif name == "get_available_apis":
        result = es_client.get_available_apis()
        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]
    
    elif name == "custom_query":
        query = arguments.get("query", {})
        size = arguments.get("size", 100)
        
        if not query:
            return [TextContent(type="text", text=json.dumps({"error": "query is required"}))]
        
        result = es_client.search_logs(query, size)
        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]
    
    else:
        return [TextContent(type="text", text=json.dumps({"error": f"Unknown tool: {name}"}))]


async def main():
    """Run the Elasticsearch MCP server."""
    # Connect to Elasticsearch on startup
    if not es_client.connect():
        logger.error("Failed to connect to Elasticsearch")
        return
    
    try:
        async with stdio_server() as (read_stream, write_stream):
            logger.info("Elasticsearch MCP Server started")
            await server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="elasticsearch-mcp-server",
                    server_version="1.0.0",
                    capabilities=server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={}
                    )
                )
            )
    finally:
        es_client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())

