#!/usr/bin/env python3
"""
Sample Database Setup Script
Creates a sample database with tables and data for testing the MySQL MCP server.
"""

import mysql.connector
from mysql.connector import Error
import os


def create_connection(host, user, password, database=None):
    """Create a database connection."""
    try:
        connection = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database
        )
        print(f"✓ Connected to MySQL server")
        return connection
    except Error as e:
        print(f"✗ Error connecting to MySQL: {e}")
        return None


def execute_query(connection, query, description=""):
    """Execute a single query."""
    try:
        cursor = connection.cursor()
        cursor.execute(query)
        connection.commit()
        if description:
            print(f"✓ {description}")
        cursor.close()
        return True
    except Error as e:
        print(f"✗ Error: {e}")
        return False


def setup_sample_database():
    """Create and populate a sample database."""
    
    # Configuration from environment variables
    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "YOUR_MYSQL_PASSWORD_HERE")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "lazypaydb")
    
    print(f"\n{'='*60}")
    print(f"MySQL Sample Database Setup")
    print(f"{'='*60}\n")
    print(f"Host: {MYSQL_HOST}")
    print(f"User: {MYSQL_USER}")
    print(f"Database: {MYSQL_DATABASE}\n")
    
    # Connect without database first
    connection = create_connection(MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD)
    if not connection:
        return
    
    # Create database
    execute_query(
        connection,
        f"CREATE DATABASE IF NOT EXISTS {MYSQL_DATABASE}",
        f"Created database '{MYSQL_DATABASE}'"
    )
    
    # Reconnect with database
    connection.close()
    connection = create_connection(MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE)
    if not connection:
        return
    
    print(f"\nCreating tables...")
    
    # Create users table
    execute_query(
        connection,
        """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) NOT NULL UNIQUE,
            email VARCHAR(100) NOT NULL UNIQUE,
            full_name VARCHAR(100),
            age INT,
            country VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP NULL
        )
        """,
        "Created 'users' table"
    )
    
    # Create products table
    execute_query(
        connection,
        """
        CREATE TABLE IF NOT EXISTS products (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            category VARCHAR(50),
            price DECIMAL(10, 2),
            stock INT DEFAULT 0,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        "Created 'products' table"
    )
    
    # Create orders table
    execute_query(
        connection,
        """
        CREATE TABLE IF NOT EXISTS orders (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            product_id INT,
            quantity INT,
            total_amount DECIMAL(10, 2),
            status VARCHAR(20) DEFAULT 'pending',
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
        """,
        "Created 'orders' table"
    )
    
    print(f"\nInserting sample data...")
    
    # Insert sample users
    users_data = [
        ("john_doe", "john@example.com", "John Doe", 28, "USA"),
        ("jane_smith", "jane@example.com", "Jane Smith", 32, "UK"),
        ("bob_wilson", "bob@example.com", "Bob Wilson", 45, "Canada"),
        ("alice_brown", "alice@example.com", "Alice Brown", 25, "Australia"),
        ("charlie_davis", "charlie@example.com", "Charlie Davis", 38, "USA")
    ]
    
    for user in users_data:
        execute_query(
            connection,
            f"""
            INSERT INTO users (username, email, full_name, age, country)
            VALUES ('{user[0]}', '{user[1]}', '{user[2]}', {user[3]}, '{user[4]}')
            ON DUPLICATE KEY UPDATE username=username
            """,
            f"Inserted user: {user[2]}"
        )
    
    # Insert sample products
    products_data = [
        ("Laptop", "Electronics", 999.99, 50, "High-performance laptop"),
        ("Smartphone", "Electronics", 699.99, 100, "Latest smartphone model"),
        ("Desk Chair", "Furniture", 199.99, 30, "Ergonomic office chair"),
        ("Coffee Maker", "Appliances", 79.99, 75, "Programmable coffee maker"),
        ("Book: Python Guide", "Books", 39.99, 200, "Complete Python programming guide"),
        ("Headphones", "Electronics", 149.99, 60, "Wireless noise-canceling headphones"),
        ("Standing Desk", "Furniture", 499.99, 20, "Adjustable height standing desk"),
        ("Blender", "Appliances", 89.99, 40, "High-speed blender"),
        ("Monitor", "Electronics", 299.99, 35, "27-inch 4K monitor"),
        ("Office Lamp", "Furniture", 49.99, 80, "LED desk lamp")
    ]
    
    for product in products_data:
        execute_query(
            connection,
            f"""
            INSERT INTO products (name, category, price, stock, description)
            VALUES ('{product[0]}', '{product[1]}', {product[2]}, {product[3]}, '{product[4]}')
            """,
            f"Inserted product: {product[0]}"
        )
    
    # Insert sample orders
    orders_data = [
        (1, 1, 1, 999.99, "completed"),
        (1, 5, 2, 79.98, "completed"),
        (2, 2, 1, 699.99, "pending"),
        (3, 3, 1, 199.99, "completed"),
        (4, 6, 1, 149.99, "shipped"),
        (5, 4, 3, 239.97, "completed"),
        (2, 7, 1, 499.99, "pending"),
        (3, 8, 2, 179.98, "shipped")
    ]
    
    for order in orders_data:
        execute_query(
            connection,
            f"""
            INSERT INTO orders (user_id, product_id, quantity, total_amount, status)
            VALUES ({order[0]}, {order[1]}, {order[2]}, {order[3]}, '{order[4]}')
            """,
            f"Inserted order: User {order[0]} -> Product {order[1]}"
        )
    
    connection.close()
    
    print(f"\n{'='*60}")
    print(f"✓ Database setup completed successfully!")
    print(f"{'='*60}\n")
    print(f"Tables created:")
    print(f"  - users ({len(users_data)} records)")
    print(f"  - products ({len(products_data)} records)")
    print(f"  - orders ({len(orders_data)} records)")
    print(f"\nYou can now run the MCP client with: python client.py\n")


if __name__ == "__main__":
    setup_sample_database()

