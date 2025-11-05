from fastapi import FastAPI
import os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from google_auth import get_gmail_service  # Importing the Gmail service function

app = FastAPI()

@app.get("/")
def index():
    return {"message": "Agentic Email Automation Ready"}

@app.get("/fetch-emails")
def fetch_emails():
    # Get the Gmail service object
    service = get_gmail_service()

    # Fetch the latest 5 unread emails in the inbox
    results = service.users().messages().list(userId='me', labelIds=['INBOX'], maxResults=5).execute()

    # Get the details of each email (message)
    messages = results.get('messages', [])
    
    if not messages:
        return {"message": "No new emails found."}

    email_details = []

    # For each message, fetch more details
    for message in messages:
        msg = service.users().messages().get(userId='me', id=message['id']).execute()
        email_details.append({
            "id": msg['id'],
            "from": msg['payload']['headers'][0]['value'],
            "subject": msg['payload']['headers'][1]['value'],
            "snippet": msg['snippet']
        })
    
    return {"emails": email_details}
