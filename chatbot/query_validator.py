#!/usr/bin/env python3
"""
Query Validation Module
Ensures users can only access their own data and prevents unauthorized queries
"""

import re
import logging

logger = logging.getLogger(__name__)


class QueryValidator:
    """Validates user queries to prevent unauthorized data access"""
    
    # Patterns that might indicate attempting to access other users' data
    SUSPICIOUS_PATTERNS = [
        r'\buser_id\s*=\s*\d+',                    # user_id = 123
        r'\buuid\s*=\s*[\'"]?\d+[\'"]?',          # uuid = 123 or uuid = '123'
        r'\buser_id\s+(?:=|!=|<>)\s*\d+',         # user_id = 123
        r'\ball\s+users?\b',                       # all users
        r'\bevery\s+users?\b',                     # every user
        r'\bother\s+users?\b',                     # other users
        r'\banother\s+users?\b',                   # another user
        r'\bdifferent\s+users?\b',                 # different user
        r'\buser\s+\d+',                          # user 123
        r'\busers?\s+with\s+id',                  # user with id
        r'\bwhere\s+uuid\s*(?:!=|<>)',           # WHERE uuid != 
        r'\bwhere\s+user_id\s*(?:!=|<>)',        # WHERE user_id !=
        r'\bin\s*\(\s*\d+\s*,',                   # IN (123, 456)
        r'\bnot\s+in\s*\(\s*\d+',                # NOT IN (123)
    ]
    
    # Keywords that indicate broader queries
    BROAD_QUERY_KEYWORDS = [
        'all customers',
        'all accounts',
        'everyone',
        'everybody',
        'total users',
        'list all',
        'show all',
        'fetch all',
        'get all',
    ]
    
    # Allowed aggregate queries (these are OK if they don't specify other users)
    ALLOWED_AGGREGATE_PATTERNS = [
        r'\bhow many\b',
        r'\bcount of\b',
        r'\btotal\b',
        r'\bsum of\b',
        r'\baverage\b',
    ]
    
    def __init__(self, current_user_uuid: str):
        """
        Initialize validator with current user's UUID
        
        Args:
            current_user_uuid: The UUID of the currently authenticated user
        """
        self.current_user_uuid = current_user_uuid
        
    def validate_query(self, query: str) -> dict:
        """
        Validate if a query is safe and only accesses current user's data
        
        Args:
            query: The user's natural language query
            
        Returns:
            dict with 'valid' (bool) and 'reason' (str) if invalid
        """
        query_lower = query.lower()
        
        # Check for suspicious patterns
        for pattern in self.SUSPICIOUS_PATTERNS:
            if re.search(pattern, query_lower):
                logger.warning(f"⚠️ Suspicious pattern detected in query: {pattern}")
                return {
                    'valid': False,
                    'reason': 'unauthorized_access',
                    'message': '🚫 Sorry, you can only access your own data. Queries about other users are not supported for security reasons.'
                }
        
        # Check for broad query keywords (but allow if followed by "my" or "mine")
        for keyword in self.BROAD_QUERY_KEYWORDS:
            if keyword in query_lower:
                # Check if it's about "my" data
                if not re.search(r'\b(my|mine)\b', query_lower):
                    logger.warning(f"⚠️ Broad query keyword detected: {keyword}")
                    return {
                        'valid': False,
                        'reason': 'broad_query',
                        'message': '🚫 Sorry, you can only view your own data. Please rephrase your question to be about your account specifically.'
                    }
        
        # Check if query mentions specific numeric IDs that aren't the current user
        uuid_mentions = re.findall(r'\b\d{6,}\b', query)
        for mentioned_uuid in uuid_mentions:
            if mentioned_uuid != str(self.current_user_uuid):
                logger.warning(f"⚠️ Query mentions different UUID: {mentioned_uuid} (user is {self.current_user_uuid})")
                return {
                    'valid': False,
                    'reason': 'other_user_id',
                    'message': f'🚫 Sorry, you can only access your own data (UUID: {self.current_user_uuid}). Queries about other users are not allowed.'
                }
        
        # Query passed all validation checks
        logger.info(f"✅ Query validation passed for UUID: {self.current_user_uuid}")
        return {
            'valid': True,
            'message': 'Query is safe'
        }
    
    def is_aggregate_query(self, query: str) -> bool:
        """
        Check if query is asking for aggregate/summary data
        (These might be allowed even if they seem broad)
        
        Args:
            query: The user's query
            
        Returns:
            bool: True if query is asking for aggregates
        """
        query_lower = query.lower()
        
        for pattern in self.ALLOWED_AGGREGATE_PATTERNS:
            if re.search(pattern, query_lower):
                # But make sure it's about "my" data
                if re.search(r'\b(my|mine)\b', query_lower):
                    return True
        
        return False


def get_safety_instructions(user_uuid: str) -> str:
    """
    Get safety instructions to prepend to agent prompts
    
    Args:
        user_uuid: Current user's UUID
        
    Returns:
        str: Safety instructions for the agent
    """
    return f"""
🔒 SECURITY CONSTRAINTS (MANDATORY):
- You are answering for User UUID: {user_uuid}
- ONLY generate queries that filter by this UUID
- NEVER access data from other users
- ALL queries MUST include: WHERE uuid = {user_uuid} OR WHERE user_id = {user_uuid}
- If asked about "all users" or "other users", respond: "I can only show your data"
- If asked about specific other user IDs, respond: "I can only access your data"

Example CORRECT queries:
- SELECT * FROM orders WHERE uuid = {user_uuid}
- SELECT COUNT(*) FROM transactions WHERE user_id = {user_uuid}

Example FORBIDDEN queries:
- SELECT * FROM orders (missing WHERE clause)
- SELECT * FROM users WHERE uuid != {user_uuid}
- SELECT * FROM orders WHERE uuid IN (123, 456)

REMEMBER: You can ONLY access data for UUID {user_uuid}. Any attempt to access other users' data must be rejected.
"""
