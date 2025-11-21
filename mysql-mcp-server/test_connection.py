#!/usr/bin/env python3
"""
Simple connectivity test script
Tests MySQL and AWS Bedrock connectivity without running the full agent
"""

import os
import sys

def test_mysql_connection():
    """Test MySQL database connection."""
    print("Testing MySQL Connection...")
    print("-" * 50)
    
    try:
        import mysql.connector
        from mysql.connector import Error
        
        host = os.getenv("MYSQL_HOST", "localhost")
        port = int(os.getenv("MYSQL_PORT", "3306"))
        user = os.getenv("MYSQL_USER", "root")
        password = os.getenv("MYSQL_PASSWORD", "YOUR_MYSQL_PASSWORD_HERE")
        database = os.getenv("MYSQL_DATABASE", "lazypaydb")
        
        print(f"Host: {host}")
        print(f"Port: {port}")
        print(f"User: {user}")
        print(f"Database: {database}")
        print()
        
        connection = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database
        )
        
        if connection.is_connected():
            db_info = connection.get_server_info()
            print(f"✓ Successfully connected to MySQL Server version {db_info}")
            
            cursor = connection.cursor()
            cursor.execute("SELECT DATABASE();")
            record = cursor.fetchone()
            print(f"✓ Connected to database: {record[0]}")
            
            # Get list of tables
            cursor.execute("SHOW TABLES;")
            tables = cursor.fetchall()
            if tables:
                print(f"✓ Found {len(tables)} table(s):")
                for table in tables:
                    print(f"  - {table[0]}")
            else:
                print("  No tables found in database")
            
            cursor.close()
            connection.close()
            print("✓ MySQL connection closed")
            return True
            
    except Error as e:
        print(f"✗ Error connecting to MySQL: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False


def test_aws_bedrock():
    """Test AWS Bedrock connectivity."""
    print("\nTesting AWS Bedrock Connection...")
    print("-" * 50)
    
    try:
        import boto3
        from botocore.exceptions import ClientError, NoCredentialsError
        
        # Check AWS credentials
        try:
            sts = boto3.client('sts')
            identity = sts.get_caller_identity()
            print(f"✓ AWS Credentials found")
            print(f"  Account: {identity['Account']}")
            print(f"  User/Role: {identity['Arn']}")
        except NoCredentialsError:
            print("✗ No AWS credentials found")
            print("  Run: aws configure")
            return False
        except Exception as e:
            print(f"✗ Error checking AWS credentials: {e}")
            return False
        
        # Check Bedrock access
        try:
            bedrock = boto3.client('bedrock', region_name='us-west-2')
            print(f"✓ AWS Bedrock client created (region: us-west-2)")
            
            # Try to list foundation models
            response = bedrock.list_foundation_models()
            model_count = len(response.get('modelSummaries', []))
            print(f"✓ Can access Bedrock API ({model_count} models available)")
            
            # Check for required models
            required_models = [
                "anthropic.claude-3-5-sonnet",
                "anthropic.claude-3-haiku",
                "amazon.nova-pro"
            ]
            
            available_models = [m['modelId'] for m in response.get('modelSummaries', [])]
            
            print("\nChecking required models:")
            for model in required_models:
                found = any(model in m for m in available_models)
                status = "✓" if found else "✗"
                print(f"  {status} {model}")
            
            return True
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'AccessDeniedException':
                print("✗ Access denied to AWS Bedrock")
                print("  Make sure Bedrock is enabled in your AWS account")
                print("  Region: us-west-2 (or check your configured region)")
            else:
                print(f"✗ AWS Error: {error_code}")
            return False
        except Exception as e:
            print(f"✗ Error accessing Bedrock: {e}")
            return False
            
    except ImportError as e:
        print(f"✗ Missing required package: {e}")
        print("  Run: pip install boto3")
        return False


def test_mcp_dependencies():
    """Test MCP and Strands dependencies."""
    print("\nTesting MCP & Strands Dependencies...")
    print("-" * 50)
    
    packages = {
        'mcp': 'Model Context Protocol',
        'strands': 'Strands Agents',
        'mysql.connector': 'MySQL Connector',
        'boto3': 'AWS SDK'
    }
    
    all_present = True
    for package, name in packages.items():
        try:
            __import__(package)
            print(f"✓ {name} ({package})")
        except ImportError:
            print(f"✗ {name} ({package}) - NOT INSTALLED")
            all_present = False
    
    return all_present


def main():
    """Run all connectivity tests."""
    print("\n" + "=" * 50)
    print("MySQL MCP Server - Connectivity Test")
    print("=" * 50 + "\n")
    
    # Test dependencies
    deps_ok = test_mcp_dependencies()
    
    if not deps_ok:
        print("\n⚠ Some dependencies are missing.")
        print("Run: pip install -r requirements.txt")
        sys.exit(1)
    
    # Test MySQL
    mysql_ok = test_mysql_connection()
    
    # Test AWS Bedrock
    aws_ok = test_aws_bedrock()
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    print(f"Dependencies: {'✓ PASS' if deps_ok else '✗ FAIL'}")
    print(f"MySQL:        {'✓ PASS' if mysql_ok else '✗ FAIL'}")
    print(f"AWS Bedrock:  {'✓ PASS' if aws_ok else '✗ FAIL'}")
    
    if mysql_ok and aws_ok and deps_ok:
        print("\n✓ All tests passed! You're ready to run the MCP client.")
        print("\nNext steps:")
        print("  1. Make sure mcp.json is configured")
        print("  2. Run: python client.py")
        sys.exit(0)
    else:
        print("\n✗ Some tests failed. Please fix the issues above.")
        sys.exit(1)


if __name__ == "__main__":
    main()

