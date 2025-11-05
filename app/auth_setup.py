from google_auth import get_gmail_service

print("🔑 Starting Google authentication process...")
service = get_gmail_service()
print("✅ Authentication successful! You can now use the Gmail Assistant.")
