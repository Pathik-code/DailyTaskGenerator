"""
Main Orchestration Script for Task Automation System.

This script coordinates the entire workflow:
1. Read prompt and tasks from Coda
2. Process with OpenAI
3. Create new task file
4. Send email notification via Gmail
"""

import sys
import logging
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent))

from utils import setup_logging, load_config, load_env_vars, get_today_date_string, get_previous_day_date_string
from coda_api import CodaAPI
from openai_api import OpenAIAPI
from gmail_sender import GmailSender


def main():
    """Main execution function."""
    
    # Setup logging
    logger = setup_logging()
    logger.info("=" * 60)
    logger.info("Starting Task Automation System")
    logger.info("=" * 60)
    
    try:
        # Load configuration
        logger.info("Loading configuration...")
        config = load_config()
        env_vars = load_env_vars()
        
        # Initialize API clients
        logger.info("Initializing API clients...")
        
        coda = CodaAPI(
            api_token=env_vars['CODA_API_TOKEN'],
            doc_id=env_vars['CODA_DOC_ID'],
            prompt_page_id=env_vars['CODA_PROMPT_PAGE_ID'],
            tasks_table_id=env_vars['CODA_TASKS_TABLE_ID']
        )
        
        openai_client = OpenAIAPI(
            api_key=env_vars['OPENAI_API_KEY'],
            model=env_vars['OPENAI_MODEL']
        )
        
        gmail = GmailSender(
            email=env_vars['GMAIL_ADDRESS'],
            app_password=env_vars['GMAIL_APP_PASSWORD'],
            smtp_server=config['email']['smtp_server'],
            smtp_port=config['email']['smtp_port']
        )
        
        # Test connections
        logger.info("Testing API connections...")
        if not coda.test_connection():
            raise Exception("Coda API connection failed")
        if not openai_client.test_connection():
            raise Exception("OpenAI API connection failed")
        if not gmail.test_connection():
            raise Exception("Gmail SMTP connection failed")
        
        logger.info("All API connections successful!")
        
        # Step 1: Read prompt from Coda
        logger.info("Step 1: Reading prompt from Coda...")
        system_prompt = coda.get_prompt()
        logger.info(f"Prompt retrieved (length: {len(system_prompt)} characters)")
        
        # Step 2: Check for previous day's page and read tasks if exists
        previous_day = get_previous_day_date_string()
        previous_page_name = f"{previous_day} Tasks"
        
        logger.info(f"Step 2: Checking if previous day's page exists: {previous_page_name}")
        previous_tasks = coda.get_tasks_from_page(previous_page_name)
        
        if previous_tasks:
            logger.info(f"✓ Found previous day's page with {len(previous_tasks)} tasks")
            latest_tasks = previous_tasks
            has_previous_data = True
        else:
            logger.info("✗ No previous day's page found - will create tasks from prompt only")
            latest_tasks = []
            has_previous_data = False
        
        # Step 3: Format data for LLM
        logger.info("Step 3: Formatting data for OpenAI...")
        
        if has_previous_data:
            # Include previous tasks in the prompt
            formatted_data = openai_client.format_task_data(latest_tasks)
            logger.info("Including previous day's task data in prompt")
        else:
            # No previous data, create initial tasks
            formatted_data = "No previous task data available. Please create a new set of daily tasks based on the system prompt."
            logger.info("No previous data - asking AI to create initial tasks")
        
        # Step 4: Send to OpenAI for analysis/generation
        logger.info("Step 4: Sending data to OpenAI...")
        ai_response = openai_client.analyze_tasks(
            system_prompt=system_prompt,
            task_data=formatted_data,
            temperature=config['openai']['temperature'],
            max_tokens=config['openai']['max_tokens']
        )
        logger.info("Received AI response")
        logger.debug(f"AI Response: {ai_response[:200]}...")
        
        # Step 5: Parse AI recommendations
        logger.info("Step 5: Parsing AI recommendations...")
        new_tasks = openai_client.parse_llm_response(ai_response)
        logger.info(f"Generated {len(new_tasks)} new task recommendations")
        
        # Step 6: Create new daily page in Coda
        today = get_today_date_string()
        page_name = f"{today} Tasks"
        
        logger.info(f"Step 6: Creating new daily task page: {page_name}")
        new_page_id = None
        try:
            new_page = coda.create_daily_task_page(page_name)
            new_page_id = new_page.get('id')
            logger.info(f"Created page with ID: {new_page_id}")
        except Exception as e:
            logger.warning(f"Could not create new page (may already exist): {e}")
        
        # Step 7: Get table ID for the new page or use default
        logger.info("Step 7: Getting table for new page...")
        target_table_id = None
        
        if new_page_id:
            # Try to get table from the newly created page
            target_table_id = coda.get_table_from_page(new_page_id)
        
        if not target_table_id:
            # Fall back to the default table ID
            target_table_id = env_vars['CODA_TASKS_TABLE_ID']
            logger.info(f"Using default table ID: {target_table_id}")
        else:
            logger.info(f"Using table from new page: {target_table_id}")
        
        # Step 8: Post new tasks to Coda
        logger.info("Step 8: Posting new tasks to Coda...")
        try:
            coda.post_tasks(target_table_id, new_tasks)
            logger.info("Successfully posted tasks to Coda")
        except Exception as e:
            logger.error(f"Failed to post tasks to Coda: {e}")
            # Continue to email even if Coda posting fails
        
        # Step 9: Format email
        logger.info("Step 9: Formatting email content...")
        
        # Use previous tasks for email summary if available, otherwise use empty list
        email_task_summary = latest_tasks if has_previous_data else []
        
        email_body = gmail.format_email_content(
            task_summary=email_task_summary,
            ai_insights=ai_response,
            date=today
        )
        
        # Step 10: Send email notification
        logger.info("Step 10: Sending email notification...")
        email_sent = gmail.send_email(
            subject=f"Daily Task Summary - {today}",
            body=email_body,
            recipient=env_vars['RECIPIENT_EMAIL'],
            is_html=True
        )
        
        if email_sent:
            logger.info(f"Email sent successfully to {env_vars['RECIPIENT_EMAIL']}")
        else:
            logger.error("Failed to send email")
        
        # Step 11: Log completion
        logger.info("=" * 60)
        logger.info("Task automation completed successfully!")
        logger.info(f"Summary:")
        logger.info(f"  - Previous day's data: {'Found' if has_previous_data else 'Not found'}")
        logger.info(f"  - Tasks analyzed: {len(latest_tasks) if has_previous_data else 0}")
        logger.info(f"  - New tasks generated: {len(new_tasks)}")
        logger.info(f"  - New page created: {page_name}")
        logger.info(f"  - Email sent: {'Yes' if email_sent else 'No'}")
        logger.info("=" * 60)
        
        return 0
        
    except Exception as e:
        logger.error("=" * 60)
        logger.error(f"ERROR: Task automation failed!")
        logger.error(f"Error details: {e}")
        logger.error("=" * 60)
        import traceback
        logger.error(traceback.format_exc())
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
