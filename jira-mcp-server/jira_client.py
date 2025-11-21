#!/usr/bin/env python3
"""
Jira Client for creating and managing tickets
"""

import json
import logging
import os
from typing import Dict, List, Optional
from jira import JIRA
from jira.exceptions import JIRAError

logger = logging.getLogger("jira-client")


def load_jira_config(config_file: str = "jira_config.json") -> Dict:
    """Load Jira configuration from JSON file."""
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.warning(f"Jira config file {config_file} not found, using defaults")
        return {}
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in {config_file}: {e}")
        return {}


def text_to_adf(text: str) -> Dict:
    """
    Convert plain text to Atlassian Document Format (ADF).
    
    Args:
        text: Plain text string (can contain newlines)
        
    Returns:
        Dict in ADF format
    """
    # Split by newlines to create multiple paragraphs
    lines = text.split('\n')
    
    content = []
    for line in lines:
        if line.strip():  # Only add non-empty lines
            content.append({
                "type": "paragraph",
                "content": [
                    {
                        "type": "text",
                        "text": line
                    }
                ]
            })
        else:
            # Add empty paragraph for spacing
            content.append({
                "type": "paragraph",
                "content": []
            })
    
    # If no content, add one empty paragraph
    if not content:
        content = [{
            "type": "paragraph",
            "content": [{
                "type": "text",
                "text": ""
            }]
        }]
    
    return {
        "type": "doc",
        "version": 1,
        "content": content
    }


class JiraClient:
    """Client for interacting with Jira API."""
    
    def __init__(self, server: str, email: str, api_token: str, config_file: str = "jira_config.json"):
        """
        Initialize Jira client.
        
        Args:
            server: Jira server URL (e.g., https://your-domain.atlassian.net)
            email: Jira user email
            api_token: Jira API token
            config_file: Path to jira configuration file
        """
        self.server = server
        self.email = email
        self.api_token = api_token
        self.jira = None
        self.config = load_jira_config(config_file)
        
    def connect(self) -> bool:
        """Connect to Jira."""
        try:
            self.jira = JIRA(
                server=self.server,
                basic_auth=(self.email, self.api_token)
            )
            logger.info(f"Connected to Jira: {self.server}")
            return True
        except JIRAError as e:
            logger.error(f"Failed to connect to Jira: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error connecting to Jira: {e}")
            return False
    
    def create_ticket(
        self,
        project_key: str,
        summary: str,
        description: str,
        issue_type: str = "Bug",
        priority: str = "Medium",
        labels: Optional[List[str]] = None,
        components: Optional[List[str]] = None,
        custom_fields: Optional[Dict] = None
    ) -> Optional[Dict]:
        """
        Create a Jira ticket.
        
        Args:
            project_key: Jira project key (e.g., 'PROJ')
            summary: Ticket summary/title
            description: Detailed description
            issue_type: Issue type (Bug, Task, Story, etc.)
            priority: Priority level (Highest, High, Medium, Low, Lowest)
            labels: List of labels
            components: List of component names
            custom_fields: Dict of custom field IDs and values
            
        Returns:
            Dict with ticket information or None if failed
        """
        if not self.jira:
            logger.error("Jira client not connected")
            return None
        
        try:
            # Build issue dict
            issue_dict = {
                'project': {'key': project_key},
                'summary': summary,
                'description': description,  # Plain text for now
                'issuetype': {'name': issue_type}
            }
            
            # Set priority using config if available
            if self.config.get('priorities', {}).get(priority):
                priority_config = self.config['priorities'][priority]
                issue_dict['priority'] = {'id': priority_config['id']}
            else:
                issue_dict['priority'] = {'name': priority}
            
            # Add default labels from config (or empty array)
            default_labels = self.config.get('default_labels', [])
            all_labels = default_labels + (labels or [])
            issue_dict['labels'] = list(set(all_labels)) if all_labels else []
            
            # Add components (or empty array)
            if components:
                issue_dict['components'] = [{'name': comp} for comp in components]
            else:
                issue_dict['components'] = []
            
            # Add empty arrays for other fields
            issue_dict['fixVersions'] = []
            
            # Add custom fields from config
            if self.config.get('custom_fields'):
                for field_key, field_data in self.config['custom_fields'].items():
                    field_id = field_data.get('field_id')
                    field_value = field_data.get('value')
                    if field_id and field_value:
                        # Pass the value as-is (should be dict with id/value from config)
                        issue_dict[field_id] = field_value
            
            # Override with provided custom fields
            if custom_fields:
                issue_dict.update(custom_fields)
            
            # Log the request for debugging
            logger.info(f"Creating Jira ticket with fields: {json.dumps(issue_dict, indent=2, default=str)}")
            
            # Create the issue
            new_issue = self.jira.create_issue(fields=issue_dict)
            
            logger.info(f"Created Jira ticket: {new_issue.key}")
            
            return {
                'key': new_issue.key,
                'id': new_issue.id,
                'url': f"{self.server}/browse/{new_issue.key}",
                'summary': summary,
                'status': str(new_issue.fields.status)
            }
            
        except JIRAError as e:
            logger.error(f"Failed to create Jira ticket: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error creating ticket: {e}")
            return None
    
    def search_tickets(
        self,
        jql: str,
        max_results: int = 50
    ) -> List[Dict]:
        """
        Search for tickets using JQL.
        
        Args:
            jql: Jira Query Language string
            max_results: Maximum number of results
            
        Returns:
            List of ticket dictionaries
        """
        if not self.jira:
            logger.error("Jira client not connected")
            return []
        
        try:
            issues = self.jira.search_issues(jql, maxResults=max_results)
            
            results = []
            for issue in issues:
                results.append({
                    'key': issue.key,
                    'id': issue.id,
                    'summary': issue.fields.summary,
                    'status': str(issue.fields.status),
                    'priority': str(issue.fields.priority) if issue.fields.priority else 'None',
                    'assignee': str(issue.fields.assignee) if issue.fields.assignee else 'Unassigned',
                    'created': str(issue.fields.created),
                    'url': f"{self.server}/browse/{issue.key}"
                })
            
            return results
            
        except JIRAError as e:
            logger.error(f"Failed to search tickets: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error searching tickets: {e}")
            return []
    
    def get_ticket(self, ticket_key: str) -> Optional[Dict]:
        """
        Get details of a specific ticket.
        
        Args:
            ticket_key: Jira ticket key (e.g., 'PROJ-123')
            
        Returns:
            Ticket dictionary or None
        """
        if not self.jira:
            logger.error("Jira client not connected")
            return None
        
        try:
            issue = self.jira.issue(ticket_key)
            
            return {
                'key': issue.key,
                'id': issue.id,
                'summary': issue.fields.summary,
                'description': issue.fields.description,
                'status': str(issue.fields.status),
                'priority': str(issue.fields.priority) if issue.fields.priority else 'None',
                'assignee': str(issue.fields.assignee) if issue.fields.assignee else 'Unassigned',
                'reporter': str(issue.fields.reporter),
                'created': str(issue.fields.created),
                'updated': str(issue.fields.updated),
                'labels': issue.fields.labels,
                'url': f"{self.server}/browse/{issue.key}"
            }
            
        except JIRAError as e:
            logger.error(f"Failed to get ticket {ticket_key}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error getting ticket: {e}")
            return None
    
    def update_ticket(
        self,
        ticket_key: str,
        fields: Dict
    ) -> bool:
        """
        Update a Jira ticket.
        
        Args:
            ticket_key: Jira ticket key
            fields: Dict of fields to update
            
        Returns:
            True if successful, False otherwise
        """
        if not self.jira:
            logger.error("Jira client not connected")
            return False
        
        try:
            issue = self.jira.issue(ticket_key)
            issue.update(fields=fields)
            logger.info(f"Updated ticket {ticket_key}")
            return True
            
        except JIRAError as e:
            logger.error(f"Failed to update ticket {ticket_key}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error updating ticket: {e}")
            return False
    
    def add_comment(self, ticket_key: str, comment: str) -> bool:
        """
        Add a comment to a ticket.
        
        Args:
            ticket_key: Jira ticket key
            comment: Comment text
            
        Returns:
            True if successful, False otherwise
        """
        if not self.jira:
            logger.error("Jira client not connected")
            return False
        
        try:
            self.jira.add_comment(ticket_key, comment)
            logger.info(f"Added comment to ticket {ticket_key}")
            return True
            
        except JIRAError as e:
            logger.error(f"Failed to add comment to {ticket_key}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error adding comment: {e}")
            return False
    
    def get_projects(self) -> List[Dict]:
        """
        Get list of accessible projects.
        
        Returns:
            List of project dictionaries
        """
        if not self.jira:
            logger.error("Jira client not connected")
            return []
        
        try:
            projects = self.jira.projects()
            return [
                {
                    'key': proj.key,
                    'name': proj.name,
                    'id': proj.id
                }
                for proj in projects
            ]
            
        except JIRAError as e:
            logger.error(f"Failed to get projects: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error getting projects: {e}")
            return []

