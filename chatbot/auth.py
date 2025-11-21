#!/usr/bin/env python3
"""
Authentication Module for LazyPay Assistant
Handles user authentication, token generation, and session management
"""

import jwt
import datetime
import hashlib
import os
from functools import wraps
from flask import request, jsonify, session
import mysql.connector
from mysql.connector import Error

# JWT Configuration
JWT_SECRET = os.getenv('JWT_SECRET', 'lazypay-secret-key-change-in-production')
JWT_ALGORITHM = 'HS256'
TOKEN_EXPIRY_HOURS = 24

# MySQL connection config
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "YOUR_MYSQL_PASSWORD_HERE")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "lazypaydb")


def get_db_connection():
    """Get MySQL database connection"""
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
        print(f"Error connecting to database: {e}")
        return None


def hash_password(password: str) -> str:
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()


def create_users_table():
    """Create auth_users table if it doesn't exist"""
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS auth_users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NULL,
                mobile VARCHAR(15) UNIQUE NOT NULL,
                password_hash VARCHAR(64) NOT NULL,
                email VARCHAR(100),
                full_name VARCHAR(100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP NULL,
                is_active BOOLEAN DEFAULT TRUE,
                INDEX idx_mobile (mobile),
                INDEX idx_username (username)
            )
        """)
        
        # Create a default demo user if table is empty
        cursor.execute("SELECT COUNT(*) FROM auth_users")
        count = cursor.fetchone()[0]
        
        if count == 0:
            # Create demo user: mobile=9999999999, password=demo123
            demo_hash = hash_password('demo123')
            cursor.execute("""
                INSERT INTO auth_users (username, mobile, password_hash, email, full_name)
                VALUES (%s, %s, %s, %s, %s)
            """, ('demo', '9999999999', demo_hash, 'demo@lazypay.com', 'Demo User'))
            print("✅ Created demo user: mobile=9999999999, password=demo123")
        
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Error as e:
        print(f"Error creating auth_users table: {e}")
        return False


def generate_token(user_id: int, mobile: str, user_uuid: str = None) -> str:
    """Generate JWT token for authenticated user"""
    payload = {
        'user_id': user_id,
        'mobile': mobile,
        'user_uuid': user_uuid,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=TOKEN_EXPIRY_HOURS),
        'iat': datetime.datetime.utcnow()
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return token


def verify_token(token: str) -> dict:
    """Verify JWT token and return payload"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return {'valid': True, 'payload': payload}
    except jwt.ExpiredSignatureError:
        return {'valid': False, 'error': 'Token has expired'}
    except jwt.InvalidTokenError:
        return {'valid': False, 'error': 'Invalid token'}


def get_user_uuid_by_mobile(mobile: str) -> str:
    """Get user UUID from main users table by mobile number"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT uuid, userId 
            FROM users 
            WHERE mobile = %s
            LIMIT 1
        """, (mobile,))
        
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if result:
            return result.get('uuid') or result.get('userId')
        return None
    except Error as e:
        print(f"Error fetching UUID: {e}")
        return None


def authenticate_user(mobile: str, password: str) -> dict:
    """Authenticate user with mobile and password"""
    conn = get_db_connection()
    if not conn:
        return {'success': False, 'error': 'Database connection failed'}
    
    try:
        cursor = conn.cursor(dictionary=True)
        password_hash = hash_password(password)
        
        cursor.execute("""
            SELECT id, username, mobile, email, full_name, is_active
            FROM auth_users
            WHERE mobile = %s AND password_hash = %s
        """, (mobile, password_hash))
        
        user = cursor.fetchone()
        
        if user and user['is_active']:
            # Get UUID from main users table
            user_uuid = get_user_uuid_by_mobile(mobile)
            
            # Update last login
            cursor.execute("""
                UPDATE auth_users SET last_login = CURRENT_TIMESTAMP
                WHERE id = %s
            """, (user['id'],))
            conn.commit()
            
            # Generate token with UUID
            token = generate_token(user['id'], user['mobile'], user_uuid)
            
            cursor.close()
            conn.close()
            
            return {
                'success': True,
                'user': {
                    'id': user['id'],
                    'mobile': user['mobile'],
                    'username': user['username'],
                    'email': user['email'],
                    'full_name': user['full_name'],
                    'uuid': user_uuid
                },
                'token': token
            }
        else:
            cursor.close()
            conn.close()
            return {'success': False, 'error': 'Invalid credentials'}
            
    except Error as e:
        print(f"Authentication error: {e}")
        return {'success': False, 'error': 'Authentication failed'}


def token_required(f):
    """Decorator to require authentication token for routes"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Check for token in Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]  # Bearer TOKEN
            except IndexError:
                return jsonify({'error': 'Invalid token format'}), 401
        
        # Check for token in session
        elif 'token' in session:
            token = session['token']
        
        if not token:
            return jsonify({'error': 'Authentication required'}), 401
        
        # Verify token
        result = verify_token(token)
        if not result['valid']:
            return jsonify({'error': result['error']}), 401
        
        # Add user info to request
        request.current_user = result['payload']
        
        return f(*args, **kwargs)
    
    return decorated


def get_user_info(user_id: int) -> dict:
    """Get user information by user ID"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, username, email, full_name, created_at, last_login
            FROM auth_users
            WHERE id = %s AND is_active = TRUE
        """, (user_id,))
        
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        return user
    except Error as e:
        print(f"Error getting user info: {e}")
        return None


# Initialize users table on module import
create_users_table()

