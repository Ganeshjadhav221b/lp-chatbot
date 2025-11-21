"""
Confluence API Client
Handles interaction with Confluence REST API to fetch pages and spaces.
"""

import logging
from typing import List, Dict, Any, Optional
from atlassian import Confluence
from datetime import datetime
import time

logger = logging.getLogger(__name__)


class ConfluenceClient:
    """Client for interacting with Confluence API."""
    
    def __init__(
        self,
        url: str,
        username: str,
        api_token: str
    ):
        """
        Initialize Confluence client.
        
        Args:
            url: Confluence instance URL
            username: Confluence username/email
            api_token: API token for authentication
        """
        self.url = url
        self.username = username
        
        try:
            self.confluence = Confluence(
                url=url,
                username=username,
                password=api_token,
                cloud=True
            )
            logger.info(f"Initialized Confluence client for: {url}")
        except Exception as e:
            logger.error(f"Failed to initialize Confluence client: {e}")
            raise
    
    def test_connection(self) -> bool:
        """
        Test connection to Confluence.
        
        Returns:
            True if connection successful
        """
        try:
            # Try to get spaces (simple test that works with atlassian library)
            spaces = self.confluence.get_all_spaces(start=0, limit=1)
            if spaces is not None:
                logger.info("Successfully connected to Confluence")
                return True
            else:
                logger.warning("Confluence connection test returned None")
                return False
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def get_all_spaces(self) -> List[Dict[str, Any]]:
        """
        Get all Confluence spaces.
        
        Returns:
            List of space dictionaries
        """
        try:
            spaces = self.confluence.get_all_spaces(start=0, limit=500)
            space_list = []
            
            for space in spaces.get('results', []):
                space_list.append({
                    'key': space.get('key'),
                    'name': space.get('name'),
                    'type': space.get('type'),
                    'url': f"{self.url}/wiki/spaces/{space.get('key')}"
                })
            
            logger.info(f"Retrieved {len(space_list)} spaces")
            return space_list
            
        except Exception as e:
            logger.error(f"Error getting spaces: {e}")
            return []
    
    def get_space_pages(
        self,
        space_key: str,
        expand: str = "body.storage,version,space"
    ) -> List[Dict[str, Any]]:
        """
        Get all pages from a Confluence space.
        
        Args:
            space_key: Space key
            expand: Fields to expand in the response
            
        Returns:
            List of page dictionaries
        """
        try:
            pages = []
            start = 0
            limit = 50
            
            while True:
                response = self.confluence.get_all_pages_from_space(
                    space=space_key,
                    start=start,
                    limit=limit,
                    expand=expand
                )
                
                if not response:
                    break
                
                for page in response:
                    page_data = self._extract_page_data(page)
                    if page_data:
                        pages.append(page_data)
                
                # Check if there are more pages
                if len(response) < limit:
                    break
                
                start += limit
                time.sleep(0.1)  # Rate limiting
            
            logger.info(f"Retrieved {len(pages)} pages from space: {space_key}")
            return pages
            
        except Exception as e:
            logger.error(f"Error getting pages from space {space_key}: {e}")
            return []
    
    def get_page_by_id(
        self,
        page_id: str,
        expand: str = "body.storage,version,space"
    ) -> Optional[Dict[str, Any]]:
        """
        Get a specific page by ID.
        
        Args:
            page_id: Page ID
            expand: Fields to expand
            
        Returns:
            Page dictionary or None
        """
        try:
            page = self.confluence.get_page_by_id(
                page_id=page_id,
                expand=expand
            )
            return self._extract_page_data(page)
            
        except Exception as e:
            logger.error(f"Error getting page {page_id}: {e}")
            return None
    
    def search_pages(
        self,
        cql: str,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Search pages using CQL (Confluence Query Language).
        
        Args:
            cql: CQL query string
            limit: Maximum number of results
            
        Returns:
            List of matching pages
        """
        try:
            results = self.confluence.cql(
                cql=cql,
                limit=limit
            )
            
            pages = []
            for result in results.get('results', []):
                content = result.get('content', {})
                if content.get('type') == 'page':
                    # Get full page details
                    page_id = content.get('id')
                    page = self.get_page_by_id(page_id)
                    if page:
                        pages.append(page)
            
            logger.info(f"Search returned {len(pages)} pages")
            return pages
            
        except Exception as e:
            logger.error(f"Error searching pages: {e}")
            return []
    
    def _extract_page_data(self, page: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Extract relevant data from Confluence page object.
        
        Args:
            page: Raw page object from API
            
        Returns:
            Cleaned page dictionary
        """
        try:
            # Extract body content
            body = page.get('body', {}).get('storage', {}).get('value', '')
            
            # Extract metadata
            space = page.get('space', {})
            version = page.get('version', {})
            
            page_data = {
                'page_id': page.get('id'),
                'title': page.get('title'),
                'type': page.get('type'),
                'space_key': space.get('key'),
                'space_name': space.get('name'),
                'content': body,
                'url': f"{self.url}/wiki/spaces/{space.get('key')}/pages/{page.get('id')}",
                'version': version.get('number'),
                'last_updated': version.get('when'),
                'last_updated_by': version.get('by', {}).get('displayName', 'Unknown')
            }
            
            return page_data
            
        except Exception as e:
            logger.error(f"Error extracting page data: {e}")
            return None
    
    def get_page_children(self, page_id: str) -> List[Dict[str, Any]]:
        """
        Get child pages of a specific page.
        
        Args:
            page_id: Parent page ID
            
        Returns:
            List of child pages
        """
        try:
            children = self.confluence.get_page_child_by_type(
                page_id=page_id,
                type='page',
                start=0,
                limit=500
            )
            
            child_pages = []
            for child in children:
                page_data = self._extract_page_data(child)
                if page_data:
                    child_pages.append(page_data)
            
            logger.info(f"Retrieved {len(child_pages)} child pages for page: {page_id}")
            return child_pages
            
        except Exception as e:
            logger.error(f"Error getting child pages: {e}")
            return []
    
    def get_page_labels(self, page_id: str) -> List[str]:
        """
        Get labels/tags for a page.
        
        Args:
            page_id: Page ID
            
        Returns:
            List of label names
        """
        try:
            labels = self.confluence.get_page_labels(page_id)
            return [label.get('name') for label in labels.get('results', [])]
            
        except Exception as e:
            logger.error(f"Error getting page labels: {e}")
            return []


