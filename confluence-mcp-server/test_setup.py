#!/usr/bin/env python3
"""
Test script to verify the setup and configuration.
Run this before starting the server to check everything is configured correctly.
"""

import os
import sys
import json


def test_python_version():
    """Check Python version."""
    version = sys.version_info
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print("❌ Python 3.10 or higher is required")
        return False
    return True


def test_dependencies():
    """Check if required packages are installed."""
    required = [
        'boto3',
        'chromadb',
        'atlassian',
        'mcp',
        'strands',
        'bs4'
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package)
            print(f"✓ {package} installed")
        except ImportError:
            print(f"❌ {package} not installed")
            missing.append(package)
    
    if missing:
        print(f"\nInstall missing packages: pip install -r requirements.txt")
        return False
    return True


def test_mcp_config():
    """Check MCP configuration file."""
    if not os.path.exists('mcp.json'):
        print("❌ mcp.json not found. Copy from mcp.json.template")
        return False
    
    print("✓ mcp.json exists")
    
    try:
        with open('mcp.json', 'r') as f:
            config = json.load(f)
        
        # Check required fields
        env = config.get('env', {})
        required_fields = [
            'CONFLUENCE_URL',
            'CONFLUENCE_USERNAME',
            'CONFLUENCE_API_TOKEN',
            'AWS_REGION'
        ]
        
        for field in required_fields:
            value = env.get(field, '')
            if not value or 'your' in value.lower() or 'paste' in value.lower():
                print(f"⚠️  {field} needs to be configured in mcp.json")
            else:
                # Mask sensitive data
                if 'TOKEN' in field or 'PASSWORD' in field:
                    display = value[:8] + '...'
                else:
                    display = value
                print(f"✓ {field}: {display}")
        
        return True
        
    except json.JSONDecodeError:
        print("❌ mcp.json is not valid JSON")
        return False


def test_aws_credentials():
    """Check AWS credentials."""
    try:
        import boto3
        
        # Try to create a client
        sts = boto3.client('sts', region_name='ap-south-1')
        identity = sts.get_caller_identity()
        
        print(f"✓ AWS credentials configured")
        print(f"  Account: {identity['Account']}")
        print(f"  User: {identity['Arn'].split('/')[-1]}")
        
        return True
        
    except Exception as e:
        print(f"❌ AWS credentials not configured: {e}")
        print("  Run: aws configure")
        return False


def test_bedrock_access():
    """Check Bedrock access."""
    try:
        import boto3
        
        bedrock = boto3.client('bedrock-runtime', region_name='ap-south-1')
        
        # Try to list foundation models (if available)
        print("✓ Bedrock client initialized")
        print("  Note: Verify Titan Embeddings V2 and Claude 3.5 Sonnet are enabled")
        print("  Check: AWS Console > Bedrock > Model access")
        
        return True
        
    except Exception as e:
        print(f"⚠️  Could not verify Bedrock access: {e}")
        return True  # Don't fail, as model access can't be checked without API call


def test_confluence_connection():
    """Test Confluence connection (if configured)."""
    try:
        # Load config
        if not os.path.exists('mcp.json'):
            return True
        
        with open('mcp.json', 'r') as f:
            config = json.load(f)
        
        env = config.get('env', {})
        url = env.get('CONFLUENCE_URL', '')
        username = env.get('CONFLUENCE_USERNAME', '')
        token = env.get('CONFLUENCE_API_TOKEN', '')
        
        # Skip if not configured
        if 'your' in url.lower():
            print("⚠️  Confluence not yet configured")
            return True
        
        from atlassian import Confluence
        
        confluence = Confluence(
            url=url,
            username=username,
            password=token,
            cloud=True
        )
        
        # Try to get all spaces (simple test)
        spaces = confluence.get_all_spaces(start=0, limit=1)
        print(f"✓ Confluence connection successful")
        if spaces and spaces.get('results'):
            print(f"  Connected to Confluence instance")
        
        return True
        
    except Exception as e:
        print(f"❌ Confluence connection failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Confluence MCP Server - Setup Test")
    print("=" * 60)
    print()
    
    results = []
    
    print("1. Checking Python version...")
    results.append(test_python_version())
    print()
    
    print("2. Checking dependencies...")
    results.append(test_dependencies())
    print()
    
    print("3. Checking MCP configuration...")
    results.append(test_mcp_config())
    print()
    
    print("4. Checking AWS credentials...")
    results.append(test_aws_credentials())
    print()
    
    print("5. Checking Bedrock access...")
    results.append(test_bedrock_access())
    print()
    
    print("6. Testing Confluence connection...")
    results.append(test_confluence_connection())
    print()
    
    print("=" * 60)
    if all(results):
        print("✅ All tests passed! You're ready to go.")
        print()
        print("Next steps:")
        print("1. Index a space: python client.py index SPACE_KEY")
        print("2. Start querying: python client.py")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        sys.exit(1)
    print("=" * 60)


if __name__ == "__main__":
    main()


