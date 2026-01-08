"""
Test Script for Task Automation System.

This script tests all API connections before running the main automation.
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.utils import setup_logging, load_config, load_env_vars
from src.coda_api import CodaAPI
from src.openai_api import OpenAIAPI
from src.gmail_sender import GmailSender


def test_apis():
    """Test all API connections."""
    
    print("=" * 60)
    print("Task Automation System - API Connection Test")
    print("=" * 60)
    print()
    
    try:
        # Load configuration
        print("📋 Loading configuration...")
        config = load_config()
        env_vars = load_env_vars()
        print("✅ Configuration loaded successfully")
        print()
        
        # Test Coda API
        print("🔗 Testing Coda API connection...")
        coda = CodaAPI(
            api_token=env_vars['CODA_API_TOKEN'],
            doc_id=env_vars['CODA_DOC_ID'],
            prompt_page_id=env_vars['CODA_PROMPT_PAGE_ID'],
            tasks_table_id=env_vars['CODA_TASKS_TABLE_ID']
        )
        
        if coda.test_connection():
            print("✅ Coda API connection successful")
            
            # Try to read prompt
            try:
                prompt = coda.get_prompt()
                print(f"   - Retrieved prompt (length: {len(prompt)} characters)")
            except Exception as e:
                print(f"   ⚠️  Could not read prompt: {e}")
            
            # Try to read tasks
            try:
                tasks = coda.get_latest_tasks()
                print(f"   - Retrieved {len(tasks)} tasks")
            except Exception as e:
                print(f"   ⚠️  Could not read tasks: {e}")
        else:
            print("❌ Coda API connection failed")
        print()
        
        # Test OpenAI API
        print("🤖 Testing OpenAI API connection...")
        openai_client = OpenAIAPI(
            api_key=env_vars['OPENAI_API_KEY'],
            model=env_vars['OPENAI_MODEL']
        )
        
        if openai_client.test_connection():
            print("✅ OpenAI API connection successful")
            print(f"   - Using model: {env_vars['OPENAI_MODEL']}")
        else:
            print("❌ OpenAI API connection failed")
        print()
        
        # Test Gmail SMTP
        print("📧 Testing Gmail SMTP connection...")
        gmail = GmailSender(
            email=env_vars['GMAIL_ADDRESS'],
            app_password=env_vars['GMAIL_APP_PASSWORD'],
            smtp_server=config['email']['smtp_server'],
            smtp_port=config['email']['smtp_port']
        )
        
        if gmail.test_connection():
            print("✅ Gmail SMTP connection successful")
            print(f"   - Email: {env_vars['GMAIL_ADDRESS']}")
            print(f"   - Recipient: {env_vars['RECIPIENT_EMAIL']}")
        else:
            print("❌ Gmail SMTP connection failed")
        print()
        
        print("=" * 60)
        print("✅ All API connection tests completed!")
        print("=" * 60)
        print()
        print("Ready to run main automation with: python src\\main.py")
        
        return True
        
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("\nPlease ensure your .env file is properly configured.")
        print("Copy .env.example to .env and fill in your credentials.")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_apis()
    sys.exit(0 if success else 1)
