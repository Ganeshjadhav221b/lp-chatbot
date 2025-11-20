"""
Utility functions for MySQL MCP Client
Provides logging, data processing, and helper functions.
"""

import logging
import json
import re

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
                logging.FileHandler(LOG_FILE_NAME)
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
    
    def clean_sql_string(self, sql: str) -> str:
        """
        Clean SQL string by removing markdown code blocks and extra formatting.
        
        Args:
            sql: Raw SQL string potentially containing markdown formatting
            
        Returns:
            Cleaned SQL string
        """
        # Remove SQL code blocks with triple backticks
        pattern = r'```sql\n(.*?)```'
        cleaned_string = re.search(pattern, sql, flags=re.DOTALL)
        
        if cleaned_string:
            return cleaned_string.group(1).strip()
        
        # Remove generic code blocks
        pattern = r'```\n?(.*?)```'
        cleaned_string = re.search(pattern, sql, flags=re.DOTALL)
        
        if cleaned_string:
            return cleaned_string.group(1).strip()
        
        return sql.strip()
    
    def load_mcp_json(self, file_path: str) -> dict:
        """
        Load MCP configuration from JSON file.
        
        Args:
            file_path: Path to the mcp.json configuration file
            
        Returns:
            Dictionary containing MCP configuration or None if error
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
    
    def format_table_data(self, data: list, max_rows: int = 10) -> str:
        """
        Format table data for display.
        
        Args:
            data: List of dictionaries representing rows
            max_rows: Maximum number of rows to display
            
        Returns:
            Formatted string representation
        """
        if not data:
            return "No data found"
        
        # Get column names
        columns = list(data[0].keys())
        
        # Calculate column widths
        col_widths = {}
        for col in columns:
            col_widths[col] = max(
                len(str(col)),
                max(len(str(row.get(col, ''))) for row in data[:max_rows])
            )
        
        # Build formatted string
        result = []
        
        # Header
        header = " | ".join(str(col).ljust(col_widths[col]) for col in columns)
        result.append(header)
        result.append("-" * len(header))
        
        # Rows
        for i, row in enumerate(data[:max_rows]):
            row_str = " | ".join(str(row.get(col, '')).ljust(col_widths[col]) for col in columns)
            result.append(row_str)
        
        # Add note if data was truncated
        if len(data) > max_rows:
            result.append(f"\n... and {len(data) - max_rows} more rows")
        
        return "\n".join(result)

