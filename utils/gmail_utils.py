from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
import os, pickle
import base64

# Default scopes needed for modify/create drafts
SCOPES = ['https://www.googleapis.com/auth/gmail.modify', 'https://www.googleapis.com/auth/gmail.compose']


def get_gmail_service():
    """Return an authorized Gmail service instance.

    Looks for token and credentials paths in environment variables:
      GMAIL_TOKEN_PATH, GMAIL_CREDENTIALS_PATH
    Falls back to backend default paths if not set.
    """
    creds = None
    # prefer explicit env vars so backend can control locations
    token_path = os.environ.get('GMAIL_TOKEN_PATH', 'backend/app/token.pickle')
    creds_path = os.environ.get('GMAIL_CREDENTIALS_PATH', 'backend/app/credentials.json')

    if os.path.exists(token_path):
        try:
            with open(token_path, 'rb') as token:
                creds = pickle.load(token)
        except Exception:
            creds = None

    if not creds:
        # attempt to do an interactive flow if no token exists
        if not os.path.exists(creds_path):
            raise FileNotFoundError(f"Credentials file not found at {creds_path}. Run auth setup to create a token.")
        flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
        creds = flow.run_local_server(port=0)
        try:
            with open(token_path, 'wb') as token:
                pickle.dump(creds, token)
        except Exception:
            pass

    return build('gmail', 'v1', credentials=creds)

def mark_as_read(service, msg_id):
    """Mark a message as read by removing the UNREAD label."""
    try:
        service.users().messages().modify(
            userId='me',
            id=msg_id,
            body={'removeLabelIds': ['UNREAD']}
        ).execute()
        print(f"📫 Marked email as read")
    except Exception as e:
        print(f"❌ Error marking email as read: {str(e)}")

def fetch_unread_emails(max_emails=5):
    service = get_gmail_service()
    # Only fetch unread emails from primary category, excluding no-reply emails, ordered by newest first
    query = "is:unread category:primary -from:no-reply -from:noreply in:inbox"
    result = service.users().messages().list(
        userId='me', 
        labelIds=['INBOX', 'UNREAD'], 
        q=query, 
        maxResults=max_emails
    ).execute()
    messages = result.get('messages', [])
    emails = []

    for msg in messages:
        msg_data = service.users().messages().get(userId='me', id=msg['id'], format='full').execute()
        payload = msg_data.get('payload', {})
        headers = payload.get('headers', [])
        subject = next((h['value'] for h in headers if h.get('name') == 'Subject'), "")
        sender = next((h['value'] for h in headers if h.get('name') == 'From'), "")
        # Try to find Date header for timestamp
        timestamp = next((h['value'] for h in headers if h.get('name') == 'Date'), None)

        body = ""

        def get_text_from_part(part):
            if part.get('mimeType') == 'text/plain':
                if 'data' in part['body']:
                    return base64.urlsafe_b64decode(part['body']['data'].encode('UTF-8')).decode('utf-8')
            elif part.get('mimeType') == 'text/html':
                if 'data' in part['body']:
                    html = base64.urlsafe_b64decode(part['body']['data'].encode('UTF-8')).decode('utf-8')
                    return html  # You might want to convert HTML to plain text here
            elif 'parts' in part:
                for p in part['parts']:
                    text = get_text_from_part(p)
                    if text:
                        return text
            return None

        # Try to get body from parts
        if 'parts' in payload:
            for part in payload['parts']:
                text = get_text_from_part(part)
                if text:
                    body = text
                    break
        # If no parts, try the body directly
        elif 'body' in payload and 'data' in payload['body']:
            body = base64.urlsafe_b64decode(payload['body']['data'].encode('UTF-8')).decode('utf-8')

        # Normalize keys expected by the rest of the codebase (crew.py expects 'from' and 'service')
        email_data = {
            'id': msg['id'],
            'subject': subject,
            'sender': sender,
            'from': sender,
            'body': body,
            'timestamp': timestamp,
            'service': service,
        }
        emails.append(email_data)
    return emails

import base64

def get_or_create_label(service, label_name):
    """Get or create a Gmail label, handling conflicts gracefully."""
    try:
        # Try to find existing label
        results = service.users().labels().list(userId='me').execute()
        labels = results.get('labels', [])
        for label in labels:
            if label['name'] == label_name:
                return label['id']
        
        # If label doesn't exist, create it
        label_object = {
            'name': label_name,
            'labelListVisibility': 'labelShow',
            'messageListVisibility': 'show'
        }
        created_label = service.users().labels().create(userId='me', body=label_object).execute()
        return created_label['id']
    except Exception as e:
        if 'Label name exists' in str(e):
            # If we got here, the label exists but we couldn't find it, try one more time
            results = service.users().labels().list(userId='me').execute()
            labels = results.get('labels', [])
            for label in labels:
                if label['name'] == label_name:
                    return label['id']
        return None

def get_or_create_nested_label(service, path_parts):
    """Creates or gets a nested label path."""
    if not path_parts:
        return None
        
    current_path = ""
    current_label_id = None
    
    # First, check if the complete path already exists
    complete_path = '/'.join(path_parts)
    try:
        results = service.users().labels().list(userId='me').execute()
        labels = results.get('labels', [])
        for label in labels:
            if label['name'] == complete_path:
                return label['id']
    except Exception as e:
        print(f"Error checking for existing label: {str(e)}")
        return None
    
    # If complete path doesn't exist, create it
    try:
        label_object = {
            'name': complete_path,
            'labelListVisibility': 'labelShow',
            'messageListVisibility': 'show'
        }
        result = service.users().labels().create(userId='me', body=label_object).execute()
        return result['id']
    except Exception as e:
        print(f"Error creating nested label: {str(e)}")
        return None

def create_or_get_label(service, category, sender=None):
    """Creates a hierarchical label structure based on category and sender."""
    try:
        # Base structure (use the same base label as user preferences)
        label_parts = ["Email_Assistant"]
        
        # Add category if valid
        if category and category in ["WORK", "IMPORTANT", "PROMOTION", "PERSONAL", "URGENT"]:
            label_parts.append(category)
        
        # Add sender-specific label if provided
        if sender:
            # Extract domain from sender
            domain = sender.lower()
            if '<' in sender:
                domain = sender.split('<')[1].split('>')[0].strip()
            if '@' in domain:
                domain = domain.split('@')[1]
            
            # Common senders mapping
            common_senders = {
                'amazon': 'Amazon',
                'flipkart': 'Flipkart',
                'github': 'GitHub',
                'linkedin': 'LinkedIn',
                'google': 'Google'
            }
            
            # Check if sender matches any common sender
            for key, value in common_senders.items():
                if key in domain:
                    label_parts.append(value)
                    break
        
        # Get or create the nested label structure
        label_id = get_or_create_nested_label(service, label_parts)
        if label_id:
            return label_id
        return None
        
    except Exception as e:
        print(f"Error creating/getting label: {str(e)}")
        return None

def create_nested_label(service, label_parts):
    """Create a nested label structure in Gmail."""
    if not label_parts:
        return None

    # Build full label name using '/' separators (Gmail nested label format)
    full_label_name = '/'.join(label_parts)

    # Check if label already exists
    try:
        results = service.users().labels().list(userId='me').execute()
        labels = results.get('labels', [])
        for label in labels:
            if label.get('name') == full_label_name:
                return label.get('id')
    except Exception as e:
        print(f"Error listing labels: {e}")

    # If not exists, create parent(s) and the full nested label
    try:
        # Creating the full nested label in one call is supported by Gmail API
        label_object = {
            'name': full_label_name,
            'labelListVisibility': 'labelShow',
            'messageListVisibility': 'show'
        }
        created = service.users().labels().create(userId='me', body=label_object).execute()
        return created.get('id')
    except Exception as e:
        # If creation fails due to race condition or already exists, try to find it again
        try:
            results = service.users().labels().list(userId='me').execute()
            labels = results.get('labels', [])
            for label in labels:
                if label.get('name') == full_label_name:
                    return label.get('id')
        except Exception as e2:
            print(f"Error creating or retrieving nested label: {e2}")
    return None

def handle_spam_email(email_id):
    service = get_gmail_service()
    # Move to trash
    service.users().messages().trash(userId='me', id=email_id).execute()
    print(f"🚫 Spam/fraudulent email detected and moved to trash: {email_id}")

def mark_as_read_and_label(email_id, category):
    """Mark an email as read and apply appropriate labels."""
    service = get_gmail_service()
    
    try:
        # If spam, handle differently
        if category == "SPAM":
            handle_spam_email(email_id)
            return
        
        # Get email details to check sender
        email_data = service.users().messages().get(userId='me', id=email_id, format='metadata', metadataHeaders=['From']).execute()
        sender = next((h['value'] for h in email_data['payload']['headers'] if h['name'] == 'From'), None)
        
        # First mark as read by removing UNREAD label
        service.users().messages().modify(
            userId='me',
            id=email_id,
            body={'removeLabelIds': ['UNREAD']}
        ).execute()
        
        # Create or get category label
        label_id = create_or_get_label(service, category, sender)
        
        if label_id:
            # Apply the label
            service.users().messages().modify(
                userId='me',
                id=email_id,
                body={'addLabelIds': [label_id]}
            ).execute()
            print(f"✅ Successfully labeled email with category: {category}")
        else:
            print(f"⚠️ Could not create/get label for category: {category}")
            
    except Exception as e:
        print(f"❌ Error marking email as read and labeling: {str(e)}")

def send_email_reply(email_id, message_text):
    service = get_gmail_service()
    
    # Get the original message to extract recipient
    original = service.users().messages().get(userId='me', id=email_id).execute()
    headers = original['payload']['headers']
    to_header = next(h for h in headers if h['name'].lower() == 'from')
    to_email = to_header['value']
    subject_header = next(h for h in headers if h['name'].lower() == 'subject')
    subject = subject_header['value']
    
    # Create email message
    message = f"""To: {to_email}
Subject: Re: {subject}
Content-Type: text/plain; charset=utf-8

{message_text}
"""
    # Encode the message
    raw_message = base64.urlsafe_b64encode(message.encode('utf-8')).decode('utf-8')
    
    # Send the email
    try:
        message = {'raw': raw_message}
        service.users().messages().send(userId='me', body=message).execute()
        return True
    except Exception as e:
        print(f"Error sending email: {str(e)}")
        return False


def create_draft_for_reply(email_id, body_text):
    """Create a Gmail draft replying to the given message id."""
    service = get_gmail_service()
    try:
        original = service.users().messages().get(userId='me', id=email_id, format='full').execute()
        headers = original.get('payload', {}).get('headers', [])
        to_header = next((h for h in headers if h['name'].lower() == 'from'), None)
        subject_header = next((h for h in headers if h['name'].lower() == 'subject'), None)
        to_email = to_header['value'] if to_header else None
        subject = subject_header['value'] if subject_header else ''

        from email.mime.text import MIMEText
        import base64

        message = MIMEText(body_text)
        if to_email:
            message['To'] = to_email
        message['Subject'] = f"Re: {subject}"
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        draft_body = {'message': {'raw': raw}}
        draft = service.users().drafts().create(userId='me', body=draft_body).execute()
        return draft
    except Exception as e:
        print(f"Error creating draft: {e}")
        return None
