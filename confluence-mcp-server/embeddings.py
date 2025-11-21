"""
AWS Bedrock Embeddings Module
Handles text embedding generation using AWS Bedrock Titan Embeddings model.
"""

import json
import logging
from typing import List, Optional
import boto3
from botocore.exceptions import ClientError
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)


class BedrockEmbeddings:
    """AWS Bedrock embeddings client for generating text embeddings."""
    
    def __init__(
        self,
        region_name: str = "ap-south-1",
        model_id: str = "amazon.titan-embed-text-v2:0",
        cache_size: int = 1000
    ):
        """
        Initialize Bedrock embeddings client.
        
        Args:
            region_name: AWS region (default: ap-south-1 - Mumbai)
            model_id: Bedrock model ID for embeddings
            cache_size: Maximum number of cached embeddings (default: 1000)
        """
        self.region_name = region_name
        self.model_id = model_id
        self._embedding_cache = {}  # Simple in-memory cache
        self._cache_size = cache_size
        
        try:
            self.bedrock_runtime = boto3.client(
                service_name='bedrock-runtime',
                region_name=region_name
            )
            logger.info(f"Initialized Bedrock client in region: {region_name}")
            logger.info(f"Embedding cache enabled (max size: {cache_size})")
        except Exception as e:
            logger.error(f"Failed to initialize Bedrock client: {e}")
            raise
    
    def _get_cache_key(self, text: str) -> str:
        """Generate cache key for text."""
        import hashlib
        return hashlib.md5(text.encode('utf-8')).hexdigest()
    
    def _manage_cache_size(self):
        """Remove oldest entries if cache is full."""
        if len(self._embedding_cache) >= self._cache_size:
            # Remove 10% of oldest entries (simple FIFO)
            items_to_remove = self._cache_size // 10
            for _ in range(items_to_remove):
                self._embedding_cache.pop(next(iter(self._embedding_cache)))
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def embed_text(self, text: str, use_cache: bool = True) -> Optional[List[float]]:
        """
        Generate embedding for a single text with caching.
        
        Args:
            text: Text to embed
            use_cache: Whether to use cache (default: True)
            
        Returns:
            Embedding vector or None if error
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for embedding")
            return None
        
        # Check cache first
        if use_cache:
            cache_key = self._get_cache_key(text)
            if cache_key in self._embedding_cache:
                logger.debug(f"Cache HIT for embedding (saved ~200ms)")
                return self._embedding_cache[cache_key]
        
        try:
            # Truncate text if too long (Titan has a limit)
            max_length = 8000
            if len(text) > max_length:
                text = text[:max_length]
                logger.warning(f"Text truncated to {max_length} characters")
            
            # Prepare request body for Titan Embeddings
            body = json.dumps({
                "inputText": text
            })
            
            # Call Bedrock API
            response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                contentType="application/json",
                accept="application/json",
                body=body
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            embedding = response_body.get('embedding')
            
            if not embedding:
                logger.error("No embedding returned from Bedrock")
                return None
            
            logger.debug(f"Generated embedding of dimension: {len(embedding)}")
            
            # Cache the result
            if use_cache:
                self._manage_cache_size()
                cache_key = self._get_cache_key(text)
                self._embedding_cache[cache_key] = embedding
                logger.debug(f"Cached embedding (cache size: {len(self._embedding_cache)})")
            
            return embedding
            
        except ClientError as e:
            logger.error(f"Bedrock API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise
    
    def get_cache_stats(self) -> dict:
        """Get cache statistics."""
        return {
            "cache_size": len(self._embedding_cache),
            "max_size": self._cache_size,
            "usage_percent": (len(self._embedding_cache) / self._cache_size) * 100
        }
    
    def embed_batch(self, texts: List[str], batch_size: int = 10) -> List[Optional[List[float]]]:
        """
        Generate embeddings for a batch of texts.
        
        Args:
            texts: List of texts to embed
            batch_size: Number of texts to process at once
            
        Returns:
            List of embedding vectors
        """
        embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            logger.info(f"Processing batch {i//batch_size + 1}/{(len(texts)-1)//batch_size + 1}")
            
            for text in batch:
                try:
                    embedding = self.embed_text(text)
                    embeddings.append(embedding)
                except Exception as e:
                    logger.error(f"Failed to embed text: {e}")
                    embeddings.append(None)
        
        return embeddings
    
    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of embeddings for the current model.
        
        Returns:
            Embedding dimension
        """
        # Titan Embeddings V2 produces 1024-dimensional vectors
        if "titan-embed-text-v2" in self.model_id:
            return 1024
        elif "titan-embed-text-v1" in self.model_id:
            return 1536
        else:
            # Default, but try to determine dynamically
            test_embedding = self.embed_text("test")
            return len(test_embedding) if test_embedding else 1024


