"""OpenAI API Integration Module."""

import logging
from typing import List, Dict
from openai import OpenAI


class OpenAIAPI:
    """Client for interacting with OpenAI API."""
    
    def __init__(self, api_key: str, model: str = "gpt-4"):
        """
        Initialize OpenAI API client.
        
        Args:
            api_key: OpenAI API key
            model: Model to use (default: gpt-4)
        """
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.logger = logging.getLogger(__name__)
    
    def format_task_data(self, tasks: List[Dict]) -> str:
        """
        Format task list into readable text for LLM processing.
        
        Args:
            tasks: List of task dictionaries
            
        Returns:
            Formatted task data as string with enhanced details
        """
        if not tasks:
            return "No tasks found for today."
        
        formatted = "Daily Task Data:\n\n"
        
        # Categorize tasks by status
        completed = [t for t in tasks if t.get('status', '').lower() in ['completed', '✅', 'done']]
        in_progress = [t for t in tasks if t.get('status', '').lower() in ['in progress', '⏳']]
        not_started = [t for t in tasks if t.get('status', '').lower() in ['not started', '❌']]
        
        if completed:
            formatted += "COMPLETED TASKS ✅:\n" + ("-" * 50) + "\n"
            for i, task in enumerate(completed, 1):
                formatted += f"{i}. {task.get('name', 'N/A')}\n"
                formatted += f"   Description: {task.get('description', 'N/A')}\n"
                formatted += f"   Allocated Time: {task.get('allocated_time', 'N/A')} hrs\n"
                formatted += f"   Actual Time: {task.get('actual_time', 'N/A')} hrs\n"
                formatted += f"   Priority: {task.get('priority', 'N/A')}\n"
                formatted += f"   Source: {task.get('source', 'N/A')}\n"
                if task.get('confidence_score'):
                    formatted += f"   Confidence: {task.get('confidence_score')}%\n"
                if task.get('remarks'):
                    formatted += f"   Remarks: {task.get('remarks')}\n"
                formatted += "\n"
        
        if in_progress:
            formatted += "\nIN PROGRESS TASKS ⏳:\n" + ("-" * 50) + "\n"
            for i, task in enumerate(in_progress, 1):
                formatted += f"{i}. {task.get('name', 'N/A')}\n"
                formatted += f"   Description: {task.get('description', 'N/A')}\n"
                formatted += f"   Allocated Time: {task.get('allocated_time', 'N/A')} hrs\n"
                formatted += f"   Actual Time: {task.get('actual_time', 'N/A')} hrs\n"
                formatted += f"   Priority: {task.get('priority', 'N/A')}\n"
                formatted += f"   Source: {task.get('source', 'N/A')}\n"
                if task.get('confidence_score'):
                    formatted += f"   Confidence: {task.get('confidence_score')}%\n"
                if task.get('remarks'):
                    formatted += f"   Remarks: {task.get('remarks')}\n"
                formatted += "\n"
        
        if not_started:
            formatted += "\nNOT STARTED TASKS ❌:\n" + ("-" * 50) + "\n"
            for i, task in enumerate(not_started, 1):
                formatted += f"{i}. {task.get('name', 'N/A')}\n"
                formatted += f"   Description: {task.get('description', 'N/A')}\n"
                formatted += f"   Allocated Time: {task.get('allocated_time', 'N/A')} hrs\n"
                formatted += f"   Priority: {task.get('priority', 'N/A')}\n"
                formatted += f"   Source: {task.get('source', 'N/A')}\n"
                if task.get('remarks'):
                    formatted += f"   Remarks: {task.get('remarks')}\n"
                formatted += "\n"
        
        return formatted
    
    def analyze_tasks(self, system_prompt: str, task_data: str, temperature: float = 0.7, max_tokens: int = 1500) -> str:
        """
        Send task data to OpenAI for analysis and recommendations.
        
        Args:
            system_prompt: System prompt from Coda
            task_data: Formatted task data string
            temperature: OpenAI temperature parameter
            max_tokens: Maximum tokens in response
            
        Returns:
            AI-generated analysis and recommendations
            
        Raises:
            Exception: If API request fails
        """
        try:
            self.logger.info("Sending task data to OpenAI for analysis")
            
            # Enhanced system prompt requesting JSON output
            enhanced_system_prompt = f"""{system_prompt}

IMPORTANT: Respond in the following JSON format:
{{
  "tasks": [
    {{
      "task_name": "Task title",
      "description": "Detailed description",
      "allocated_time": 2.5,
      "priority": "High" | "Medium" | "Low",
      "source": "Previous Day" | "Current Priority" | "Long-Term Carry Forward",
      "confidence_score": 0-100,
      "remarks": "Context or notes"
    }}
  ],
  "summary": "Brief summary of today's plan",
  "insights": "Key insights from previous day's performance"
}}

When analyzing tasks:
- For COMPLETED tasks: Suggest follow-up tasks
- For IN PROGRESS tasks: Carry forward with remaining time
- For NOT STARTED tasks: Decide to carry forward or drop to backlog
- Set "source" based on origin:
  * "Previous Day" = task from yesterday
  * "Current Priority" = new urgent task
  * "Long-Term Carry Forward" = backlog item
- Confidence score based on task clarity and complexity
"""
            
            # Construct the messages
            messages = [
                {
                    "role": "system",
                    "content": enhanced_system_prompt
                },
                {
                    "role": "user",
                    "content": task_data
                }
            ]
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # Extract response text
            ai_response = response.choices[0].message.content
            
            self.logger.info("Successfully received analysis from OpenAI")
            self.logger.debug(f"AI Response length: {len(ai_response)} characters")
            
            return ai_response
            
        except Exception as e:
            self.logger.error(f"Failed to get analysis from OpenAI: {e}")
            raise
    
    def parse_llm_response(self, response: str) -> List[Dict]:
        """
        Parse LLM response to extract structured task recommendations.
        
        Attempts to extract JSON from the response. Falls back to text parsing.
        
        Args:
            response: AI-generated response text
            
        Returns:
            List of task dictionaries with enhanced structure
        """
        import json
        import re
        
        self.logger.info("Parsing LLM response for task extraction")
        
        # Try to find JSON in the response
        json_match = re.search(r'\{[\s\S]*"tasks"[\s\S]*\}', response)
        
        if json_match:
            try:
                json_str = json_match.group(0)
                data = json.loads(json_str)
                tasks_list = data.get('tasks', data.get('tasks_for_today', []))
                
                if tasks_list:
                    self.logger.info(f"Successfully parsed {len(tasks_list)} tasks from JSON")
                    return [self._normalize_task(task) for task in tasks_list]
            except json.JSONDecodeError as e:
                self.logger.warning(f"Failed to parse JSON: {e}")
        
        # Fallback: wrap entire response as a single task
        self.logger.warning("No JSON found, wrapping response as single task")
        return [{
            'name': 'AI-Generated Task Plan',
            'description': response[:500],  # Truncate if too long
            'allocated_time': 0,
            'actual_time': '',
            'status': 'Not Started',
            'priority': 'High',
            'source': 'Current Priority',
            'confidence_score': 70,
            'remarks': 'Generated by AI - Full response in description'
        }]
    
    def _normalize_task(self, task: Dict) -> Dict:
        """
        Normalize task dictionary to match expected structure.
        
        Args:
            task: Raw task dictionary from LLM
            
        Returns:
            Normalized task dictionary
        """
        return {
            'name': task.get('task_name', task.get('name', 'Untitled Task')),
            'description': task.get('description', task.get('desc', '')),
            'allocated_time': float(task.get('allocated_time', task.get('time', task.get('hours', 0)))),
            'actual_time': '',  # Always empty for new tasks
            'status': 'Not Started',  # New tasks always start as not started
            'priority': task.get('priority', 'Medium'),
            'source': task.get('source', 'Current Priority'),
            'confidence_score': int(task.get('confidence_score', task.get('confidence', 70))),
            'remarks': task.get('remarks', task.get('notes', ''))
        }
    
    def generate_structured_tasks(self, system_prompt: str, task_data: str) -> List[Dict]:
        """
        Generate structured task recommendations using OpenAI.
        
        This method uses a more structured prompt to get parseable task data.
        
        Args:
            system_prompt: Base system prompt
            task_data: Formatted task data
            
        Returns:
            List of structured task dictionaries
        """
        try:
            self.logger.info("Generating structured tasks from OpenAI")
            
            # Enhanced prompt for structured output
            enhanced_prompt = f"""{system_prompt}

Based on the task data provided, generate a list of recommended tasks for tomorrow.
For each task, provide:
- A clear task name
- Detailed description
- Estimated time needed
- Suggested priority (High/Medium/Low)
- Any relevant remarks

Format your response as a clear, structured list."""
            
            messages = [
                {"role": "system", "content": enhanced_prompt},
                {"role": "user", "content": task_data}
            ]
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=1500
            )
            
            ai_response = response.choices[0].message.content
            
            # Parse the response (basic implementation)
            # In production, consider using JSON mode or function calling
            tasks = self.parse_llm_response(ai_response)
            
            self.logger.info(f"Generated {len(tasks)} structured tasks")
            return tasks
            
        except Exception as e:
            self.logger.error(f"Failed to generate structured tasks: {e}")
            raise
    
    def test_connection(self) -> bool:
        """
        Test the OpenAI API connection.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            # Simple test with minimal token usage
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "test"}],
                max_tokens=5
            )
            self.logger.info("OpenAI API connection test successful")
            return True
        except Exception as e:
            self.logger.error(f"OpenAI API connection test failed: {e}")
            return False
