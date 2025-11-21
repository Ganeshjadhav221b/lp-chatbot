#!/usr/bin/env python3
"""
Setup Chat History Database Tables
Creates tables for storing chat sessions and messages in MySQL
"""

import mysql.connector
from mysql.connector import Error
import os

# MySQL connection details
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "YOUR_MYSQL_PASSWORD_HERE")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "lazypaydb")

def create_connection():
    """Create MySQL connection"""
    try:
        connection = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
        if connection.is_connected():
            print(f"✓ Connected to MySQL database: {MYSQL_DATABASE}")
            return connection
    except Error as e:
        print(f"✗ Error connecting to MySQL: {e}")
        return None

def setup_chat_tables():
    """Create tables for chat history"""
    connection = create_connection()
    if not connection:
        return False
    
    try:
        cursor = connection.cursor()
        
        # Create chat_sessions table
        print("\n📊 Creating chat_sessions table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_sessions (
                session_id VARCHAR(50) PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_created_at (created_at)
            )
        """)
        print("✓ chat_sessions table created")
        
        # Create chat_messages table
        print("📊 Creating chat_messages table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INT AUTO_INCREMENT PRIMARY KEY,
                session_id VARCHAR(50) NOT NULL,
                role ENUM('user', 'assistant') NOT NULL,
                content TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
                INDEX idx_session_id (session_id),
                INDEX idx_timestamp (timestamp)
            )
        """)
        print("✓ chat_messages table created")
        
        connection.commit()
        print("\n✅ Database tables setup complete!")
        
        # Show table info
        cursor.execute("DESCRIBE chat_sessions")
        print("\n📋 chat_sessions structure:")
        for row in cursor.fetchall():
            print(f"   {row[0]}: {row[1]}")
        
        cursor.execute("DESCRIBE chat_messages")
        print("\n📋 chat_messages structure:")
        for row in cursor.fetchall():
            print(f"   {row[0]}: {row[1]}")
        
        cursor.close()
        connection.close()
        return True
        
    except Error as e:
        print(f"✗ Error creating tables: {e}")
        if connection:
            connection.close()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("  Chat History Database Setup")
    print("=" * 60)
    print(f"\nHost: {MYSQL_HOST}")
    print(f"Database: {MYSQL_DATABASE}")
    print(f"User: {MYSQL_USER}\n")
    
    if setup_chat_tables():
        print("\n" + "=" * 60)
        print("  ✅ Setup Complete!")
        print("=" * 60)
        print("\nYou can now restart the chatbot service.")
        print("Chat history will be persisted in MySQL.\n")
    else:
        print("\n" + "=" * 60)
        print("  ❌ Setup Failed")
        print("=" * 60)
        print("\nPlease check your MySQL connection and try again.\n")

