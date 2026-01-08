# Task Automation System

An automated task management system that integrates **Coda**, **OpenAI**, and **Gmail** to analyze daily tasks, generate intelligent recommendations, and send email summaries.

## 🎯 Features

- **Automated Task Analysis**: Reads your daily tasks from Coda and analyzes completion status
- **AI-Powered Recommendations**: Uses OpenAI to generate intelligent task recommendations
- **Email Notifications**: Sends beautifully formatted HTML email summaries via Gmail
- **Configurable Prompts**: Edit system prompts directly in Coda for customized AI behavior
- **Structured Task Management**: Maintains organized task data with priorities and status tracking

## 📋 Prerequisites

Before running this system, you need:

1. **Coda Account & API Token**
   - Create a Coda account at [coda.io](https://coda.io)
   - Generate an API token at [coda.io/account](https://coda.io/account)
   - Create a document with:
     - A dedicated page for the system prompt (editable)
     - A table with columns: Task Name, Description, Time Taken, Status, Priority, Remarks

2. **OpenAI API Key**
   - Sign up at [platform.openai.com](https://platform.openai.com)
   - Generate an API key from your account settings
   - Ensure you have credits available

3. **Gmail App Password**
   - Enable 2-Factor Authentication on your Gmail account
   - Generate an App Password (not your regular password)
   - Instructions: [Google Support](https://support.google.com/accounts/answer/185833)

## 🚀 Installation

### 1. Clone or Navigate to Project

```bash
cd "c:\Users\Chandan kumar\Documents\projects\ModelTesting"
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy the example environment file and fill in your credentials:

```bash
copy .env.example .env
```

Edit `.env` file with your actual credentials:

```env
# Coda API Configuration
CODA_API_TOKEN=your_actual_coda_token
CODA_DOC_ID=your_document_id
CODA_PROMPT_PAGE_ID=your_prompt_page_id
CODA_TASKS_TABLE_ID=your_tasks_table_id

# OpenAI API Configuration
OPENAI_API_KEY=your_actual_openai_key
OPENAI_MODEL=gpt-4

# Gmail SMTP Configuration
GMAIL_ADDRESS=your.email@gmail.com
GMAIL_APP_PASSWORD=your_app_password
RECIPIENT_EMAIL=recipient@example.com
```

### 4. Verify Configuration

The configuration file `config/config.yaml` contains application settings. Default values should work for most users.

## 💻 Usage

### Run Manually

Execute the main script:

```bash
python src\main.py
```

### Automated Scheduling

#### Windows Task Scheduler

1. Open Task Scheduler
2. Create New Task
3. **Trigger**: Daily at your preferred time (e.g., 6:00 PM)
4. **Action**: Start a program
   - Program: `python.exe`
   - Arguments: `c:\Users\Chandan kumar\Documents\projects\ModelTesting\src\main.py`
   - Start in: `c:\Users\Chandan kumar\Documents\projects\ModelTesting`

#### Python Scheduler (Alternative)

Create a `scheduler.py`:

```python
import schedule
import time
from src.main import main

# Run daily at 6 PM
schedule.every().day.at("18:00").do(main)

while True:
    schedule.run_pending()
    time.sleep(60)
```

Run with: `python scheduler.py`

## 📊 How It Works

```
1. Read Prompt → 2. Fetch Tasks → 3. Combine Data → 4. Send to OpenAI
        ↓
5. Receive Analysis ← 6. Create New Tasks ← 7. Post to Coda
        ↓
8. Format Email → 9. Send via Gmail → 10. Log Results
```

### Detailed Flow

1. **Read Prompt**: Fetches the editable system prompt from your Coda page
2. **Fetch Tasks**: Retrieves today's tasks with all details (name, description, time, status, priority, remarks)
3. **Combine Data**: Formats tasks into a structured text for AI processing
4. **Send to OpenAI**: Sends combined prompt and task data to GPT-4
5. **Receive Analysis**: AI analyzes completed/incomplete tasks and generates recommendations
6. **Create New Tasks**: Parses AI response into structured task format
7. **Post to Coda**: Creates a new daily page and posts recommended tasks
8. **Format Email**: Generates HTML email with task summary and AI insights
9. **Send via Gmail**: Delivers email to specified recipient
10. **Log Results**: Records all operations to `logs/app.log`

## 📁 Project Structure

```
ModelTesting/
├── config/
│   └── config.yaml          # Application configuration
├── src/
│   ├── __init__.py
│   ├── main.py              # Main orchestration script
│   ├── coda_api.py          # Coda API integration
│   ├── openai_api.py        # OpenAI API integration
│   ├── gmail_sender.py      # Gmail SMTP integration
│   └── utils.py             # Helper functions
├── logs/
│   └── app.log              # Application logs
├── .env                     # Environment variables (create from .env.example)
├── .env.example             # Environment template
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🛠️ Configuration

### config/config.yaml

```yaml
# API timeout and retry settings
api:
  timeout: 30
  retry_attempts: 3
  retry_delay: 2

# OpenAI parameters
openai:
  temperature: 0.7        # Creativity (0.0-1.0)
  max_tokens: 1500       # Response length

# Email settings
email:
  smtp_server: "smtp.gmail.com"
  smtp_port: 587
```

## 📝 Coda Setup

### Prompt Page Structure

Create a Coda page titled "Task Prompt" with content like:

```
Analyze the following daily tasks. For each task:
1. Identify completion status
2. Evaluate time management
3. Suggest improvements for tomorrow
4. Prioritize tasks based on importance

Provide actionable recommendations and focus on productivity optimization.
```

### Task Table Structure

| Column Name | Type | Description |
|------------|------|-------------|
| Task Name | Text | Brief task title |
| Description | Text | Detailed description |
| Time Taken | Text | Hours/minutes spent |
| Status | Select | Completed / In Progress / Not Started |
| Priority | Select | High / Medium / Low |
| Remarks | Text | Notes or blockers |

## 🔍 Troubleshooting

### Common Issues

**1. ModuleNotFoundError**
```bash
# Ensure dependencies are installed
pip install -r requirements.txt
```

**2. Coda API Token Invalid**
- Regenerate token at coda.io/account
- Ensure token has document access

**3. Gmail Authentication Failed**
- Use App Password, not regular password
- Enable 2FA first
- Check for typos in password

**4. OpenAI API Error**
- Verify API key is active
- Check billing/credits
- Ensure model name is correct (gpt-4 or gpt-3.5-turbo)

### Check Logs

View detailed logs:
```bash
type logs\app.log
```

## 🔐 Security Notes

- Never commit `.env` file to version control
- Keep API keys secure
- Use App Passwords, not regular passwords
- Regularly rotate credentials

## 📦 Dependencies

- `requests` - HTTP library for API calls
- `openai` - Official OpenAI Python library
- `python-dotenv` - Environment variable management
- `pyyaml` - YAML configuration parsing

## 🤝 Contributing

This is a personal automation system. Customize as needed for your workflow!

## 📄 License

MIT License - Feel free to use and modify

## 🆘 Support

Check logs in `logs/app.log` for detailed error messages. Most issues are related to:
1. Missing or incorrect API credentials
2. Coda document/table IDs
3. Network connectivity

---

**Made with ❤️ for automated productivity**
