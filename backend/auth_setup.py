"""One-time auth setup to create a Gmail API token for the backend.

Run this locally after placing your OAuth client credentials at
`backend/app/credentials.json`.

It will open a browser for consent and write a token pickle to
`backend/app/token.pickle` by default.
"""
from google_auth_oauthlib.flow import InstalledAppFlow
import pickle
import os

SCOPES = ['https://www.googleapis.com/auth/gmail.modify', 'https://www.googleapis.com/auth/gmail.compose']


def run_setup(credentials_path='backend/app/credentials.json', token_path='backend/app/token.pickle'):
    if not os.path.exists(credentials_path):
        print(f"Credentials file not found at {credentials_path}. Place your client secrets there.")
        return

    flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
    creds = flow.run_local_server(port=0)
    with open(token_path, 'wb') as f:
        pickle.dump(creds, f)
    print(f"Token written to {token_path}")


if __name__ == '__main__':
    run_setup()
