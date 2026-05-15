from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

from groq import Groq
from app.config import GROQ_API_KEY, GROQ_MODEL


# =========================
# AI CLIENT
# =========================
client = Groq(api_key=GROQ_API_KEY)


# =========================
# GMAIL SERVICE
# =========================
def get_gmail_service():

    creds = Credentials.from_authorized_user_file(
        "token.json",
        ["https://www.googleapis.com/auth/gmail.readonly"]
    )

    return build("gmail", "v1", credentials=creds)


# =========================
# FETCH EMAILS
# =========================
def fetch_emails(max_results=5):

    service = get_gmail_service()

    results = service.users().messages().list(
        userId="me",
        maxResults=max_results
    ).execute()

    messages = results.get("messages", [])

    emails = []

    for msg in messages:

        data = service.users().messages().get(
            userId="me",
            id=msg["id"]
        ).execute()

        snippet = data.get("snippet", "")

        emails.append(snippet)

    return emails


# =========================
# AI SUMMARIZER + FILTER
# =========================
def process_email_text(email_text: str):

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": """
You are an email assistant.
1. Summarize email in 1 line
2. Decide if it is IMPORTANT or NOT IMPORTANT
Return format:
SUMMARY: ...
STATUS: IMPORTANT / NOT IMPORTANT
"""
            },
            {
                "role": "user",
                "content": email_text
            }
        ],
        temperature=0.3
    )

    return response.choices[0].message.content


# =========================
# MAIN EMAIL HANDLER (ALL-IN-ONE)
# =========================
def handle_email(user_input=None):

    emails = fetch_emails(max_results=5)

    important_emails = []

    for email in emails:

        result = process_email_text(email)

        # check if important
        if "IMPORTANT" in result.upper():

            important_emails.append({
                "email": email,
                "analysis": result
            })

    if not important_emails:
        return {
            "type": "email",
            "message": "No important emails found"
        }

    return {
        "type": "email",
        "important_emails": important_emails
    }