#!/usr/bin/env python3
"""
LazyPay Assistant Service
A modern web-based AI assistant that helps users query and understand LazyPay data using natural language
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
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

# Import authentication module
from auth import (
    authenticate_user,
    token_required,
    verify_token,
    get_user_info,
    JWT_SECRET
)

# Import query validator
from query_validator import QueryValidator, get_safety_instructions

# Add the mysql-mcp-server path to import its modules
sys.path.insert(0, '/Users/vaibhav.manjule/Documents/heckathon/mysql-mcp-server')

from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient
from mcp import stdio_client, StdioServerParameters
from utility import Utility

# Import configuration from MySQL MCP client
from client import (
    MCP_JSON_FILE,
    generate_sql_statement,
    generate_response
)

# Import prompts configuration
from prompts_config import (
    ORCHESTRATOR_SYSTEM_PROMPT,
    MODEL_CONFIG
)

# Extract model IDs from config
REASONING_MODEL = MODEL_CONFIG["reasoning_model"]
SQL_GENERATION_MODEL = MODEL_CONFIG["sql_generation_model"]
RESPONSE_GENERATION_MODEL = MODEL_CONFIG["response_generation_model"]

app = Flask(__name__)
app.secret_key = JWT_SECRET  # Use same secret as JWT
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
CORS(app, supports_credentials=True)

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
def save_session(session_id, user_id=None):
    """Create a new chat session in database"""
    try:
        conn = get_db_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        
        if user_id:
            cursor.execute("""
                INSERT INTO chat_sessions (session_id, user_id) 
                VALUES (%s, %s) 
                ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP
            """, (session_id, user_id))
        else:
            cursor.execute("""
                INSERT INTO chat_sessions (session_id) 
                VALUES (%s) 
                ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP
            """, (session_id,))
        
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
    """LazyPay Assistant - Handles intelligent interactions with LazyPay MySQL database"""
    
    # Class-level (singleton) variables for caching
    _agent = None
    _mcp_client = None
    _initialized = False
    _initialization_lock = False
    
    def __init__(self):
        self.mcp_json_path = '/Users/vaibhav.manjule/Documents/heckathon/mysql-mcp-server/mcp.json'
        
    def initialize_agent(self):
        """Initialize the MySQL query agent with MCP tools (singleton pattern)"""
        # Return cached agent if already initialized
        if ChatbotService._initialized and ChatbotService._agent is not None:
            logger.info("⚡ Using cached agent (0ms)")
            return ChatbotService._agent
        
        # Prevent multiple simultaneous initializations
        if ChatbotService._initialization_lock:
            logger.info("⏳ Waiting for agent initialization to complete...")
            while ChatbotService._initialization_lock:
                time.sleep(0.1)
            return ChatbotService._agent
        
        # Begin initialization
        ChatbotService._initialization_lock = True
        start_time = time.time()
        logger.info("🔧 Initializing agent (first time)...")
        
        try:
            # Load MCP configuration
            config_start = time.time()
            mcp_json = util.load_mcp_json(self.mcp_json_path)
            logger.info(f"⏱️  MCP config loaded in {(time.time() - config_start) * 1000:.2f}ms")
            
            if not mcp_json:
                raise Exception("Could not load mcp.json configuration")
            
            # Create MCP client
            mcp_start = time.time()
            ChatbotService._mcp_client = MCPClient(lambda: stdio_client(
                StdioServerParameters(
                    command=mcp_json['command'],
                    args=mcp_json['args'],
                    env=mcp_json['env']
                )
            ))
            logger.info(f"⏱️  MCP client created in {(time.time() - mcp_start) * 1000:.2f}ms")
            
            # Initialize MCP client and get tools
            tools_start = time.time()
            ChatbotService._mcp_client.__enter__()
            tools = [generate_sql_statement, generate_response]
            tools += ChatbotService._mcp_client.list_tools_sync()
            logger.info(f"⏱️  MCP tools loaded ({len(tools)} tools) in {(time.time() - tools_start) * 1000:.2f}ms")
            
            # Create reasoning agent
            agent_start = time.time()
            reasoning_model = BedrockModel(model_id=REASONING_MODEL)
            ChatbotService._agent = Agent(
                system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
                model=reasoning_model,
                tools=tools
            )
            logger.info(f"⏱️  Agent created in {(time.time() - agent_start) * 1000:.2f}ms")
            
            total_time = (time.time() - start_time) * 1000
            logger.info(f"✅ Agent initialization complete in {total_time:.2f}ms")
            
            ChatbotService._initialized = True
            return ChatbotService._agent
            
        finally:
            ChatbotService._initialization_lock = False
    
    def query(self, user_message, chat_history=None, user_uuid=None, safety_instructions=None):
        """Process a user query and return response with chat history context, UUID, and security constraints"""
        query_start = time.time()
        logger.info(f"📥 Processing query: '{user_message[:50]}...' (UUID: {user_uuid})")
        
        try:
            # Initialize agent
            init_start = time.time()
            agent = self.initialize_agent()
            init_time = (time.time() - init_start) * 1000
            logger.info(f"⏱️  Agent initialization: {init_time:.2f}ms")
            
            # Build context with safety instructions, UUID, and chat history
            context_message = ""
            
            # Add safety instructions FIRST (highest priority)
            if safety_instructions:
                context_message = f"{safety_instructions}\n\n"
                logger.info(f"🔒 Including security constraints for UUID: {user_uuid}")
            
            # Add UUID context
            if user_uuid:
                context_message += f"[User UUID: {user_uuid}]\n\n"
                logger.info(f"🆔 Including user UUID in context: {user_uuid}")
            
            # Add chat history for context
            if chat_history and len(chat_history) > 0:
                history_context = "📜 Recent Conversation Context:\n"
                for msg in chat_history[-5:]:
                    role = "User" if msg['role'] == 'user' else "Assistant"
                    history_context += f"{role}: {msg['content'][:100]}...\n"
                
                context_message += f"{history_context}\n\n"
                logger.info(f"📚 Using chat history context ({len(chat_history)} messages)")
            
            # Add the actual user question
            context_message += f"User Question: {user_message}"
            
            # Execute query with agent
            exec_start = time.time()
            response = agent(context_message)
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
    
    @classmethod
    def cleanup(cls):
        """Cleanup resources (class method for singleton)"""
        if cls._mcp_client:
            try:
                cls._mcp_client.__exit__(None, None, None)
                logger.info("🧹 MCP client cleaned up")
            except Exception as e:
                logger.error(f"Error during cleanup: {e}")
        cls._agent = None
        cls._mcp_client = None
        cls._initialized = False

# Initialize chatbot service
chatbot = ChatbotService()

def initialize_chatbot_on_startup():
    """Pre-initialize the agent at startup for faster first request"""
    logger.info("=" * 80)
    logger.info("🚀 CHATBOT STARTUP INITIALIZATION")
    logger.info("=" * 80)
    try:
        start = time.time()
        chatbot.initialize_agent()
        duration = (time.time() - start) * 1000
        
        logger.info("=" * 80)
        logger.info(f"✅ CHATBOT READY! Initialization: {duration:.2f}ms")
        logger.info("⚡ All subsequent requests will use cached agent (0ms init time)")
        logger.info("=" * 80)
        return True
    except Exception as e:
        logger.error("=" * 80)
        logger.error(f"❌ STARTUP INITIALIZATION FAILED: {e}")
        logger.error("⚠️  Agent will initialize on first request instead")
        logger.error("=" * 80)
        return False

@app.route('/')
def index():
    """Serve the login or chat interface based on authentication"""
    # Check if user has valid token in session
    if 'token' in session:
        result = verify_token(session['token'])
        if result['valid']:
            return render_template('index.html')
    
    # Redirect to login if not authenticated
    return redirect(url_for('login_page'))

@app.route('/login')
def login_page():
    """Serve the login page"""
    return render_template('login.html')

@app.route('/api/login', methods=['POST'])
def login():
    """Authenticate user and create session"""
    data = request.json
    mobile = data.get('mobile', '').strip()
    password = data.get('password', '').strip()
    
    if not mobile or not password:
        return jsonify({"error": "Mobile and password are required"}), 400
    
    # Authenticate user
    result = authenticate_user(mobile, password)
    
    if result['success']:
        # Store token in session
        session['token'] = result['token']
        session['user'] = result['user']
        
        logger.info(f"✅ User logged in: {mobile} (UUID: {result['user'].get('uuid', 'N/A')})")
        
        return jsonify({
            "success": True,
            "user": result['user'],
            "token": result['token'],
            "message": "Login successful"
        })
    else:
        return jsonify({"error": result['error']}), 401

@app.route('/api/logout', methods=['POST'])
@token_required
def logout():
    """Logout user and clear session"""
    mobile = request.current_user.get('mobile', 'unknown')
    session.clear()
    logger.info(f"👋 User logged out: {mobile}")
    
    return jsonify({"success": True, "message": "Logged out successfully"})

@app.route('/api/verify', methods=['GET'])
@token_required
def verify():
    """Verify current session"""
    user_info = get_user_info(request.current_user['user_id'])
    
    return jsonify({
        "valid": True,
        "user": {
            "id": user_info['id'],
            "username": user_info['username'],
            "email": user_info['email'],
            "full_name": user_info['full_name']
        }
    })

@app.route('/api/chat', methods=['POST'])
@token_required
def chat():
    """Handle chat messages (requires authentication)"""
    request_start = time.time()
    
    # Get user info from token
    user_mobile = request.current_user.get('mobile', 'unknown')
    user_uuid = request.current_user.get('user_uuid')
    user_id = request.current_user['user_id']
    
    logger.info("=" * 80)
    logger.info(f"🚀 NEW CHAT REQUEST from user: {user_mobile} (UUID: {user_uuid})")
    
    data = request.json
    user_message = data.get('message', '').strip()
    session_id = data.get('session_id')
    
    if not user_message:
        return jsonify({"error": "Message is required"}), 400
    
    # Validate query for security
    if user_uuid:
        validator = QueryValidator(str(user_uuid))
        validation_result = validator.validate_query(user_message)
        
        if not validation_result['valid']:
            logger.warning(f"🚫 Query blocked for user {user_mobile}: {validation_result['reason']}")
            logger.warning(f"   Query: {user_message[:100]}...")
            
            # Save the attempt to database for audit
            if not session_id:
                session_id = str(uuid.uuid4())
                save_session(session_id, user_id)
            save_message(session_id, "user", user_message)
            save_message(session_id, "assistant", validation_result['message'])
            
            return jsonify({
                "response": validation_result['message'],
                "session_id": session_id,
                "timestamp": datetime.now().isoformat(),
                "blocked": True,
                "reason": validation_result['reason']
            })
    else:
        logger.warning("⚠️ No UUID found in token, allowing query without validation")
    
    # Create or get session
    session_start = time.time()
    if not session_id:
        session_id = str(uuid.uuid4())
        save_session(session_id, user_id)
        logger.info(f"📝 New session created: {session_id}")
    else:
        # Ensure session exists
        save_session(session_id, user_id)
        logger.info(f"📝 Using existing session: {session_id}")
    session_time = (time.time() - session_start) * 1000
    logger.info(f"⏱️  Session handling: {session_time:.2f}ms")
    
    # Get chat history for context
    chat_history = get_session_messages(session_id)
    
    # Save user message to database
    save_msg_start = time.time()
    save_message(session_id, "user", user_message)
    save_msg_time = (time.time() - save_msg_start) * 1000
    
    # Get bot response with chat history context, UUID, and safety instructions
    query_start = time.time()
    safety_instructions = get_safety_instructions(str(user_uuid)) if user_uuid else None
    result = chatbot.query(
        user_message, 
        chat_history=chat_history, 
        user_uuid=user_uuid,
        safety_instructions=safety_instructions
    )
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
        logger.info(f"   • Chat history retrieved: {len(chat_history)} messages")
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
            "user_uuid": user_uuid,
            "performance": {
                "total_ms": round(total_time, 2),
                "session_setup_ms": round(session_time, 2),
                "save_user_message_ms": round(save_msg_time, 2),
                "query_processing_ms": round(query_time, 2),
                "save_bot_response_ms": round(save_resp_time, 2),
                "history_messages": len(chat_history)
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
        "service": "LazyPay Assistant",
        "timestamp": datetime.now().isoformat(),
        "agent_cached": ChatbotService._initialized
    })

@app.route('/api/performance', methods=['GET'])
def performance_info():
    """Get performance and configuration information"""
    return jsonify({
        "agent_status": {
            "initialized": ChatbotService._initialized,
            "cached": ChatbotService._agent is not None,
            "initialization_mode": "startup" if ChatbotService._initialized else "on-demand"
        },
        "models": {
            "reasoning": REASONING_MODEL,
            "sql_generation": SQL_GENERATION_MODEL,
            "response_generation": RESPONSE_GENERATION_MODEL
        },
        "optimizations": {
            "agent_caching": "enabled",
            "mcp_tools_caching": "enabled",
            "startup_initialization": "enabled"
        },
        "prompts_config": {
            "location": "/Users/vaibhav.manjule/Documents/heckathon/chatbot/prompts_config.py",
            "customizable": True,
            "available_custom_prompts": ["data_analysis", "business_intelligence", "technical_debug"]
        }
    })

if __name__ == '__main__':
    try:
        port = int(os.getenv('PORT', 5001))
        print("🚀 Starting LazyPay Assistant Service...")
        print("💳 LazyPay Database: lazypay")
        print("🤖 AI Models: Claude Sonnet 4, Claude Haiku, Nova Lite")
        print(f"🌐 Server: http://localhost:{port}")
        print("\n⏳ Initializing LazyPay Assistant (this may take a few seconds)...")
        
        # Pre-initialize agent for faster first request
        if initialize_chatbot_on_startup():
            print("✅ Agent ready!\n")
            print("Press Ctrl+C to stop the server\n")
        else:
            print("⚠️  Agent initialization failed, will retry on first request\n")
        
        app.run(host='0.0.0.0', port=port, debug=True, threaded=True, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\n🛑 Stopping server...")
        ChatbotService.cleanup()
        print("✓ Cleanup complete. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        ChatbotService.cleanup()

