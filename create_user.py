#!/usr/bin/env python3
"""
Script to create a user in auth_users table
"""

import mysql.connector
import hashlib
import sys

# Database configuration
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "YOUR_MYSQL_PASSWORD_HERE"
MYSQL_DATABASE = "lazypaydb"

def hash_password(password: str) -> str:
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(mobile, password, username=None, email=None, full_name=None):
    """Create a new user in auth_users table"""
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
        
        # Check if table exists, create if not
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
        
        # Hash the password
        password_hash = hash_password(password)
        
        # Insert the user
        cursor.execute("""
            INSERT INTO auth_users (username, mobile, password_hash, email, full_name)
            VALUES (%s, %s, %s, %s, %s)
        """, (username, mobile, password_hash, email, full_name))
        
        conn.commit()
        user_id = cursor.lastrowid
        
        print(f"✅ User created successfully!")
        print(f"   ID: {user_id}")
        print(f"   Mobile: {mobile}")
        print(f"   Password: {password}")
        print(f"   Username: {username or 'None'}")
        print(f"   Email: {email or 'None'}")
        print(f"   Full Name: {full_name or 'None'}")
        
        cursor.close()
        conn.close()
        return True
        
    except mysql.connector.Error as e:
        if e.errno == 1062:  # Duplicate entry
            print(f"❌ Error: User with mobile {mobile} already exists!")
        else:
            print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Creating User in LazyPay Database")
    print("=" * 60)
    
    # Create user with mobile 7060334334
    mobile = "7060334334"
    password = "YOUR_DEFAULT_PASSWORD_HERE"  # Default password
    username = "sahil"
    email = "sahil@lazypay.com"
    full_name = "Sahil Jindal"
    
    create_user(
        mobile=mobile,
        password=password,
        username=username,
        email=email,
        full_name=full_name
    )
    
    print("\n" + "=" * 60)
    print("Login Credentials:")
    print("=" * 60)
    print(f"Mobile: {mobile}")
    print(f"Password: {password}")
    print("=" * 60)

