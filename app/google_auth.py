# app/google_auth.py
import os
import pickle
import logging
from datetime import datetime, timedelta
from typing import Optional

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import Error

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Define scopes needed for the application
SCOPES = [
    'https://www.googleapis.com/auth/gmail.modify',  # Read, send, and manage emails
    'https://www.googleapis.com/auth/calendar.events',  # Manage calendar events
    'https://www.googleapis.com/auth/calendar.readonly'  # Read calendar events
]

class GoogleAuthManager:
    def __init__(self):
        self.token_path = os.path.join('app', 'token.json')
        self.creds_path = os.path.join('app', 'credentials.json')
        self._credentials: Optional[Credentials] = None
        self.last_refresh: Optional[datetime] = None

def get_gmail_service():
    creds = None
    token_path = os.path.join(os.path.dirname(__file__), 'token.json')
    creds_path = os.path.join(os.path.dirname(__file__), 'credentials.json')

    # Check if token.json exists (credentials already saved)
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)

    # If no valid credentials, initiate login flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())  # Refresh expired token
        else:
            flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
            creds = flow.run_local_server(port=0)

        # Save the credentials for next time
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)

    # Build Gmail service object
    service = build('gmail', 'v1', credentials=creds)
    return service
