#!/usr/bin/env python3
"""
Update Database Schema for Authentication
Adds user_id column to chat_sessions table
"""

import mysql.connector
import os

# MySQL connection config
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "YOUR_MYSQL_PASSWORD_HERE")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "lazypaydb")

def update_schema():
    """Update chat_sessions table to include user_id"""
    try:
        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
        
        cursor = conn.cursor()
        
        print("🔄 Updating database schema...")
        
        # Check if user_id column exists
        cursor.execute("""
            SELECT COUNT(*) 
            FROM information_schema.COLUMNS 
            WHERE TABLE_SCHEMA = %s 
            AND TABLE_NAME = 'chat_sessions' 
            AND COLUMN_NAME = 'user_id'
        """, (MYSQL_DATABASE,))
        
        column_exists = cursor.fetchone()[0] > 0
        
        if not column_exists:
            # Add user_id column
            cursor.execute("""
                ALTER TABLE chat_sessions 
                ADD COLUMN user_id INT NULL
            """)
            print("   • Added user_id column to chat_sessions")
            
            # Add index
            cursor.execute("""
                ALTER TABLE chat_sessions 
                ADD INDEX idx_user_id (user_id)
            """)
            print("   • Added index on user_id")
        else:
            print("   • user_id column already exists")
        
        conn.commit()
        print("✅ Schema updated successfully!")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"❌ Error updating schema: {e}")
        return False

if __name__ == '__main__':
    update_schema()

