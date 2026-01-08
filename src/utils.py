"""Utility functions for the Task Automation System."""

import logging
import os
from datetime import datetime
from pathlib import Path
import yaml
from dotenv import load_dotenv


def setup_logging(config_path: str = "config/config.yaml") -> logging.Logger:
    """
    Set up logging configuration.
    
    Args:
        config_path: Path to configuration YAML file
        
    Returns:
        Configured logger instance
    """
    # Load configuration
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    log_config = config['logging']
    
    # Create logs directory if it doesn't exist
    log_dir = Path(log_config['file']).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format=log_config['format'],
        handlers=[
            logging.FileHandler(log_config['file']),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)


def load_config(config_path: str = "config/config.yaml") -> dict:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to configuration YAML file
        
    Returns:
        Configuration dictionary
    """
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def load_env_vars() -> dict:
    """
    Load environment variables from .env file.
    
    Returns:
        Dictionary containing all required environment variables
    """
    load_dotenv()
    
    required_vars = [
        'CODA_API_TOKEN',
        'CODA_DOC_ID',
        'CODA_PROMPT_PAGE_ID',
        'CODA_TASKS_TABLE_ID',
        'OPENAI_API_KEY',
        'GMAIL_ADDRESS',
        'GMAIL_APP_PASSWORD',
        'RECIPIENT_EMAIL'
    ]
    
    env_vars = {}
    missing_vars = []
    
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing_vars.append(var)
        env_vars[var] = value
    
    if missing_vars:
        raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
    
    # Optional variables
    env_vars['OPENAI_MODEL'] = os.getenv('OPENAI_MODEL', 'gpt-4')
    env_vars['LOG_LEVEL'] = os.getenv('LOG_LEVEL', 'INFO')
    
    return env_vars


def get_today_date_string() -> str:
    """
    Get today's date in YYYY-MM-DD format.
    
    Returns:
        Date string
    """
    return datetime.now().strftime("%Y-%m-%d")


def get_previous_day_date_string() -> str:
    """
    Get previous day's date in YYYY-MM-DD format.
    
    Returns:
        Date string for yesterday
    """
    from datetime import timedelta
    yesterday = datetime.now() - timedelta(days=1)
    return yesterday.strftime("%Y-%m-%d")


def format_task_for_display(task: dict) -> str:
    """
    Format a single task dictionary for readable display.
    
    Args:
        task: Task dictionary with keys (name, description, time_taken, status, priority, remarks)
        
    Returns:
        Formatted task string
    """
    return f"""
Task: {task.get('name', 'N/A')}
Description: {task.get('description', 'N/A')}
Time Taken: {task.get('time_taken', 'N/A')}
Status: {task.get('status', 'N/A')}
Priority: {task.get('priority', 'N/A')}
Remarks: {task.get('remarks', 'N/A')}
    """.strip()


def validate_email(email: str) -> bool:
    """
    Basic email validation.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if valid, False otherwise
    """
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))
