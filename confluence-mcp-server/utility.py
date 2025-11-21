"""
Utility functions for Confluence MCP Server
Provides logging, data processing, and helper functions.
"""

import logging
import json
import re
from typing import Dict, List, Any, Optional
from datetime import datetime

# Terminal color codes
BLUE_COLOR = '\033[94m'
GREEN_COLOR = '\033[92m'
WHITE_COLOR = '\033[97m'
YELLOW_COLOR = '\033[93m'
RED_COLOR = '\033[91m'
RESET_COLOR = '\033[0m'

LOG_FILE_NAME = './app_logs.log'


class Utility:
    """Utility class for logging and data processing."""
    
    def __init__(self):
        """Initialize logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(LOG_FILE_NAME),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def log_header(self, function_name: str):
        """Log a function header."""
        self.logger.info(f' #### {function_name} ####')
    
    def log_data(self, data, verbose=False):
        """Log data with optional console output."""
        self.logger.info(f'{data}')
        if verbose:
            print(f"{GREEN_COLOR}{data}{RESET_COLOR}")
    
    def log_error(self, error):
        """Log an error message."""
        self.logger.error(f'{error}')
        print(f"{RED_COLOR}Error: {error}{RESET_COLOR}")
    
    def log_success(self, message):
        """Log a success message."""
        self.logger.info(message)
        print(f"{GREEN_COLOR}{message}{RESET_COLOR}")
    
    def log_warning(self, message):
        """Log a warning message."""
        self.logger.warning(message)
        print(f"{YELLOW_COLOR}{message}{RESET_COLOR}")
    
    def load_config(self, file_path: str) -> Optional[Dict]:
        """
        Load configuration from JSON file.
        
        Args:
            file_path: Path to the configuration file
            
        Returns:
            Dictionary containing configuration or None if error
        """
        try:
            with open(file_path, 'r') as file:
                data = json.load(file)
                return data
        except FileNotFoundError:
            self.log_error(f"Configuration file not found: {file_path}")
        except json.JSONDecodeError as e:
            self.log_error(f"Invalid JSON in configuration file: {e}")
        except Exception as e:
            self.log_error(f"Error loading configuration: {e}")
        
        return None
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            chunk_size: Size of each chunk
            overlap: Overlap between chunks
            
        Returns:
            List of text chunks
        """
        if not text or not text.strip():
            return []
        
        chunks = []
        start = 0
        text_length = len(text)
        max_iterations = text_length // (chunk_size - overlap) + 10  # Safety limit
        iteration = 0
        
        while start < text_length and iteration < max_iterations:
            iteration += 1
            end = min(start + chunk_size, text_length)
            
            # Find the last sentence boundary within the chunk
            if end < text_length:
                # Look for sentence endings
                for delimiter in ['. ', '.\n', '! ', '!\n', '? ', '?\n']:
                    last_delimiter = text.rfind(delimiter, start, end)
                    if last_delimiter != -1 and last_delimiter > start:
                        end = last_delimiter + 1
                        break
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start position with overlap
            # Ensure we make progress
            if end >= text_length:
                break
            
            new_start = max(start + 1, end - overlap)  # Ensure we always advance at least 1 char
            if new_start <= start:  # Safety check to prevent infinite loop
                new_start = start + chunk_size // 2
            
            start = new_start
        
        if iteration >= max_iterations:
            self.logger.warning(f"Chunk_text hit max iterations ({max_iterations}), stopping early")
        
        return chunks
    
    def clean_html(self, html_content: str) -> str:
        """
        Clean HTML content and extract plain text.
        
        Args:
            html_content: Raw HTML content
            
        Returns:
            Cleaned plain text
        """
        from bs4 import BeautifulSoup
        
        if not html_content:
            return ""
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text
        text = soup.get_text()
        
        # Break into lines and remove leading/trailing space
        lines = (line.strip() for line in text.splitlines())
        
        # Break multi-headlines into a line each
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        
        # Drop blank lines
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def format_confluence_page(self, page: Dict[str, Any]) -> str:
        """
        Format a Confluence page for display.
        
        Args:
            page: Page dictionary with metadata
            
        Returns:
            Formatted string
        """
        title = page.get('title', 'Untitled')
        space = page.get('space', 'Unknown')
        url = page.get('url', '')
        last_updated = page.get('last_updated', '')
        
        return f"""
Title: {title}
Space: {space}
URL: {url}
Last Updated: {last_updated}
"""
    
    def format_search_results(self, results: List[Dict[str, Any]]) -> str:
        """
        Format search results for display.
        
        Args:
            results: List of search result dictionaries
            
        Returns:
            Formatted string
        """
        if not results:
            return "No results found."
        
        output = []
        for i, result in enumerate(results, 1):
            output.append(f"\n{'='*80}")
            output.append(f"Result {i}:")
            output.append(f"Title: {result.get('title', 'Untitled')}")
            output.append(f"Space: {result.get('space', 'Unknown')}")
            output.append(f"Score: {result.get('score', 0):.3f}")
            output.append(f"URL: {result.get('url', '')}")
            output.append(f"\nContent Preview:")
            output.append(result.get('content', '')[:500] + "...")
            output.append(f"{'='*80}")
        
        return "\n".join(output)
    
    def validate_confluence_config(self, config: Dict[str, str]) -> bool:
        """
        Validate Confluence configuration.
        
        Args:
            config: Configuration dictionary
            
        Returns:
            True if valid, False otherwise
        """
        required_fields = ['CONFLUENCE_URL', 'CONFLUENCE_USERNAME', 'CONFLUENCE_API_TOKEN']
        
        for field in required_fields:
            if not config.get(field):
                self.log_error(f"Missing required configuration: {field}")
                return False
        
        return True
    
    def sanitize_text(self, text: str) -> str:
        """
        Sanitize text for storage and processing.
        
        Args:
            text: Text to sanitize
            
        Returns:
            Sanitized text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters that might cause issues
        text = text.replace('\x00', '')
        
        return text.strip()


