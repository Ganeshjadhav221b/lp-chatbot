"""
Vector Store Module using ChromaDB
Handles storage and retrieval of document embeddings.
"""

import os
import logging
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions

logger = logging.getLogger(__name__)


class VectorStore:
    """Vector database for storing and querying document embeddings."""
    
    def __init__(
        self,
        persist_directory: str = "./vector_db",
        collection_name: str = "confluence_docs",
        embedding_function=None
    ):
        """
        Initialize vector store.
        
        Args:
            persist_directory: Directory to persist the database
            collection_name: Name of the collection
            embedding_function: Function to generate embeddings
        """
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        
        # Create directory if it doesn't exist
        os.makedirs(persist_directory, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(
                name=collection_name
            )
            logger.info(f"Loaded existing collection: {collection_name}")
        except Exception:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "Confluence documents and embeddings"}
            )
            logger.info(f"Created new collection: {collection_name}")
    
    def add_documents(
        self,
        documents: List[str],
        embeddings: List[List[float]],
        metadatas: List[Dict[str, Any]],
        ids: Optional[List[str]] = None
    ) -> bool:
        """
        Add documents to the vector store.
        
        Args:
            documents: List of document texts
            embeddings: List of embedding vectors
            metadatas: List of metadata dictionaries
            ids: Optional list of document IDs
            
        Returns:
            True if successful
        """
        try:
            if not ids:
                # Generate IDs if not provided
                ids = [f"doc_{i}" for i in range(len(documents))]
            
            # Filter out None embeddings
            valid_data = [
                (doc, emb, meta, id_)
                for doc, emb, meta, id_ in zip(documents, embeddings, metadatas, ids)
                if emb is not None
            ]
            
            if not valid_data:
                logger.warning("No valid documents to add")
                return False
            
            documents, embeddings, metadatas, ids = zip(*valid_data)
            
            self.collection.add(
                documents=list(documents),
                embeddings=list(embeddings),
                metadatas=list(metadatas),
                ids=list(ids)
            )
            
            logger.info(f"Added {len(documents)} documents to vector store")
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {e}")
            return False
    
    def query(
        self,
        query_embedding: List[float],
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None,
        where_document: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query the vector store for similar documents.
        
        Args:
            query_embedding: Query embedding vector
            n_results: Number of results to return
            where: Optional metadata filter
            where_document: Optional document content filter
            
        Returns:
            Query results with documents and metadata
        """
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where,
                where_document=where_document
            )
            
            logger.info(f"Query returned {len(results['documents'][0])} results")
            return results
            
        except Exception as e:
            logger.error(f"Error querying vector store: {e}")
            return {
                "documents": [[]],
                "metadatas": [[]],
                "distances": [[]]
            }
    
    def delete_by_space(self, space_key: str) -> bool:
        """
        Delete all documents from a specific Confluence space.
        
        Args:
            space_key: Confluence space key
            
        Returns:
            True if successful
        """
        try:
            # Get all documents from the space
            results = self.collection.get(
                where={"space_key": space_key}
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(f"Deleted {len(results['ids'])} documents from space: {space_key}")
                return True
            else:
                logger.info(f"No documents found for space: {space_key}")
                return True
                
        except Exception as e:
            logger.error(f"Error deleting documents from space {space_key}: {e}")
            return False
    
    def delete_by_page_id(self, page_id: str) -> bool:
        """
        Delete all chunks from a specific Confluence page.
        
        Args:
            page_id: Confluence page ID
            
        Returns:
            True if successful
        """
        try:
            # Get all chunks from the page
            results = self.collection.get(
                where={"page_id": page_id}
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(f"Deleted {len(results['ids'])} chunks from page: {page_id}")
                return True
            else:
                logger.info(f"No chunks found for page: {page_id}")
                return True
                
        except Exception as e:
            logger.error(f"Error deleting page {page_id}: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the vector store.
        
        Returns:
            Dictionary with statistics
        """
        try:
            count = self.collection.count()
            
            # Get unique spaces
            all_data = self.collection.get()
            spaces = set()
            pages = set()
            
            if all_data['metadatas']:
                for metadata in all_data['metadatas']:
                    if 'space_key' in metadata:
                        spaces.add(metadata['space_key'])
                    if 'page_id' in metadata:
                        pages.add(metadata['page_id'])
            
            return {
                "total_chunks": count,
                "unique_spaces": len(spaces),
                "unique_pages": len(pages),
                "spaces": list(spaces)
            }
            
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {}
    
    def list_indexed_pages(
        self,
        space_key: Optional[str] = None,
        page_id: Optional[str] = None,
        limit: int = 100,
        include_chunks: bool = False
    ) -> Dict[str, Any]:
        """
        List all indexed pages with their metadata.
        
        Args:
            space_key: Optional filter by space key
            page_id: Optional filter by page ID
            limit: Maximum number of pages to return
            include_chunks: Whether to include sample chunks
            
        Returns:
            Dictionary with indexed pages information
        """
        try:
            # Build where filter
            where_filter = {}
            if space_key:
                where_filter['space_key'] = space_key
            if page_id:
                where_filter['page_id'] = page_id
            
            # Get all documents matching the filter
            if where_filter:
                all_data = self.collection.get(where=where_filter, limit=limit * 100)  # Get more chunks to group by page
            else:
                all_data = self.collection.get(limit=limit * 100)
            
            # Group chunks by page_id
            pages_dict = {}
            
            if all_data['metadatas']:
                for i, metadata in enumerate(all_data['metadatas']):
                    page_id = metadata.get('page_id')
                    if not page_id:
                        continue
                    
                    if page_id not in pages_dict:
                        pages_dict[page_id] = {
                            "page_id": page_id,
                            "title": metadata.get('title', 'Unknown'),
                            "space_key": metadata.get('space_key', 'Unknown'),
                            "space_name": metadata.get('space_name', 'Unknown'),
                            "url": metadata.get('url', ''),
                            "last_updated": metadata.get('last_updated', ''),
                            "chunk_count": 0,
                            "chunks": [] if include_chunks else None
                        }
                    
                    pages_dict[page_id]["chunk_count"] += 1
                    
                    if include_chunks and all_data['documents'] and i < len(all_data['documents']):
                        chunk_text = all_data['documents'][i]
                        chunk_index = metadata.get('chunk_index', 0)
                        pages_dict[page_id]["chunks"].append({
                            "chunk_index": chunk_index,
                            "content_preview": chunk_text[:200] + "..." if len(chunk_text) > 200 else chunk_text
                        })
            
            # Convert to list and limit
            pages_list = list(pages_dict.values())[:limit]
            
            # Sort chunks if included
            if include_chunks:
                for page in pages_list:
                    if page["chunks"]:
                        page["chunks"].sort(key=lambda x: x["chunk_index"])
            
            return {
                "total_pages": len(pages_list),
                "pages": pages_list
            }
            
        except Exception as e:
            logger.error(f"Error listing indexed pages: {e}")
            return {
                "total_pages": 0,
                "pages": []
            }
    
    def clear_collection(self) -> bool:
        """
        Clear all documents from the collection.
        
        Returns:
            True if successful
        """
        try:
            # Delete the collection and recreate it
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Confluence documents and embeddings"}
            )
            logger.info(f"Cleared collection: {self.collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error clearing collection: {e}")
            return False


