"""
PURE EMAIL TOOL
Sirf email-related kaam, kuch decision nahi
"""

from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
import os

def get_gmail_service():
    """Get Gmail service"""
    if not os.path.exists("token.json"):
        return None
    creds = Credentials.from_authorized_user_file("token.json", 
        ["https://www.googleapis.com/auth/gmail.readonly"])
    return build("gmail", "v1", credentials=creds)

def handle_email(user_input: str):
    """Handle email operations"""
    service = get_gmail_service()
    if not service:
        return "⚠️ Gmail not authenticated. Run auth.py first"
    
    try:
        results = service.users().messages().list(userId="me", maxResults=3).execute()
        messages = results.get("messages", [])
        
        if not messages:
            return "📧 No emails found"
        
        emails = []
        for msg in messages[:3]:
            data = service.users().messages().get(userId="me", id=msg["id"]).execute()
            emails.append(data.get("snippet", "No content"))
        
        return f"📧 Recent emails:\n" + "\n".join([f"• {e[:100]}..." for e in emails])
    
    except Exception as e:
        return f"❌ Email error: {str(e)}"