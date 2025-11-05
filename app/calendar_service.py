import os
import pickle
import google.auth.transport.requests
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Define the required scopes for Google Calendar
SCOPES = ['https://www.googleapis.com/auth/calendar']

def get_calendar_service():
    creds = None
    token_path = os.path.join('app', 'calendar_token.json')
    creds_path = os.path.join('app', 'credentials.json')

    # Check if token.json exists (if credentials are already saved)
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)

    # If no valid credentials, initiate login flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(google.auth.transport.requests.Request())  # Refresh expired token
        else:
            flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
            creds = flow.run_local_server(port=0)  # Runs the local server for Google login flow

        # Save the credentials for next time
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)

    # Build the Calendar service object
    service = build('calendar', 'v3', credentials=creds)
    return service
