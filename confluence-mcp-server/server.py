#!/usr/bin/env python3
"""
Confluence MCP Server
A Model Context Protocol server for Confluence document operations with vector search.
"""

import asyncio
import json
import logging
import os
import re
import threading
from typing import Any, Optional, List, Dict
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

from confluence_client import ConfluenceClient
from vector_store import VectorStore
from embeddings import BedrockEmbeddings
from utility import Utility

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s:%(name)s:%(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
# Force immediate flush of log messages
for handler in logging.root.handlers:
    handler.setLevel(logging.INFO)
    if hasattr(handler, 'stream'):
        handler.stream.flush()

logger = logging.getLogger("confluence-mcp-server")

# Initialize utility
utility = Utility()

# Load environment variables
CONFLUENCE_URL = os.getenv("CONFLUENCE_URL", "")
CONFLUENCE_USERNAME = os.getenv("CONFLUENCE_USERNAME", "")
CONFLUENCE_API_TOKEN = os.getenv("CONFLUENCE_API_TOKEN", "")
CONFLUENCE_SPACES = os.getenv("CONFLUENCE_SPACES", "").split(",")

AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
BEDROCK_EMBEDDING_MODEL = os.getenv("BEDROCK_EMBEDDING_MODEL", "amazon.titan-embed-text-v2:0")

VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "./vector_db")
VECTOR_COLLECTION_NAME = os.getenv("VECTOR_COLLECTION_NAME", "confluence_docs")

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))
TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", "5"))

INDEX_PAGES_FILE = os.getenv("INDEX_PAGES_FILE", "index_pages.txt")

# Global instances
confluence_client: Optional[ConfluenceClient] = None
vector_store: Optional[VectorStore] = None
embeddings_client: Optional[BedrockEmbeddings] = None

# Create MCP server
server = Server("confluence-mcp-server")


def initialize_clients():
    """Initialize all clients (Confluence, Vector Store, Embeddings)."""
    global confluence_client, vector_store, embeddings_client
    
    try:
        # Initialize Confluence client
        if CONFLUENCE_URL and CONFLUENCE_USERNAME and CONFLUENCE_API_TOKEN:
            confluence_client = ConfluenceClient(
                url=CONFLUENCE_URL,
                username=CONFLUENCE_USERNAME,
                api_token=CONFLUENCE_API_TOKEN
            )
            logger.info("Confluence client initialized")
        else:
            logger.warning("Confluence credentials not provided")
        
        # Initialize embeddings client
        embeddings_client = BedrockEmbeddings(
            region_name=AWS_REGION,
            model_id=BEDROCK_EMBEDDING_MODEL
        )
        logger.info("Bedrock embeddings client initialized")
        
        # Initialize vector store
        vector_store = VectorStore(
            persist_directory=VECTOR_DB_PATH,
            collection_name=VECTOR_COLLECTION_NAME
        )
        logger.info("Vector store initialized")
        
        return True
        
    except Exception as e:
        logger.error(f"Error initializing clients: {e}")
        return False


def read_index_pages_file(file_path: str) -> List[str]:
    """
    Read URLs from index_pages.txt file.
    
    Args:
        file_path: Path to the index_pages.txt file
        
    Returns:
        List of URLs (excluding comments and empty lines)
    """
    urls = []
    
    if not os.path.exists(file_path):
        logger.warning(f"Index pages file not found: {file_path}")
        return urls
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # Skip empty lines and comments
                if line and not line.startswith('#'):
                    urls.append(line)
        
        logger.info(f"Read {len(urls)} URLs from {file_path}")
        return urls
        
    except Exception as e:
        logger.error(f"Error reading index pages file {file_path}: {e}")
        return urls


def index_pages_from_urls(page_urls: List[str], force_reindex: bool = False) -> Dict[str, Any]:
    """
    Index pages from a list of URLs into the vector store.
    
    Args:
        page_urls: List of Confluence page URLs
        force_reindex: If True, re-index even if already indexed (default: False)
        
    Returns:
        Dictionary with indexing results
    """
    if not confluence_client or not vector_store or not embeddings_client:
        logger.error("Clients not initialized. Cannot index pages.")
        return {
            "success": False,
            "message": "Clients not initialized"
        }
    
    if not page_urls:
        logger.info("No URLs to index")
        return {
            "success": True,
            "pages_indexed": 0,
            "total_chunks": 0,
            "indexed_pages": [],
            "failed_pages": []
        }
    
    # Extract page IDs from URLs
    extracted_ids = []
    for url in page_urls:
        # Extract page ID from URL like:
        # https://domain.atlassian.net/wiki/spaces/SPACE/pages/123456/Page-Title
        match = re.search(r'/pages/(\d+)', url)
        if match:
            extracted_ids.append(match.group(1))
        else:
            logger.warning(f"Could not extract page ID from URL: {url}")
    
    if not extracted_ids:
        logger.warning("No valid page IDs found in URLs")
        return {
            "success": False,
            "message": "No valid page IDs found in URLs"
        }
    
    logger.info(f"Indexing {len(extracted_ids)} pages from index_pages.txt (force_reindex={force_reindex})")
    
    # Process each page
    total_chunks = 0
    indexed_pages = []
    failed_pages = []
    skipped_pages = []
    
    for idx, page_id in enumerate(extracted_ids, 1):
        try:
            logger.info(f"Processing page {idx}/{len(extracted_ids)}: {page_id}")
            
            # Check if page is already indexed (only if not forcing reindex)
            if not force_reindex:
                logger.debug(f"Checking if page {page_id} is already indexed...")
                try:
                    existing = vector_store.collection.get(
                        where={"page_id": page_id}
                    )
                    if existing and existing.get('ids'):
                        logger.info(f"✓ Page {page_id} already indexed, skipping...")
                        skipped_pages.append(page_id)
                        continue
                except Exception as e:
                    logger.warning(f"Error checking if page {page_id} exists: {e}")
                    # Continue to index if check fails
            
            # Get page from Confluence
            logger.info(f"  → Fetching page {page_id} from Confluence...")
            page = confluence_client.get_page_by_id(page_id)
            
            if not page:
                logger.warning(f"  ✗ Page {page_id} not found in Confluence")
                failed_pages.append({"page_id": page_id, "error": "Page not found"})
                continue
            
            page_title = page.get('title', 'Unknown')
            logger.info(f"  ✓ Fetched '{page_title}'")
            logger.info(f"  → Processing content...")
            
            # Clean HTML content
            try:
                clean_content = utility.clean_html(page['content'])
                logger.info(f"  ✓ Cleaned HTML ({len(clean_content)} chars)")
            except Exception as e:
                logger.error(f"  ✗ Failed to clean HTML: {e}")
                failed_pages.append({"page_id": page_id, "error": f"HTML cleaning failed: {e}"})
                continue
            
            # Chunk the content
            try:
                logger.info(f"  → Chunking text (size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})...")
                import sys
                sys.stdout.flush()
                sys.stderr.flush()
                
                chunks = utility.chunk_text(clean_content, CHUNK_SIZE, CHUNK_OVERLAP)
                
                if not chunks:
                    logger.warning(f"  ✗ No chunks created for page {page_id}")
                    failed_pages.append({"page_id": page_id, "error": "No content to index"})
                    continue
                
                logger.info(f"  ✓ Created {len(chunks)} chunks")
                sys.stdout.flush()
                sys.stderr.flush()
            except Exception as e:
                logger.error(f"  ✗ Failed to chunk text: {e}")
                import traceback
                logger.error(f"  Traceback: {traceback.format_exc()}")
                failed_pages.append({"page_id": page_id, "error": f"Text chunking failed: {e}"})
                continue
            logger.info(f"  → Generating embeddings (this may take 10-30 seconds)...")
            
            # Generate embeddings
            try:
                embeddings = embeddings_client.embed_batch(chunks)
                logger.info(f"  ✓ Generated {len(embeddings)} embeddings")
            except Exception as e:
                logger.error(f"  ✗ Failed to generate embeddings: {e}")
                failed_pages.append({"page_id": page_id, "error": f"Embedding generation failed: {e}"})
                continue
            
            # Prepare metadata
            metadatas = [
                {
                    "page_id": page['page_id'],
                    "title": page['title'],
                    "space_key": page['space_key'],
                    "space_name": page['space_name'],
                    "url": page['url'],
                    "last_updated": page['last_updated'],
                    "chunk_index": i
                }
                for i in range(len(chunks))
            ]
            
            # Generate IDs
            ids = [f"{page['page_id']}_chunk_{i}" for i in range(len(chunks))]
            
            # Add to vector store
            logger.info(f"  → Adding {len(chunks)} chunks to vector store...")
            try:
                vector_store.add_documents(
                    documents=chunks,
                    embeddings=embeddings,
                    metadatas=metadatas,
                    ids=ids
                )
                logger.info(f"  ✓ Added to vector store")
            except Exception as e:
                logger.error(f"  ✗ Failed to add to vector store: {e}")
                failed_pages.append({"page_id": page_id, "error": f"Vector store addition failed: {e}"})
                continue
            
            total_chunks += len(chunks)
            indexed_pages.append({
                "page_id": page['page_id'],
                "title": page['title'],
                "chunks": len(chunks)
            })
            
            logger.info(f"✅ Successfully indexed '{page['title']}' ({len(chunks)} chunks)")
            logger.info("")  # Empty line for readability
            
        except Exception as e:
            logger.error(f"✗ Error indexing page {page_id}: {e}")
            failed_pages.append({"page_id": page_id, "error": str(e)})
    
    result = {
        "success": True,
        "pages_indexed": len(indexed_pages),
        "pages_skipped": len(skipped_pages),
        "total_chunks": total_chunks,
        "indexed_pages": indexed_pages,
        "skipped_pages": skipped_pages if skipped_pages else None,
        "failed_pages": failed_pages if failed_pages else None
    }
    
    # Log summary
    logger.info("=" * 60)
    logger.info("INDEXING SUMMARY")
    logger.info("=" * 60)
    logger.info(f"Total pages processed: {len(extracted_ids)}")
    logger.info(f"Pages newly indexed: {len(indexed_pages)}")
    logger.info(f"Pages skipped (already indexed): {len(skipped_pages)}")
    logger.info(f"Pages failed: {len(failed_pages)}")
    logger.info(f"Total chunks created: {total_chunks}")
    if indexed_pages:
        logger.info("Newly indexed pages:")
        for page in indexed_pages:
            logger.info(f"  ✓ {page['title']} (ID: {page['page_id']}, {page['chunks']} chunks)")
    if failed_pages:
        logger.warning(f"Failed pages:")
        for failed in failed_pages:
            logger.warning(f"  ✗ Page {failed['page_id']}: {failed['error']}")
    logger.info("=" * 60)
    logger.info("Indexing complete! Vector DB is ready for queries.")
    logger.info("=" * 60)
    
    return result


@server.list_resources()
async def handle_list_resources() -> list[Resource]:
    """List available Confluence resources."""
    resources = []
    
    try:
        if confluence_client:
            # Get all spaces
            spaces = confluence_client.get_all_spaces()
            
            for space in spaces:
                resources.append(
                    Resource(
                        uri=f"confluence://space/{space['key']}",
                        name=f"Space: {space['name']}",
                        description=f"Confluence space '{space['name']}' ({space['key']})",
                        mimeType="application/json"
                    )
                )
        
        # Add vector store stats as a resource
        if vector_store:
            resources.append(
                Resource(
                    uri="confluence://stats/vector_store",
                    name="Vector Store Statistics",
                    description="Statistics about indexed Confluence documents",
                    mimeType="application/json"
                )
            )
    
    except Exception as e:
        logger.error(f"Error listing resources: {e}")
    
    return resources


@server.read_resource()
async def handle_read_resource(uri: str) -> str:
    """Read a specific resource."""
    try:
        if uri.startswith("confluence://space/"):
            # Get space details
            space_key = uri.split("/")[-1]
            if confluence_client:
                pages = confluence_client.get_space_pages(space_key)
                return json.dumps({
                    "space_key": space_key,
                    "page_count": len(pages),
                    "pages": [
                        {
                            "title": page["title"],
                            "page_id": page["page_id"],
                            "url": page["url"]
                        }
                        for page in pages
                    ]
                }, indent=2)
        
        elif uri == "confluence://stats/vector_store":
            # Get vector store stats
            if vector_store:
                stats = vector_store.get_stats()
                return json.dumps(stats, indent=2)
        
        return json.dumps({"error": "Resource not found"})
        
    except Exception as e:
        logger.error(f"Error reading resource: {e}")
        return json.dumps({"error": str(e)})


@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="search_confluence",
            description="Search Confluence documents using natural language query. Returns relevant document chunks with metadata.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Natural language search query"
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "Number of results to return (default: 5)"
                    },
                    "space_key": {
                        "type": "string",
                        "description": "Optional: Filter by specific Confluence space"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="index_confluence_space",
            description="Index pages from a Confluence space into the vector database.",
            inputSchema={
                "type": "object",
                "properties": {
                    "space_key": {
                        "type": "string",
                        "description": "Confluence space key to index"
                    },
                    "force_reindex": {
                        "type": "boolean",
                        "description": "Force re-indexing even if already indexed (default: false)"
                    },
                    "max_pages": {
                        "type": "integer",
                        "description": "Maximum number of pages to index (default: all pages). Useful for testing."
                    }
                },
                "required": ["space_key"]
            }
        ),
        Tool(
            name="index_specific_pages",
            description="Index specific Confluence pages by their URLs or page IDs. Use this when you want to index only particular pages instead of entire spaces.",
            inputSchema={
                "type": "object",
                "properties": {
                    "page_urls": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of Confluence page URLs (e.g., https://domain.atlassian.net/wiki/spaces/SPACE/pages/123456/Page-Title)"
                    },
                    "page_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of Confluence page IDs (e.g., ['123456', '789012'])"
                    },
                    "force_reindex": {
                        "type": "boolean",
                        "description": "Force re-indexing even if already indexed (default: false)"
                    }
                }
            }
        ),
        Tool(
            name="get_page_content",
            description="Get full content of a specific Confluence page by ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "page_id": {
                        "type": "string",
                        "description": "Confluence page ID"
                    }
                },
                "required": ["page_id"]
            }
        ),
        Tool(
            name="list_spaces",
            description="List all available Confluence spaces.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_vector_store_stats",
            description="Get statistics about the vector store (indexed documents, spaces, etc.).",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="list_indexed_pages",
            description="List all indexed pages in the vector store with their metadata. Shows what documents are currently stored.",
            inputSchema={
                "type": "object",
                "properties": {
                    "space_key": {
                        "type": "string",
                        "description": "Optional: Filter by specific Confluence space key"
                    },
                    "page_id": {
                        "type": "string",
                        "description": "Optional: Filter by specific page ID"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of pages to return (default: 100)"
                    },
                    "include_chunks": {
                        "type": "boolean",
                        "description": "Include sample chunks for each page (default: false)"
                    }
                }
            }
        ),
        Tool(
            name="clear_vector_store",
            description="Clear all documents from the vector store. Use with caution!",
            inputSchema={
                "type": "object",
                "properties": {
                    "confirm": {
                        "type": "boolean",
                        "description": "Must be true to confirm deletion"
                    }
                },
                "required": ["confirm"]
            }
        )
    ]


@server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None) -> list[TextContent | ImageContent | EmbeddedResource]:
    """Handle tool execution requests."""
    
    try:
        if name == "search_confluence":
            query = arguments.get("query", "")
            top_k = arguments.get("top_k", TOP_K_RESULTS)
            space_key = arguments.get("space_key")
            
            if not query:
                return [TextContent(type="text", text=json.dumps({"error": "Query is required"}))]
            
            # Generate query embedding
            query_embedding = embeddings_client.embed_text(query)
            
            if not query_embedding:
                return [TextContent(type="text", text=json.dumps({"error": "Failed to generate query embedding"}))]
            
            # Check if query looks like a technical term (error code, constant, etc.)
            # Examples: LP_PER_TXN_MAX_LIMIT, LP_NEW_USER_BLOCKED, etc.
            is_technical_term = bool(re.match(r'^[A-Z_][A-Z0-9_]+$', query.strip()))
            
            # Prepare filters
            where_filter = {"space_key": space_key} if space_key else None
            where_document_filter = None
            
            # For technical terms or error codes, add keyword filter for exact matching
            if is_technical_term:
                where_document_filter = {"$contains": query.strip()}
                logger.info(f"Using hybrid search (vector + keyword) for technical term: {query}")
            
            # Search vector store with optional keyword filter
            results = vector_store.query(
                query_embedding=query_embedding,
                n_results=top_k,
                where=where_filter,
                where_document=where_document_filter
            )
            
            # Format results
            formatted_results = []
            for i, (doc, metadata, distance) in enumerate(zip(
                results['documents'][0],
                results['metadatas'][0],
                results['distances'][0]
            )):
                formatted_results.append({
                    "rank": i + 1,
                    "title": metadata.get("title"),
                    "space": metadata.get("space_key"),
                    "page_id": metadata.get("page_id"),
                    "url": metadata.get("url"),
                    "content": doc,
                    "score": 1 - distance,  # Convert distance to similarity score
                    "last_updated": metadata.get("last_updated")
                })
            
            return [TextContent(type="text", text=json.dumps({
                "success": True,
                "query": query,
                "results_count": len(formatted_results),
                "results": formatted_results
            }, indent=2))]
        
        elif name == "index_confluence_space":
            space_key = arguments.get("space_key", "")
            force_reindex = arguments.get("force_reindex", False)
            max_pages = arguments.get("max_pages", None)
            
            if not space_key:
                return [TextContent(type="text", text=json.dumps({"error": "space_key is required"}))]
            
            # Delete existing documents if force reindex
            if force_reindex:
                vector_store.delete_by_space(space_key)
            
            # Get all pages from space
            pages = confluence_client.get_space_pages(space_key)
            
            if not pages:
                return [TextContent(type="text", text=json.dumps({
                    "success": False,
                    "message": f"No pages found in space: {space_key}"
                }))]
            
            # Limit pages if max_pages is specified
            if max_pages and max_pages > 0:
                pages = pages[:max_pages]
                logger.info(f"Limiting indexing to {max_pages} pages")
            
            # Process and index pages
            total_chunks = 0
            for page in pages:
                # Clean HTML content
                clean_content = utility.clean_html(page['content'])
                
                # Chunk the content
                chunks = utility.chunk_text(clean_content, CHUNK_SIZE, CHUNK_OVERLAP)
                
                if not chunks:
                    continue
                
                # Generate embeddings
                embeddings = embeddings_client.embed_batch(chunks)
                
                # Prepare metadata
                metadatas = [
                    {
                        "page_id": page['page_id'],
                        "title": page['title'],
                        "space_key": page['space_key'],
                        "space_name": page['space_name'],
                        "url": page['url'],
                        "last_updated": page['last_updated'],
                        "chunk_index": i
                    }
                    for i in range(len(chunks))
                ]
                
                # Generate IDs
                ids = [f"{page['page_id']}_chunk_{i}" for i in range(len(chunks))]
                
                # Add to vector store
                vector_store.add_documents(
                    documents=chunks,
                    embeddings=embeddings,
                    metadatas=metadatas,
                    ids=ids
                )
                
                total_chunks += len(chunks)
            
            return [TextContent(type="text", text=json.dumps({
                "success": True,
                "space_key": space_key,
                "pages_indexed": len(pages),
                "total_chunks": total_chunks
            }, indent=2))]
        
        elif name == "index_specific_pages":
            page_urls = arguments.get("page_urls", [])
            page_ids = arguments.get("page_ids", [])
            force_reindex = arguments.get("force_reindex", False)
            
            if not page_urls and not page_ids:
                return [TextContent(type="text", text=json.dumps({
                    "error": "Either page_urls or page_ids must be provided"
                }))]
            
            # Extract page IDs from URLs if provided
            extracted_ids = []
            for url in page_urls:
                # Extract page ID from URL like:
                # https://domain.atlassian.net/wiki/spaces/SPACE/pages/123456/Page-Title
                match = re.search(r'/pages/(\d+)', url)
                if match:
                    extracted_ids.append(match.group(1))
                else:
                    logger.warning(f"Could not extract page ID from URL: {url}")
            
            # Combine extracted IDs with directly provided IDs
            all_page_ids = list(set(extracted_ids + page_ids))
            
            if not all_page_ids:
                return [TextContent(type="text", text=json.dumps({
                    "error": "No valid page IDs found in URLs or page_ids"
                }))]
            
            logger.info(f"Indexing {len(all_page_ids)} specific pages")
            
            # Delete existing documents if force reindex
            if force_reindex:
                for page_id in all_page_ids:
                    vector_store.delete_by_page_id(page_id)
            
            # Process each page
            total_chunks = 0
            indexed_pages = []
            failed_pages = []
            
            for page_id in all_page_ids:
                try:
                    # Get page from Confluence
                    page = confluence_client.get_page_by_id(page_id)
                    
                    if not page:
                        failed_pages.append({"page_id": page_id, "error": "Page not found"})
                        continue
                    
                    # Clean HTML content
                    clean_content = utility.clean_html(page['content'])
                    
                    # Chunk the content
                    chunks = utility.chunk_text(clean_content, CHUNK_SIZE, CHUNK_OVERLAP)
                    
                    if not chunks:
                        failed_pages.append({"page_id": page_id, "error": "No content to index"})
                        continue
                    
                    # Generate embeddings
                    embeddings = embeddings_client.embed_batch(chunks)
                    
                    # Prepare metadata
                    metadatas = [
                        {
                            "page_id": page['page_id'],
                            "title": page['title'],
                            "space_key": page['space_key'],
                            "space_name": page['space_name'],
                            "url": page['url'],
                            "last_updated": page['last_updated'],
                            "chunk_index": i
                        }
                        for i in range(len(chunks))
                    ]
                    
                    # Generate IDs
                    ids = [f"{page['page_id']}_chunk_{i}" for i in range(len(chunks))]
                    
                    # Add to vector store
                    vector_store.add_documents(
                        documents=chunks,
                        embeddings=embeddings,
                        metadatas=metadatas,
                        ids=ids
                    )
                    
                    total_chunks += len(chunks)
                    indexed_pages.append({
                        "page_id": page['page_id'],
                        "title": page['title'],
                        "chunks": len(chunks)
                    })
                    
                except Exception as e:
                    logger.error(f"Error indexing page {page_id}: {e}")
                    failed_pages.append({"page_id": page_id, "error": str(e)})
            
            return [TextContent(type="text", text=json.dumps({
                "success": True,
                "pages_indexed": len(indexed_pages),
                "total_chunks": total_chunks,
                "indexed_pages": indexed_pages,
                "failed_pages": failed_pages if failed_pages else None
            }, indent=2))]
        
        elif name == "get_page_content":
            page_id = arguments.get("page_id", "")
            
            if not page_id:
                return [TextContent(type="text", text=json.dumps({"error": "page_id is required"}))]
            
            page = confluence_client.get_page_by_id(page_id)
            
            if not page:
                return [TextContent(type="text", text=json.dumps({
                    "success": False,
                    "message": f"Page not found: {page_id}"
                }))]
            
            # Clean content
            clean_content = utility.clean_html(page['content'])
            page['clean_content'] = clean_content
            
            return [TextContent(type="text", text=json.dumps(page, indent=2))]
        
        elif name == "list_spaces":
            spaces = confluence_client.get_all_spaces()
            
            return [TextContent(type="text", text=json.dumps({
                "success": True,
                "count": len(spaces),
                "spaces": spaces
            }, indent=2))]
        
        elif name == "get_vector_store_stats":
            stats = vector_store.get_stats()
            
            return [TextContent(type="text", text=json.dumps({
                "success": True,
                "stats": stats
            }, indent=2))]
        
        elif name == "list_indexed_pages":
            space_key = arguments.get("space_key")
            page_id = arguments.get("page_id")
            limit = arguments.get("limit", 100)
            include_chunks = arguments.get("include_chunks", False)
            
            pages_info = vector_store.list_indexed_pages(
                space_key=space_key,
                page_id=page_id,
                limit=limit,
                include_chunks=include_chunks
            )
            
            return [TextContent(type="text", text=json.dumps({
                "success": True,
                **pages_info
            }, indent=2))]
        
        elif name == "clear_vector_store":
            confirm = arguments.get("confirm", False)
            
            if not confirm:
                return [TextContent(type="text", text=json.dumps({
                    "error": "Must set confirm=true to clear vector store"
                }))]
            
            success = vector_store.clear_collection()
            
            return [TextContent(type="text", text=json.dumps({
                "success": success,
                "message": "Vector store cleared" if success else "Failed to clear vector store"
            }, indent=2))]
        
        else:
            return [TextContent(type="text", text=json.dumps({"error": f"Unknown tool: {name}"}))]
    
    except Exception as e:
        logger.error(f"Error executing tool {name}: {e}")
        return [TextContent(type="text", text=json.dumps({
            "error": str(e),
            "tool": name
        }))]


def load_confluence_docs_on_startup(force_reindex: bool = None):
    """
    Load Confluence docs from index_pages.txt synchronously on startup.
    
    Args:
        force_reindex: If True, always re-index. If False, skip existing. If None (default), auto-detect based on vector store state.
    """
    logger.info("=" * 60)
    logger.info("STARTUP: Loading Confluence docs from index_pages.txt")
    logger.info("=" * 60)
    index_file_path = INDEX_PAGES_FILE
    # If relative path, make it relative to the script directory
    if not os.path.isabs(index_file_path):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        index_file_path = os.path.join(script_dir, index_file_path)
    
    page_urls = read_index_pages_file(index_file_path)
    if page_urls:
        logger.info(f"Found {len(page_urls)} URLs to index")
        
        # Auto-detect if we should force reindex (if vector store is empty)
        if force_reindex is None:
            try:
                stats = vector_store.get_stats()
                total_chunks = stats.get('total_chunks', 0)
                if total_chunks == 0:
                    logger.info("Vector store is empty - will index all pages")
                    force_reindex = True
                else:
                    logger.info(f"Vector store has {total_chunks} chunks - will skip already indexed pages")
                    force_reindex = False
            except Exception as e:
                logger.warning(f"Could not get vector store stats: {e}, defaulting to force_reindex=False")
                force_reindex = False
        
        try:
            logger.info(f"Starting synchronous indexing process (force_reindex={force_reindex})...")
            index_result = index_pages_from_urls(page_urls, force_reindex=force_reindex)
            if index_result.get("success"):
                pages_count = index_result.get('pages_indexed', 0)
                skipped_count = index_result.get('pages_skipped', 0)
                chunks_count = index_result.get('total_chunks', 0)
                logger.info("=" * 60)
                logger.info(f"✅ STARTUP INDEXING COMPLETED")
                logger.info(f"   Pages indexed: {pages_count}")
                logger.info(f"   Pages skipped: {skipped_count}")
                logger.info(f"   Total chunks: {chunks_count}")
                logger.info("=" * 60)
            else:
                logger.warning("=" * 60)
                logger.warning(f"⚠️ STARTUP INDEXING HAD ISSUES: {index_result.get('message', 'Unknown error')}")
                logger.warning("=" * 60)
        except Exception as e:
            logger.error("=" * 60)
            logger.error(f"❌ STARTUP INDEXING FAILED: {e}", exc_info=True)
            logger.error("=" * 60)
    else:
        logger.info("No URLs found in index_pages.txt, skipping startup indexing")


async def main():
    """Run the Confluence MCP server."""
    # Initialize clients
    if not initialize_clients():
        logger.error("Failed to initialize clients")
        return
    
    # Test Confluence connection
    if confluence_client:
        if not confluence_client.test_connection():
            logger.warning("Confluence connection test failed")
    
    # Start server first so it can accept connections
    try:
        async with stdio_server() as (read_stream, write_stream):
            logger.info("Confluence MCP Server started and ready to accept connections")
            
            # Start synchronous indexing in a separate thread (non-blocking)
            # The indexing function itself remains synchronous (no async/await)
            indexing_thread = threading.Thread(
                target=load_confluence_docs_on_startup,
                daemon=True,
                name="StartupIndexing"
            )
            indexing_thread.start()
            logger.info("Started synchronous indexing thread")
            
            await server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="confluence-mcp-server",
                    server_version="1.0.0",
                    capabilities=server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={}
                    )
                )
            )
    except Exception as e:
        logger.error(f"Server error: {e}")
    finally:
        logger.info("Confluence MCP Server stopped")


if __name__ == "__main__":
    asyncio.run(main())


