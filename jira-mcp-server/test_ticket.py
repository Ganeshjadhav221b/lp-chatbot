#!/usr/bin/env python3
"""
Test script to create a Jira ticket with correct format
"""

import json
import os
from jira_client import JiraClient

# Load config
with open('mcp.json', 'r') as f:
    config = json.load(f)
    env = config['env']

# Load jira config
with open('jira_config.json', 'r') as f:
    jira_config = json.load(f)

# Create client
client = JiraClient(
    server=env['JIRA_SERVER'],
    email=env['JIRA_EMAIL'],
    api_token=env['JIRA_API_TOKEN']
)

# Connect
if not client.connect():
    print("❌ Failed to connect to Jira")
    exit(1)

print("✅ Connected to Jira")

# Create test ticket
result = client.create_ticket(
    project_key=jira_config['project_key'],
    summary="Test Ticket - Automated Creation",
    description="This is a test ticket created by the automated system.\n\nError Type: TEST\nTimestamp: 2025-11-21T10:00:00",
    priority="Medium",
    labels=["test", "automated"]
)

if result:
    print(f"\n✅ Ticket Created!")
    print(f"  Key: {result['key']}")
    print(f"  URL: {result['url']}")
    print(f"  Status: {result['status']}")
else:
    print("\n❌ Failed to create ticket")
    print("Check the logs above for details")

