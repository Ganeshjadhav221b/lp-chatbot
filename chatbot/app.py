#!/usr/bin/env python3
"""
MySQL Chatbot Service
A modern web-based chatbot interface that queries MySQL database using natural language
"""

from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
import sys
import json
import os
from datetime import datetime
import uuid
import mysql.connector
from mysql.connector import Error
import time
from functools import wraps
import logging

# Add the mysql-mcp-server path to import its modules
sys.path.insert(0, '/Users/vaibhav.manjule/Documents/heckathon/mysql-mcp-server')

from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient
from mcp import stdio_client, StdioServerParameters
from utility import Utility

# Import configuration from MySQL MCP client
from client import (
    REASONING_MODEL,
    SQL_GENERATION_MODEL,
    RESPONSE_GENERATION_MODEL,
    MCP_JSON_FILE,
    ORCHESTRATOR_SYSTEM_PROMPT,
    generate_sql_statement,
    generate_response
)

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'
CORS(app)

# Configure logging for performance metrics
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

util = Utility()

# Performance timing decorator
def log_timing(operation_name):
    """Decorator to log execution time of functions"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            duration = (time.time() - start_time) * 1000  # Convert to milliseconds
            logger.info(f"⏱️  {operation_name} took {duration:.2f}ms")
            return result
        return wrapper
    return decorator

# MySQL connection config for chat history
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "user")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "root")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "lazypay")

@log_timing("DB Connection")
def get_db_connection():
    """Get MySQL database connection for chat history"""
    try:
        connection = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
        return connection
    except Error as e:
        logger.error(f"Error connecting to database: {e}")
        return None

@log_timing("Save Session")
def save_session(session_id):
    """Create a new chat session in database"""
    try:
        conn = get_db_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO chat_sessions (session_id) VALUES (%s) ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP",
            (session_id,)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Error as e:
        logger.error(f"Error saving session: {e}")
        return False

@log_timing("Save Message")
def save_message(session_id, role, content):
    """Save a chat message to database"""
    try:
        conn = get_db_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO chat_messages (session_id, role, content) VALUES (%s, %s, %s)",
            (session_id, role, content)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Error as e:
        logger.error(f"Error saving message: {e}")
        return False

@log_timing("Get Session Messages")
def get_session_messages(session_id):
    """Get all messages for a session"""
    try:
        conn = get_db_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT role, content, timestamp FROM chat_messages WHERE session_id = %s ORDER BY timestamp ASC",
            (session_id,)
        )
        messages = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # Convert to the expected format
        return [
            {
                "role": msg["role"],
                "content": msg["content"],
                "timestamp": msg["timestamp"].isoformat() if msg["timestamp"] else None
            }
            for msg in messages
        ]
    except Error as e:
        logger.error(f"Error getting messages: {e}")
        return []

@log_timing("Get Recent Sessions")
def get_recent_sessions(limit=10):
    """Get recent chat sessions"""
    try:
        conn = get_db_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT 
                cs.session_id,
                cs.created_at,
                cs.updated_at,
                (SELECT COUNT(*) FROM chat_messages WHERE session_id = cs.session_id) as message_count,
                (SELECT content FROM chat_messages WHERE session_id = cs.session_id AND role = 'user' ORDER BY timestamp ASC LIMIT 1) as preview
            FROM chat_sessions cs
            ORDER BY cs.updated_at DESC
            LIMIT %s
        """, (limit,))
        sessions = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # Convert to expected format
        return [
            {
                "session_id": s["session_id"],
                "preview": (s["preview"][:50] + "..." if s["preview"] and len(s["preview"]) > 50 else s["preview"]) or "New chat",
                "created_at": s["created_at"].isoformat() if s["created_at"] else None,
                "message_count": s["message_count"]
            }
            for s in sessions
        ]
    except Error as e:
        logger.error(f"Error getting recent sessions: {e}")
        return []

class ChatbotService:
    """Handles chatbot interactions with MySQL database"""
    
    def __init__(self):
        self.mcp_json_path = '/Users/vaibhav.manjule/Documents/heckathon/mysql-mcp-server/mcp.json'
        self.agent = None
        self.mcp_client = None
        
    def initialize_agent(self):
        """Initialize the MySQL query agent with MCP tools"""
        start_time = time.time()
        
        if self.agent is not None:
            logger.info("⚡ Using cached agent (0ms)")
            return self.agent
        
        logger.info("🔧 Initializing agent...")
        
        # Load MCP configuration
        config_start = time.time()
        mcp_json = util.load_mcp_json(self.mcp_json_path)
        logger.info(f"⏱️  MCP config loaded in {(time.time() - config_start) * 1000:.2f}ms")
        
        if not mcp_json:
            raise Exception("Could not load mcp.json configuration")
        
        # Create MCP client
        mcp_start = time.time()
        self.mcp_client = MCPClient(lambda: stdio_client(
            StdioServerParameters(
                command=mcp_json['command'],
                args=mcp_json['args'],
                env=mcp_json['env']
            )
        ))
        logger.info(f"⏱️  MCP client created in {(time.time() - mcp_start) * 1000:.2f}ms")
        
        # Initialize MCP client and get tools
        tools_start = time.time()
        self.mcp_client.__enter__()
        tools = [generate_sql_statement, generate_response]
        tools += self.mcp_client.list_tools_sync()
        logger.info(f"⏱️  MCP tools loaded ({len(tools)} tools) in {(time.time() - tools_start) * 1000:.2f}ms")
        
        # Create reasoning agent
        agent_start = time.time()
        reasoning_model = BedrockModel(model_id=REASONING_MODEL)
        self.agent = Agent(
            system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
            model=reasoning_model,
            tools=tools
        )
        logger.info(f"⏱️  Agent created in {(time.time() - agent_start) * 1000:.2f}ms")
        
        total_time = (time.time() - start_time) * 1000
        logger.info(f"✅ Agent initialization complete in {total_time:.2f}ms")
        
        return self.agent
    
    def query(self, user_message):
        """Process a user query and return response"""
        query_start = time.time()
        logger.info(f"📥 Processing query: '{user_message[:50]}...'")
        
        try:
            # Initialize agent
            init_start = time.time()
            agent = self.initialize_agent()
            init_time = (time.time() - init_start) * 1000
            logger.info(f"⏱️  Agent initialization: {init_time:.2f}ms")
            
            # Execute query with agent
            exec_start = time.time()
            response = agent(user_message)
            exec_time = (time.time() - exec_start) * 1000
            logger.info(f"⏱️  Agent execution (SQL + Response): {exec_time:.2f}ms")
            
            total_time = (time.time() - query_start) * 1000
            logger.info(f"✅ Total query processing: {total_time:.2f}ms")
            
            return {
                "success": True,
                "response": str(response),
                "timestamp": datetime.now().isoformat(),
                "metrics": {
                    "total_ms": round(total_time, 2),
                    "init_ms": round(init_time, 2),
                    "execution_ms": round(exec_time, 2)
                }
            }
        except Exception as e:
            error_time = (time.time() - query_start) * 1000
            logger.error(f"❌ Query failed after {error_time:.2f}ms: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def cleanup(self):
        """Cleanup resources"""
        if self.mcp_client:
            try:
                self.mcp_client.__exit__(None, None, None)
            except:
                pass

# Initialize chatbot service
chatbot = ChatbotService()

@app.route('/')
def index():
    """Serve the main chat interface"""
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    request_start = time.time()
    logger.info("=" * 80)
    logger.info("🚀 NEW CHAT REQUEST")
    
    data = request.json
    user_message = data.get('message', '').strip()
    session_id = data.get('session_id')
    
    if not user_message:
        return jsonify({"error": "Message is required"}), 400
    
    # Create or get session
    session_start = time.time()
    if not session_id:
        session_id = str(uuid.uuid4())
        save_session(session_id)
        logger.info(f"📝 New session created: {session_id}")
    else:
        # Ensure session exists
        save_session(session_id)
        logger.info(f"📝 Using existing session: {session_id}")
    session_time = (time.time() - session_start) * 1000
    logger.info(f"⏱️  Session handling: {session_time:.2f}ms")
    
    # Save user message to database
    save_msg_start = time.time()
    save_message(session_id, "user", user_message)
    save_msg_time = (time.time() - save_msg_start) * 1000
    
    # Get bot response
    query_start = time.time()
    result = chatbot.query(user_message)
    query_time = (time.time() - query_start) * 1000
    
    if result["success"]:
        bot_response = result["response"]
        
        # Save bot response to database
        save_resp_start = time.time()
        save_message(session_id, "assistant", bot_response)
        save_resp_time = (time.time() - save_resp_start) * 1000
        
        total_time = (time.time() - request_start) * 1000
        
        # Log comprehensive timing breakdown
        logger.info("📊 TIMING BREAKDOWN:")
        logger.info(f"   • Session setup: {session_time:.2f}ms")
        logger.info(f"   • Save user message: {save_msg_time:.2f}ms")
        logger.info(f"   • Query processing: {query_time:.2f}ms")
        if "metrics" in result:
            logger.info(f"     - Agent init: {result['metrics']['init_ms']:.2f}ms")
            logger.info(f"     - Agent execution: {result['metrics']['execution_ms']:.2f}ms")
        logger.info(f"   • Save bot response: {save_resp_time:.2f}ms")
        logger.info(f"🏁 TOTAL REQUEST TIME: {total_time:.2f}ms")
        logger.info("=" * 80)
        
        return jsonify({
            "response": bot_response,
            "session_id": session_id,
            "timestamp": result["timestamp"],
            "performance": {
                "total_ms": round(total_time, 2),
                "session_setup_ms": round(session_time, 2),
                "save_user_message_ms": round(save_msg_time, 2),
                "query_processing_ms": round(query_time, 2),
                "save_bot_response_ms": round(save_resp_time, 2)
            }
        })
    else:
        error_time = (time.time() - request_start) * 1000
        logger.error(f"❌ Request failed after {error_time:.2f}ms")
        logger.info("=" * 80)
        return jsonify({
            "error": result["error"],
            "session_id": session_id
        }), 500

@app.route('/api/history/<session_id>', methods=['GET'])
def get_history(session_id):
    """Get chat history for a session"""
    messages = get_session_messages(session_id)
    
    if not messages:
        return jsonify({"error": "Session not found or no messages"}), 404
    
    return jsonify({
        "session_id": session_id,
        "messages": messages
    })

@app.route('/api/sessions', methods=['GET'])
def get_sessions():
    """Get all chat sessions"""
    sessions_list = get_recent_sessions(limit=10)
    return jsonify({"sessions": sessions_list})

@app.route('/api/new-session', methods=['POST'])
def new_session():
    """Create a new chat session"""
    session_id = str(uuid.uuid4())
    save_session(session_id)
    return jsonify({"session_id": session_id})

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "MySQL Chatbot",
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    try:
        port = int(os.getenv('PORT', 5001))
        print("🚀 Starting MySQL Chatbot Service...")
        print("📊 Database: lazypay")
        print("🤖 AI Models: Claude Sonnet 4, Claude Haiku, Nova Lite")
        print(f"🌐 Server: http://localhost:{port}")
        print("\nPress Ctrl+C to stop the server\n")
        
        app.run(host='0.0.0.0', port=port, debug=True, threaded=True)
    except KeyboardInterrupt:
        print("\n\n🛑 Stopping server...")
        chatbot.cleanup()
        print("✓ Cleanup complete. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        chatbot.cleanup()

