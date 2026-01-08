"""Gmail SMTP Integration Module."""

import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List
from datetime import datetime


class GmailSender:
    """Client for sending emails via Gmail SMTP."""
    
    def __init__(self, email: str, app_password: str, smtp_server: str = "smtp.gmail.com", smtp_port: int = 587):
        """
        Initialize Gmail SMTP client.
        
        Args:
            email: Gmail address
            app_password: Gmail app-specific password (not regular password)
            smtp_server: SMTP server address
            smtp_port: SMTP server port
        """
        self.email = email
        self.app_password = app_password
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.logger = logging.getLogger(__name__)
    
    def format_email_content(self, task_summary: List[Dict], ai_insights: str, date: str = None) -> str:
        """
        Format email content with task summary and AI insights.
        
        Args:
            task_summary: List of task dictionaries from today
            ai_insights: AI-generated insights and recommendations
            date: Date string (defaults to today)
            
        Returns:
            HTML-formatted email body
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        # Separate completed and incomplete tasks
        completed = [t for t in task_summary if t.get('status', '').lower() in ['completed', '✅', 'done']]
        incomplete = [t for t in task_summary if t.get('status', '').lower() not in ['completed', '✅', 'done']]
        
        # Calculate time tracking stats
        total_allocated = sum(float(t.get('allocated_time', 0) or 0) for t in task_summary if t.get('allocated_time'))
        total_actual = sum(float(t.get('actual_time', 0) or 0) for t in task_summary if t.get('actual_time'))
        
        # Build HTML email
        html = f"""
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                }}
                h1 {{
                    color: #2c3e50;
                    border-bottom: 3px solid #3498db;
                    padding-bottom: 10px;
                }}
                h2 {{
                    color: #34495e;
                    margin-top: 20px;
                }}
                .task {{
                    background: #f8f9fa;
                    padding: 10px;
                    margin: 10px 0;
                    border-left: 4px solid #3498db;
                    border-radius: 4px;
                }}
                .task-name {{
                    font-weight: bold;
                    color: #2980b9;
                }}
                .completed {{
                    border-left-color: #27ae60;
                }}
                .incomplete {{
                    border-left-color: #e74c3c;
                }}
                .insights {{
                    background: #fff3cd;
                    padding: 15px;
                    border-left: 4px solid #ffc107;
                    margin: 20px 0;
                    border-radius: 4px;
                }}
                .footer {{
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #ddd;
                    color: #777;
                    font-size: 0.9em;
                }}
            </style>
        </head>
        <body>
            <h1>📊 Daily Task Summary - {date}</h1>
            
            <h2>✅ Completed Tasks ({len(completed)})</h2>
        """
        
        if completed:
            for task in completed:
                html += f"""
                <div class="task completed">
                    <div class="task-name">{task.get('name', 'N/A')}</div>
                    <div><strong>Description:</strong> {task.get('description', 'N/A')}</div>
                    <div><strong>Time Taken:</strong> {task.get('time_taken', 'N/A')}</div>
                    <div><strong>Priority:</strong> {task.get('priority', 'N/A')}</div>
                    {f"<div><strong>Remarks:</strong> {task.get('remarks', '')}</div>" if task.get('remarks') else ''}
                </div>
                """
        else:
            html += "<p>No tasks completed today.</p>"
        
        html += f"""
            <h2>⏳ Incomplete Tasks ({len(incomplete)})</h2>
        """
        
        if incomplete:
            for task in incomplete:
                # Add visual indicator for backlog items
                source_badge = ''
                if task.get('source') == 'Long-Term Carry Forward':
                    source_badge = '<span style="background: #e74c3c; color: white; padding: 2px 6px; border-radius: 3px; font-size: 0.85em;">BACKLOG</span> '
                elif task.get('source') == 'Previous Day':
                    source_badge = '<span style="background: #f39c12; color: white; padding: 2px 6px; border-radius: 3px; font-size: 0.85em;">CARRY FORWARD</span> '
                
                html += f"""
                <div class="task incomplete">
                    <div class="task-name">{source_badge}{task.get('name', 'N/A')}</div>
                    <div><strong>Description:</strong> {task.get('description', 'N/A')}</div>
                    <div><strong>Status:</strong> {task.get('status', 'N/A')}</div>
                    <div><strong>Priority:</strong> {task.get('priority', 'N/A')}</div>
                    {f"<div><strong>Source:</strong> {task.get('source', 'N/A')}</div>" if task.get('source') else ''}
                    {f"<div><strong>Allocated Time:</strong> {task.get('allocated_time', 'N/A')} hrs</div>" if task.get('allocated_time') else ''}
                    {f"<div><strong>Remarks:</strong> {task.get('remarks', '')}</div>" if task.get('remarks') else ''}
                </div>
                """
        else:
            html += "<p>All tasks completed! 🎉</p>"
        
        html += f"""
            <h2>🤖 AI Insights & Recommendations</h2>
            <div class="insights">
                {ai_insights.replace(chr(10), '<br>')}
            </div>
            
            <div class="footer">
                <p>This is an automated email from your Task Automation System.</p>
                <p>Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def send_email(self, subject: str, body: str, recipient: str, is_html: bool = True) -> bool:
        """
        Send email via Gmail SMTP.
        
        Args:
            subject: Email subject
            body: Email body (HTML or plain text)
            recipient: Recipient email address
            is_html: Whether body is HTML formatted
            
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            self.logger.info(f"Preparing to send email to {recipient}")
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.email
            msg['To'] = recipient
            msg['Subject'] = subject
            
            # Attach body
            if is_html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            # Connect to SMTP server
            self.logger.debug(f"Connecting to SMTP server: {self.smtp_server}:{self.smtp_port}")
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()  # Enable TLS
                server.login(self.email, self.app_password)
                server.send_message(msg)
            
            self.logger.info(f"Email sent successfully to {recipient}")
            return True
            
        except smtplib.SMTPException as e:
            self.logger.error(f"SMTP error while sending email: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Failed to send email: {e}")
            return False
    
    def send_task_summary(self, task_summary: List[Dict], ai_insights: str, recipient: str) -> bool:
        """
        Send daily task summary email.
        
        Args:
            task_summary: List of task dictionaries
            ai_insights: AI-generated insights
            recipient: Recipient email address
            
        Returns:
            True if email sent successfully, False otherwise
        """
        date = datetime.now().strftime("%Y-%m-%d")
        subject = f"Daily Task Summary - {date}"
        body = self.format_email_content(task_summary, ai_insights, date)
        
        return self.send_email(subject, body, recipient, is_html=True)
    
    def test_connection(self) -> bool:
        """
        Test the Gmail SMTP connection.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=10) as server:
                server.starttls()
                server.login(self.email, self.app_password)
            self.logger.info("Gmail SMTP connection test successful")
            return True
        except Exception as e:
            self.logger.error(f"Gmail SMTP connection test failed: {e}")
            return False
