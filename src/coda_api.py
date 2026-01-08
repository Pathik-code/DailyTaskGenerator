"""Coda API Integration Module."""

import requests
import logging
from typing import Dict, List, Optional


class CodaAPI:
    """Client for interacting with Coda API."""
    
    def __init__(self, api_token: str, doc_id: str, prompt_page_id: str, tasks_table_id: str):
        """
        Initialize Coda API client.
        
        Args:
            api_token: Coda API token for authentication
            doc_id: Coda document ID
            prompt_page_id: Page ID containing the prompt
            tasks_table_id: Table ID for tasks data
        """
        self.api_token = api_token
        self.doc_id = doc_id
        self.prompt_page_id = prompt_page_id
        self.tasks_table_id = tasks_table_id
        self.base_url = "https://coda.io/apis/v1"
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json"
        }
        self.logger = logging.getLogger(__name__)
    
    def get_prompt(self) -> str:
        """
        Read the prompt text from the dedicated Coda page.
        
        Returns:
            Prompt text as string
            
        Raises:
            requests.RequestException: If API request fails
        """
        try:
            url = f"{self.base_url}/docs/{self.doc_id}/pages/{self.prompt_page_id}"
            self.logger.info(f"Fetching prompt from Coda page: {self.prompt_page_id}")
            
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            page_data = response.json()
            # The content is in the 'contentText' or 'subtitle' field
            prompt_text = page_data.get('contentText', '') or page_data.get('subtitle', '')
            
            if not prompt_text:
                self.logger.warning("No prompt text found in page")
                return "Analyze the daily tasks and provide recommendations."
            
            self.logger.info("Successfully retrieved prompt from Coda")
            return prompt_text
            
        except requests.RequestException as e:
            self.logger.error(f"Failed to fetch prompt from Coda: {e}")
            raise
    
    def get_latest_tasks(self) -> List[Dict]:
        """
        Retrieve the latest daily tasks from Coda table.
        
        Returns:
            List of task dictionaries with columns:
            - Task Name
            - Description
            - Time Taken
            - Status
            - Priority
            - Remarks
            
        Raises:
            requests.RequestException: If API request fails
        """
        try:
            url = f"{self.base_url}/docs/{self.doc_id}/tables/{self.tasks_table_id}/rows"
            self.logger.info(f"Fetching latest tasks from Coda table: {self.tasks_table_id}")
            
            # Get rows, sorted by most recent
            params = {
                "sortBy": "natural",
                "useColumnNames": "true",
                "limit": 100
            }
            
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            rows = data.get('items', [])
            
            tasks = []
            for row in rows:
                values = row.get('values', {})
                
                task = {
                    'date': values.get('Date', ''),
                    'name': values.get('Task Name', 'Untitled Task'),
                    'description': values.get('Description', ''),
                    'allocated_time': values.get('Allocated Time (hrs)', '') or values.get('Time Taken', ''),
                    'actual_time': values.get('Actual Time (hrs)', ''),
                    'status': values.get('Status', ''),
                    'priority': values.get('Priority', ''),
                    'source': values.get('Source', ''),
                    'confidence_score': values.get('Confidence Score', ''),
                    'remarks': values.get('Remarks', '')
                }
                tasks.append(task)
            
            self.logger.info(f"Successfully retrieved {len(tasks)} tasks from Coda")
            return tasks
            
        except requests.RequestException as e:
            self.logger.error(f"Failed to fetch tasks from Coda: {e}")
            raise
    
    def find_page_by_name(self, page_name: str) -> Optional[Dict]:
        """
        Find a page by its name.
        
        Args:
            page_name: Name of the page to find (e.g., "2026-01-07 Tasks")
            
        Returns:
            Page data dictionary if found, None otherwise
        """
        try:
            url = f"{self.base_url}/docs/{self.doc_id}/pages"
            self.logger.info(f"Searching for page: {page_name}")
            
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            pages = data.get('items', [])
            
            # Search for page with matching name
            for page in pages:
                if page.get('name') == page_name:
                    self.logger.info(f"Found page: {page_name} with ID: {page.get('id')}")
                    return page
            
            self.logger.info(f"Page not found: {page_name}")
            return None
            
        except requests.RequestException as e:
            self.logger.error(f"Failed to search for page: {e}")
            return None
    
    def get_table_from_page(self, page_id: str) -> Optional[str]:
        """
        Get the table ID from a specific page.
        
        Args:
            page_id: Page ID to search for tables
            
        Returns:
            Table ID if found, None otherwise
        """
        try:
            url = f"{self.base_url}/docs/{self.doc_id}/pages/{page_id}/tables"
            self.logger.info(f"Getting tables from page: {page_id}")
            
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            tables = data.get('items', [])
            
            if tables:
                table_id = tables[0].get('id')
                self.logger.info(f"Found table in page: {table_id}")
                return table_id
            
            self.logger.warning(f"No tables found in page: {page_id}")
            return None
            
        except requests.RequestException as e:
            self.logger.error(f"Failed to get tables from page: {e}")
            return None
    
    def get_tasks_from_page(self, page_name: str) -> Optional[List[Dict]]:
        """
        Get tasks from a specific page by its name.
        
        Args:
            page_name: Name of the page (e.g., "2026-01-07 Tasks")
            
        Returns:
            List of task dictionaries if page exists, None otherwise
        """
        try:
            # Find the page
            page = self.find_page_by_name(page_name)
            if not page:
                return None
            
            # Get table from the page
            page_id = page.get('id')
            table_id = self.get_table_from_page(page_id)
            
            if not table_id:
                self.logger.warning(f"No table found in page: {page_name}")
                return None
            
            # Get tasks from the table
            url = f"{self.base_url}/docs/{self.doc_id}/tables/{table_id}/rows"
            params = {
                "sortBy": "natural",
                "useColumnNames": "true",
                "limit": 100
            }
            
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            rows = data.get('items', [])
            
            tasks = []
            for row in rows:
                values = row.get('values', {})
                task = {
                    'date': values.get('Date', ''),
                    'name': values.get('Task Name', 'Untitled Task'),
                    'description': values.get('Description', ''),
                    'allocated_time': values.get('Allocated Time (hrs)', ''),
                    'actual_time': values.get('Actual Time (hrs)', ''),
                    'status': values.get('Status', ''),
                    'priority': values.get('Priority', ''),
                    'source': values.get('Source', ''),
                    'confidence_score': values.get('Confidence Score', ''),
                    'remarks': values.get('Remarks', '')
                }
                tasks.append(task)
            
            self.logger.info(f"Retrieved {len(tasks)} tasks from page: {page_name}")
            return tasks
            
        except requests.RequestException as e:
            self.logger.error(f"Failed to get tasks from page: {e}")
            return None
    
    def create_daily_task_page(self, page_name: str, parent_page_id: Optional[str] = None) -> Dict:
        """
        Create a new daily task page in Coda.
        
        Args:
            page_name: Name for the new page (e.g., "2026-01-08 Tasks")
            parent_page_id: Optional parent page ID for creating subpage
            
        Returns:
            Created page data dictionary
            
        Raises:
            requests.RequestException: If API request fails
        """
        try:
            url = f"{self.base_url}/docs/{self.doc_id}/pages"
            self.logger.info(f"Creating new daily task page: {page_name}")
            
            payload = {
                "name": page_name,
                "subtitle": f"Daily tasks for {page_name.split()[0]}"
            }
            
            if parent_page_id:
                payload["parentPageId"] = parent_page_id
            
            response = requests.post(url, headers=self.headers, json=payload, timeout=30)
            response.raise_for_status()
            
            page_data = response.json()
            self.logger.info(f"Successfully created page with ID: {page_data.get('id')}")
            return page_data
            
        except requests.RequestException as e:
            self.logger.error(f"Failed to create daily task page: {e}")
            raise
    
    def post_tasks(self, table_id: str, tasks: List[Dict]) -> Dict:
        """
        Post new tasks to a Coda table.
        
        Args:
            table_id: Target table ID
            tasks: List of task dictionaries containing:
                - name: Task name
                - description: Task description
                - time_taken: Estimated/actual time
                - status: Task status
                - priority: Task priority
                - remarks: Additional notes
                
        Returns:
            API response data
            
        Raises:
            requests.RequestException: If API request fails
        """
        try:
            url = f"{self.base_url}/docs/{self.doc_id}/tables/{table_id}/rows"
            self.logger.info(f"Posting {len(tasks)} tasks to Coda table: {table_id}")
            
            # Get today's date
            from datetime import datetime
            today = datetime.now().strftime("%Y-%m-%d")
            
            # Format tasks for Coda API
            rows = []
            for task in tasks:
                row = {
                    "cells": [
                        {"column": "Date", "value": task.get('date', today)},
                        {"column": "Task Name", "value": task.get('name', '')},
                        {"column": "Description", "value": task.get('description', '')},
                        {"column": "Allocated Time (hrs)", "value": task.get('allocated_time', 0)},
                        {"column": "Actual Time (hrs)", "value": task.get('actual_time', '')},
                        {"column": "Status", "value": task.get('status', 'Not Started')},
                        {"column": "Priority", "value": task.get('priority', 'Medium')},
                        {"column": "Source", "value": task.get('source', 'Current Priority')},
                        {"column": "Confidence Score", "value": task.get('confidence_score', 70)},
                        {"column": "Remarks", "value": task.get('remarks', '')}
                    ]
                }
                rows.append(row)
            
            payload = {"rows": rows}
            
            response = requests.post(url, headers=self.headers, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            self.logger.info(f"Successfully posted tasks to Coda")
            return result
            
        except requests.RequestException as e:
            self.logger.error(f"Failed to post tasks to Coda: {e}")
            raise
    
    def test_connection(self) -> bool:
        """
        Test the Coda API connection.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            url = f"{self.base_url}/docs/{self.doc_id}"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            self.logger.info("Coda API connection test successful")
            return True
        except requests.RequestException as e:
            self.logger.error(f"Coda API connection test failed: {e}")
            return False
