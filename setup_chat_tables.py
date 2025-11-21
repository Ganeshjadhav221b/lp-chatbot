#!/usr/bin/env python3
"""
Setup chat tables in lazypaydb database
"""

import mysql.connector
from mysql.connector import Error

# Database configuration
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "YOUR_MYSQL_PASSWORD_HERE"
MYSQL_DATABASE = "lazypaydb"

def create_chat_tables():
    """Create chat_sessions and chat_messages tables"""
    try:
        # Connect to database
        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
        
        cursor = conn.cursor()
        
        print("=" * 70)
        print("Creating Chat Tables in lazypaydb")
        print("=" * 70)
        
        # Create chat_sessions table
        print("\n1. Creating chat_sessions table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_sessions (
                session_id VARCHAR(255) PRIMARY KEY,
                user_id INT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_user_id (user_id),
                INDEX idx_created_at (created_at),
                FOREIGN KEY (user_id) REFERENCES auth_users(id) ON DELETE CASCADE
            )
        """)
        print("   ✅ chat_sessions table created")
        
        # Create chat_messages table
        print("\n2. Creating chat_messages table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INT AUTO_INCREMENT PRIMARY KEY,
                session_id VARCHAR(255) NOT NULL,
                role ENUM('user', 'assistant', 'system') NOT NULL,
                content TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata JSON,
                INDEX idx_session_id (session_id),
                INDEX idx_timestamp (timestamp),
                FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id) ON DELETE CASCADE
            )
        """)
        print("   ✅ chat_messages table created")
        
        conn.commit()
        
        # Verify tables were created
        print("\n3. Verifying tables...")
        cursor.execute("SHOW TABLES LIKE 'chat_%'")
        tables = cursor.fetchall()
        
        print("\n   Tables created:")
        for table in tables:
            print(f"   ✅ {table[0]}")
        
        # Show table structures
        print("\n4. Table Structures:")
        print("\n   chat_sessions:")
        cursor.execute("DESCRIBE chat_sessions")
        for row in cursor.fetchall():
            print(f"      {row[0]:20} {row[1]:20} {row[2]:10}")
        
        print("\n   chat_messages:")
        cursor.execute("DESCRIBE chat_messages")
        for row in cursor.fetchall():
            print(f"      {row[0]:20} {row[1]:20} {row[2]:10}")
        
        cursor.close()
        conn.close()
        
        print("\n" + "=" * 70)
        print("✅ All chat tables created successfully!")
        print("=" * 70)
        print("\nYou can now use the chatbot with full chat history support.")
        print("=" * 70)
        
        return True
        
    except Error as e:
        print(f"\n❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

if __name__ == "__main__":
    create_chat_tables()

